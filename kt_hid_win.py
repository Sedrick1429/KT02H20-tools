"""Pure-stdlib Windows native HID transport for KT02H20 (no pip packages needed).

Uses SetupAPI + hid.dll + kernel32.dll overlapped I/O to talk exclusively via
11-byte Report ID 0x4B interrupt packets. Enforces kt_safety.assert_packet_safe()
on every outgoing packet so forbidden commands (0x54 bootloader, 0x43 clear,
writes outside allowlist, wiping 0x66 byte1) can never reach the wire.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import threading
import time
from typing import Dict, List, Optional, Tuple

from kt_safety import (
    ALLOWED_VID_PIDS,
    CMD_COMMIT,
    CMD_READ,
    CMD_WRITE,
    EXPECTED_MAGIC,
    REG_MAGIC,
    RPT_ID_DSP,
    RPT_SIZE,
    SafetyError,
    assert_packet_safe,
)

# Win32 constants
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
FILE_FLAG_OVERLAPPED = 0x40000000
DIGCF_PRESENT = 0x00000002
DIGCF_DEVICEINTERFACE = 0x00000010
ERROR_IO_PENDING = 997
WAIT_OBJECT_0 = 0
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wt.DWORD),
        ("Data2", wt.WORD),
        ("Data3", wt.WORD),
        ("Data4", wt.BYTE * 8),
    ]


class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wt.DWORD),
        ("InterfaceClassGuid", GUID),
        ("Flags", wt.DWORD),
        ("Reserved", ctypes.c_size_t),
    ]


class OVERLAPPED(ctypes.Structure):
    _fields_ = [
        ("Internal", ctypes.c_size_t),
        ("InternalHigh", ctypes.c_size_t),
        ("Offset", wt.DWORD),
        ("OffsetHigh", wt.DWORD),
        ("hEvent", wt.HANDLE),
    ]


class HIDD_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Size", wt.ULONG),
        ("VendorID", wt.USHORT),
        ("ProductID", wt.USHORT),
        ("VersionNumber", wt.USHORT),
    ]


_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_setupapi = ctypes.WinDLL("setupapi", use_last_error=True)
_hid = ctypes.WinDLL("hid", use_last_error=True)

_kernel32.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.c_void_p, wt.DWORD, wt.DWORD, wt.HANDLE]
_kernel32.CreateFileW.restype = wt.HANDLE
_kernel32.CloseHandle.argtypes = [wt.HANDLE]
_kernel32.CloseHandle.restype = wt.BOOL
_kernel32.WriteFile.argtypes = [wt.HANDLE, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD), ctypes.POINTER(OVERLAPPED)]
_kernel32.WriteFile.restype = wt.BOOL
_kernel32.ReadFile.argtypes = [wt.HANDLE, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD), ctypes.POINTER(OVERLAPPED)]
_kernel32.ReadFile.restype = wt.BOOL
_kernel32.GetOverlappedResult.argtypes = [wt.HANDLE, ctypes.POINTER(OVERLAPPED), ctypes.POINTER(wt.DWORD), wt.BOOL]
_kernel32.GetOverlappedResult.restype = wt.BOOL
_kernel32.CancelIoEx.argtypes = [wt.HANDLE, ctypes.POINTER(OVERLAPPED)]
_kernel32.CancelIoEx.restype = wt.BOOL
_kernel32.CreateEventW.argtypes = [ctypes.c_void_p, wt.BOOL, wt.BOOL, wt.LPCWSTR]
_kernel32.CreateEventW.restype = wt.HANDLE
_kernel32.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
_kernel32.WaitForSingleObject.restype = wt.DWORD

_setupapi.SetupDiGetClassDevsW.argtypes = [ctypes.POINTER(GUID), wt.LPCWSTR, wt.HWND, wt.DWORD]
_setupapi.SetupDiGetClassDevsW.restype = wt.HANDLE
_setupapi.SetupDiEnumDeviceInterfaces.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.POINTER(GUID), wt.DWORD, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA)]
_setupapi.SetupDiEnumDeviceInterfaces.restype = wt.BOOL
_setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [wt.HANDLE, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA), ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD), ctypes.c_void_p]
_setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wt.BOOL
_setupapi.SetupDiDestroyDeviceInfoList.argtypes = [wt.HANDLE]
_setupapi.SetupDiDestroyDeviceInfoList.restype = wt.BOOL

_hid.HidD_GetHidGuid.argtypes = [ctypes.POINTER(GUID)]
_hid.HidD_GetAttributes.argtypes = [wt.HANDLE, ctypes.POINTER(HIDD_ATTRIBUTES)]
_hid.HidD_GetAttributes.restype = wt.BOOL


def enumerate_kt_devices() -> List[Dict]:
    """Return present HID device paths matching ALLOWED_VID_PIDS."""
    guid = GUID()
    _hid.HidD_GetHidGuid(ctypes.byref(guid))
    h_info = _setupapi.SetupDiGetClassDevsW(ctypes.byref(guid), None, None, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE)
    if h_info == INVALID_HANDLE_VALUE:
        return []
    found: List[Dict] = []
    cb_fixed = 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6
    try:
        idx = 0
        while True:
            did = SP_DEVICE_INTERFACE_DATA()
            did.cbSize = ctypes.sizeof(did)
            if not _setupapi.SetupDiEnumDeviceInterfaces(h_info, None, ctypes.byref(guid), idx, ctypes.byref(did)):
                break
            idx += 1
            req = wt.DWORD(0)
            _setupapi.SetupDiGetDeviceInterfaceDetailW(h_info, ctypes.byref(did), None, 0, ctypes.byref(req), None)
            if req.value == 0:
                continue
            buf = ctypes.create_string_buffer(req.value)
            ctypes.memmove(buf, ctypes.byref(wt.DWORD(cb_fixed)), 4)
            if not _setupapi.SetupDiGetDeviceInterfaceDetailW(h_info, ctypes.byref(did), buf, req.value, ctypes.byref(req), None):
                continue
            path = ctypes.wstring_at(ctypes.addressof(buf) + 4)
            pl = path.lower()
            for vid, pid, mode_label, mode_label_en in ALLOWED_VID_PIDS:
                needle = f"vid_{vid:04x}&pid_{pid:04x}"
                if needle in pl:
                    found.append({
                        "path": path,
                        "vid": vid,
                        "pid": pid,
                        "vid_hex": f"0x{vid:04X}",
                        "pid_hex": f"0x{pid:04X}",
                        "mode_label": mode_label,
                        "mode_label_en": mode_label_en,
                        "has_mic": (vid == 0x31B2 and pid == 0x0111),
                    })
                    break
    finally:
        _setupapi.SetupDiDestroyDeviceInfoList(h_info)
    return found


class KTWinHID:
    """Thread-safe Windows HID transport locked to KT02H20 safe 0x4B packets."""

    def __init__(self) -> None:
        self._lock = threading.RLock()

    def _open_handle(self) -> Tuple[int, Dict]:
        devices = enumerate_kt_devices()
        if not devices:
            raise ConnectionError("未检测到设备（支持 31B2:0111 带麦 / 0BDA:0023 无麦模式），请确认小尾巴已插好。")
        last_err = None
        for dev in devices:
            h = _kernel32.CreateFileW(
                dev["path"],
                GENERIC_READ | GENERIC_WRITE,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                None,
                OPEN_EXISTING,
                FILE_FLAG_OVERLAPPED,
                None,
            )
            if h == INVALID_HANDLE_VALUE or not h:
                last_err = ctypes.get_last_error()
                continue
            # Double-check actual HID attributes match allowlist
            attr = HIDD_ATTRIBUTES()
            attr.Size = ctypes.sizeof(attr)
            if _hid.HidD_GetAttributes(h, ctypes.byref(attr)):
                if (attr.VendorID, attr.ProductID) != (dev["vid"], dev["pid"]):
                    _kernel32.CloseHandle(h)
                    continue
            return h, dev
        raise ConnectionError(f"打开 HID 设备失败（Win32 错误码：{last_err}）")

    def _write_once(self, h: int, packet: bytes, timeout_ms: int = 500, *, allow_commit: bool = False) -> None:
        assert_packet_safe(packet, allow_commit=allow_commit)
        ev = _kernel32.CreateEventW(None, True, False, None)
        if not ev:
            raise OSError("CreateEventW failed")
        try:
            ov = OVERLAPPED()
            ov.hEvent = ev
            written = wt.DWORD(0)
            buf = ctypes.create_string_buffer(packet, len(packet))
            ok = _kernel32.WriteFile(h, buf, len(packet), ctypes.byref(written), ctypes.byref(ov))
            if not ok:
                err = ctypes.get_last_error()
                if err == ERROR_IO_PENDING:
                    if _kernel32.WaitForSingleObject(ev, timeout_ms) == WAIT_OBJECT_0:
                        ok = _kernel32.GetOverlappedResult(h, ctypes.byref(ov), ctypes.byref(written), False)
                    else:
                        _kernel32.CancelIoEx(h, ctypes.byref(ov))
                        raise TimeoutError("HID 写入超时")
                else:
                    raise OSError(f"HID 写入失败（Win32 错误码：{err}）")
            if written.value != len(packet):
                raise IOError(f"HID 写入长度不完整：{written.value}/{len(packet)}")
        finally:
            _kernel32.CloseHandle(ev)

    def _read_once(self, h: int, timeout_ms: int = 400) -> Optional[bytes]:
        ev = _kernel32.CreateEventW(None, True, False, None)
        if not ev:
            return None
        try:
            ov = OVERLAPPED()
            ov.hEvent = ev
            got = wt.DWORD(0)
            buf = ctypes.create_string_buffer(RPT_SIZE)
            ok = _kernel32.ReadFile(h, buf, RPT_SIZE, ctypes.byref(got), ctypes.byref(ov))
            if not ok:
                err = ctypes.get_last_error()
                if err == ERROR_IO_PENDING:
                    if _kernel32.WaitForSingleObject(ev, timeout_ms) == WAIT_OBJECT_0:
                        ok = _kernel32.GetOverlappedResult(h, ctypes.byref(ov), ctypes.byref(got), False)
                    else:
                        _kernel32.CancelIoEx(h, ctypes.byref(ov))
                        return None
                else:
                    return None
            if not ok or got.value < RPT_SIZE:
                return None
            return buf.raw[: RPT_SIZE]
        finally:
            _kernel32.CloseHandle(ev)

    def _read_reg_h(self, h: int, addr: int, timeout_ms: int = 350) -> Optional[int]:
        tx = bytes([RPT_ID_DSP]) + addr.to_bytes(4, "little") + bytes([CMD_READ, 0, 0, 0, 0, 0])
        self._write_once(h, tx, timeout_ms=timeout_ms)
        for _ in range(3):
            rx = self._read_once(h, timeout_ms=timeout_ms)
            if rx is None:
                return None
            if rx[0] == RPT_ID_DSP and rx[5] == CMD_READ and int.from_bytes(rx[1:5], "little") == addr:
                return int.from_bytes(rx[7:11], "little")
        return None

    def _write_reg_h(self, h: int, addr: int, val: int, timeout_ms: int = 500) -> int:
        tx = (
            bytes([RPT_ID_DSP])
            + addr.to_bytes(4, "little")
            + bytes([CMD_WRITE, 0])
            + val.to_bytes(4, "little")
        )
        # Double-validated inside _write_once via assert_packet_safe
        self._write_once(h, tx, timeout_ms=timeout_ms)
        time.sleep(0.005)
        acked = False
        for _ in range(3):
            rx = self._read_once(h, timeout_ms=timeout_ms)
            if rx is None:
                break
            if rx[0] == RPT_ID_DSP and rx[5] == CMD_WRITE and int.from_bytes(rx[1:5], "little") == addr:
                if rx[7] == 0x03:
                    acked = True
                else:
                    raise IOError(f"写入 0x{addr:02X} 未收到 ACK 0x03（实际：0x{rx[7]:02X}）")
                break
        if not acked:
            raise IOError(f"写入 0x{addr:02X} 超时未收到 ACK")
        time.sleep(0.004)
        rb = self._read_reg_h(h, addr, timeout_ms=timeout_ms)
        if rb != val:
            raise IOError(
                f"回读校验失败 0x{addr:02X}：写入 0x{val:08X}，回读 0x{(rb if rb is not None else 0):08X}"
            )
        return rb

    def _verify_magic_h(self, h: int) -> None:
        magic = self._read_reg_h(h, REG_MAGIC, timeout_ms=400)
        if magic != EXPECTED_MAGIC:
            raise SafetyError(
                f"安全拦截：魔数校验失败！0xE1 = {hex(magic) if magic is not None else 'None'}，"
                f"期望 0x{EXPECTED_MAGIC:08X}。已中止所有操作。"
            )

    # ── Public high-level atomic session helpers ──────────────────────────────

    def read_regs(self, addrs: List[int]) -> Tuple[Dict, Dict[int, int]]:
        with self._lock:
            h, dev = self._open_handle()
            try:
                self._verify_magic_h(h)
                out: Dict[int, int] = {}
                for a in addrs:
                    v = self._read_reg_h(h, a, timeout_ms=250)
                    if v is not None:
                        out[a] = v
                    time.sleep(0.0015)
                return dev, out
            finally:
                _kernel32.CloseHandle(h)

    def read_all_256(self) -> Tuple[Dict, Dict[int, int]]:
        return self.read_regs(list(range(256)))

    def write_batch(self, ops: List[Tuple[int, int]]) -> Tuple[Dict, List[Dict]]:
        """Write a batch of (addr, val) pairs with magic check, ACK, and readback."""
        # Pre-validate ALL ops before sending the very first byte
        for addr, val in ops:
            tx = bytes([RPT_ID_DSP]) + addr.to_bytes(4, "little") + bytes([CMD_WRITE, 0]) + val.to_bytes(4, "little")
            assert_packet_safe(tx)
        with self._lock:
            h, dev = self._open_handle()
            try:
                self._verify_magic_h(h)
                results = []
                for addr, val in ops:
                    before = self._read_reg_h(h, addr)
                    after = self._write_reg_h(h, addr, val)
                    results.append({
                        "addr": addr,
                        "addr_hex": f"0x{addr:02X}",
                        "before": before,
                        "before_hex": f"0x{before:08X}" if before is not None else None,
                        "after": after,
                        "after_hex": f"0x{after:08X}",
                        "ok": after == val,
                    })
                return dev, results
            finally:
                _kernel32.CloseHandle(h)

    def read_modify_write(self, fn) -> Tuple[Dict, List[Dict]]:
        """Open device, verify magic, call fn(read_fn) -> ops, validate, apply, readback."""
        with self._lock:
            h, dev = self._open_handle()
            try:
                self._verify_magic_h(h)
                ops: List[Tuple[int, int]] = fn(lambda a: self._read_reg_h(h, a))
                for addr, val in ops:
                    tx = bytes([RPT_ID_DSP]) + addr.to_bytes(4, "little") + bytes([CMD_WRITE, 0]) + val.to_bytes(4, "little")
                    assert_packet_safe(tx)
                results = []
                for addr, val in ops:
                    before = self._read_reg_h(h, addr)
                    after = self._write_reg_h(h, addr, val)
                    results.append({
                        "addr": addr,
                        "addr_hex": f"0x{addr:02X}",
                        "before": before,
                        "before_hex": f"0x{before:08X}" if before is not None else None,
                        "after": after,
                        "after_hex": f"0x{after:08X}",
                        "ok": after == val,
                    })
                return dev, results
            finally:
                _kernel32.CloseHandle(h)

    def commit_nvram(self) -> Dict:
        """Persist current RAM state to Flash/NVRAM via 0x53 after checking 0x66 health."""
        with self._lock:
            h, dev = self._open_handle()
            try:
                self._verify_magic_h(h)
                r66 = self._read_reg_h(h, 0x66)
                if r66 is None or ((r66 >> 8) & 0xFF) != 0x02:
                    raise SafetyError(
                        f"安全拦截：固化前自检未通过！0x66 = {hex(r66) if r66 is not None else 'None'}，"
                        f"byte1 必须为 0x02，已拒绝写入 Flash 以防锁死/异常巨响！"
                    )
                r65 = self._read_reg_h(h, 0x65)
                if r65 is None or ((r65 >> 8) & 0xFF) != 0x01:
                    raise SafetyError(
                        f"安全拦截：固化前自检未通过！0x65 = {hex(r65) if r65 is not None else 'None'}，"
                        f"byte1 必须为 0x01！"
                    )
                tx = bytes([RPT_ID_DSP, 0, 0, 0, 0, CMD_COMMIT, 0, 0, 0, 0, 0])
                self._write_once(h, tx, timeout_ms=800, allow_commit=True)
                reply = self._read_once(h, timeout_ms=800)
                reply_ok = (reply is not None and reply[0] == RPT_ID_DSP and reply[5] == CMD_COMMIT and reply[7] == 0x03)
                reply_hex = reply.hex("-").upper() if reply else None
            finally:
                _kernel32.CloseHandle(h)
            # Wait for USB re-enumeration after 0x53 COMMIT (typically 1.5-3.0s on Windows)
            time.sleep(1.5)
            reenumerated = False
            post_0x66 = None
            deadline = time.monotonic() + 6.5
            while time.monotonic() < deadline:
                try:
                    h2, dev2 = self._open_handle()
                    try:
                        self._verify_magic_h(h2)
                        post_0x66 = self._read_reg_h(h2, 0x66, timeout_ms=400)
                        if post_0x66 is not None:
                            dev = dev2
                            reenumerated = True
                            break
                    finally:
                        _kernel32.CloseHandle(h2)
                except Exception:
                    pass
                time.sleep(0.4)
            return {
                "device": dev,
                "ack_ok": reply_ok,
                "reply_hex": reply_hex,
                "checked_0x66": f"0x{(post_0x66 if post_0x66 is not None else r66):08X}",
                "checked_0x65": f"0x{r65:08X}",
                "reenumerated": reenumerated,
            }
