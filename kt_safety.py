"""Hard safety allowlist and validation layer for KT02H20 (0x4B protocol).

Design goals:
- Fail closed: any unknown report ID, opcode, register address, or out-of-range
  parameter raises SafetyError before anything touches USB HID.
- Strictly forbid bootloader report 0x54, factory clear 0x43 (prefer explicit
  register-level rollback from verified backup), USB identity/VID:PID block
  (0x40..0x5B), firmware header/flags (0x00..0x17), and all undocumented regs.
- Protect register 0x66 byte1 (must stay 0x02 on this dongle to avoid the
  OpenPEQ volume-lockout bug where 0x66 gets wiped to 0x000000xx).
"""

from __future__ import annotations

from typing import Dict, List, Set, Tuple

# Supported USB VID:PID pairs for this dongle (TRRS mic mode & TRS no-mic mode)
ALLOWED_VID_PIDS: List[Tuple[int, int, str, str]] = [
    (0x31B2, 0x0111, "TRRS 带麦模式 (KTMicro 官方 ID)", "TRRS Mic Mode (KTMicro Official ID)"),
    (0x0BDA, 0x0023, "TRS 无麦模式 (借用 Realtek VID)", "TRS No-Mic Mode (Reused Realtek VID)"),
]

RPT_ID_DSP = 0x4B          # 'K' — the ONLY report ID this suite ever sends
RPT_SIZE = 11

# Strictly allowed opcodes (0x54 bootloader and 0x43 clear are NEVER allowed)
CMD_READ = 0x52            # 'R'
CMD_WRITE = 0x57           # 'W'
CMD_COMMIT = 0x53          # 'S' (gated separately by explicit confirmation)

ALLOWED_OPCODES: Set[int] = {CMD_READ, CMD_WRITE, CMD_COMMIT}

# Expected silicon magic at register 0xE1
EXPECTED_MAGIC = 0x12345678
REG_MAGIC = 0xE1

# Register map (verified against gxcreator/ktmicro-tools & live hardware dump)
REG_MARKER = 0x00
REG_FLAGS = 0x01
REG_VERSION = 0x04
REG_TIMESTAMP = 0x08
REG_MANUF = 0x40
REG_PRODUCT = 0x48
REG_SERIAL = 0x50
REG_VIDPID = 0x5B

REG_EQ_ADC_EN = 0x18
REG_EQ_ADC_BASE = 0x1A     # 0x1A..0x23 (5 bands x 2 regs)
REG_EQ_DAC_EN = 0x24
REG_EQ_DAC_BASE = 0x26     # 0x26..0x2F (5 bands x 2 regs)
REG_EQ_BANDS = 5
REG_EQ_STRIDE = 2

REG_PGA_ADC = 0x3A
REG_PGA_DAC = 0x3B
REG_DIG_ADC = 0x65
REG_DIG_DAC = 0x66

REG_NG_BASE = 0x71         # 0x71..0x73
REG_LIM_BASE = 0x78        # 0x78..0x79

# ── STRICT WRITE ALLOWLIST ────────────────────────────────────────────────────
# Only these exact registers may EVER be passed to CMD_WRITE (0x57).
WRITABLE_REGS: Set[int] = (
    {REG_EQ_ADC_EN, REG_EQ_DAC_EN}
    | set(range(REG_EQ_ADC_BASE, REG_EQ_ADC_BASE + REG_EQ_BANDS * REG_EQ_STRIDE))
    | set(range(REG_EQ_DAC_BASE, REG_EQ_DAC_BASE + REG_EQ_BANDS * REG_EQ_STRIDE))
    | {REG_PGA_ADC, REG_PGA_DAC}
    | {REG_DIG_ADC, REG_DIG_DAC}
    | {0x71, 0x72, 0x73}
    | {0x78, 0x79}
)

# Extra human-readable annotations for the read-only register inspector
PROTECTED_REG_LABELS: Dict[int, str] = {
    0x00: "固件标记 (REG:) [只读保护]",
    0x01: "协议/机型标志 (bit9=单DAC) [只读保护]",
    0x04: "固件版本 [只读保护]",
    0x05: "固件版本 [只读保护]",
    0x08: "编译日期 [只读保护]",
    0x09: "编译日期 [只读保护]",
    0x0A: "编译日期 [只读保护]",
    0x0C: "编译时间 [只读保护]",
    0x0D: "编译时间 [只读保护]",
    0x10: "构建哈希 [只读保护]",
    0x11: "构建哈希/保留 (严禁写！JA11滤波器误写会锁音量) [只读保护]",
    0x36: "PerfCfg 标识 [未知/禁止写入]",
    0x37: "PerfCfg 标识 [未知/禁止写入]",
    0x5B: "USB VID:PID (严禁改！改错将无法识别) [危险/禁止写入]",
    0x61: "未知参数 [禁止写入]",
    0x64: "未知参数 [禁止写入]",
    0x67: "未知参数 [禁止写入]",
    0x68: "未知参数 [禁止写入]",
    0x69: "未知参数 [禁止写入]",
    0x7A: "未知参数 [禁止写入]",
    0xE1: "KT02H20 硅片魔数 (0x12345678) [只读保护]",
}
for _a in range(0x40, 0x48):
    PROTECTED_REG_LABELS[_a] = "USB 制造商字符串 [禁止写入]"
for _a in range(0x48, 0x50):
    PROTECTED_REG_LABELS[_a] = "USB 产品名字符串 [禁止写入]"
for _a in range(0x50, 0x57):
    PROTECTED_REG_LABELS[_a] = "USB 序列号字符串 [禁止写入]"

# Parameter safety bounds
EQ_FREQ_MIN_HZ = 20
EQ_FREQ_MAX_HZ = 20000
EQ_GAIN_MIN_DB = -15.0
EQ_GAIN_MAX_DB = 12.0
EQ_Q_MIN = 0.2
EQ_Q_MAX = 16.0
DIG_GAIN_MIN_DB = -24.0
DIG_GAIN_MAX_DB = 6.0

# Required upper-byte signature on register 0x66 for this hardware
# Verified from factory dump 2026-12-14 11:00: 0x66 = 0x00000200 (byte1 = 0x02)
# Wiping byte1 to 0x00 (as OpenPEQ did on 0BDA:0023) breaks volume control!
EXPECTED_0x66_BYTE1 = 0x02


class SafetyError(ValueError):
    """Raised whenever an operation violates the hardware safety guard."""


def assert_packet_safe(packet: bytes, *, allow_commit: bool = False) -> None:
    """Validate an exact 11-byte outgoing HID packet before WriteFile."""
    if not isinstance(packet, (bytes, bytearray)) or len(packet) != RPT_SIZE:
        raise SafetyError(f"非法包长度：{len(packet) if packet is not None else 'None'}（必须为 {RPT_SIZE} 字节）")
    rpt_id = packet[0]
    if rpt_id != RPT_ID_DSP:
        raise SafetyError(f"安全拦截：禁止发送 Report ID 0x{rpt_id:02X}（例如 0x54 Bootloader 已被永久禁用）")
    addr = int.from_bytes(packet[1:5], "little")
    cmd = packet[5]
    if cmd not in ALLOWED_OPCODES:
        raise SafetyError(f"安全拦截：禁止发送指令 0x{cmd:02X}")
    if cmd == CMD_READ:
        if not (0x00 <= addr <= 0xFF):
            raise SafetyError(f"安全拦截：读取地址 0x{addr:X} 超出 0x00..0xFF")
        return
    if cmd == CMD_COMMIT:
        if not allow_commit:
            raise SafetyError("安全拦截：未获得显式固化确认，拒绝发送 0x53 COMMIT")
        if addr != 0:
            raise SafetyError(f"安全拦截：0x53 COMMIT 地址必须为 0，收到 0x{addr:X}")
        return
    if cmd == CMD_WRITE:
        if addr not in WRITABLE_REGS:
            raise SafetyError(
                f"安全拦截：寄存器 0x{addr:02X} 不在安全白名单内，拒绝写入！"
                f"（USB 字符串/VID:PID 0x40..0x5B、0x11 及未知寄存器均已锁死保护）"
            )
        val = int.from_bytes(packet[7:11], "little")
        assert_register_value_safe(addr, val)


def assert_register_value_safe(addr: int, val: int) -> None:
    """Extra value-level safety assertions on sensitive allowlisted registers."""
    if not (0 <= val <= 0xFFFFFFFF):
        raise SafetyError(f"寄存器 0x{addr:02X} 写入值越界：0x{val:X}")
    if addr == REG_PGA_ADC and not (0 <= val <= 7):
        raise SafetyError(f"A_ADC (0x3A) 索引必须在 0..7 之间，收到 {val}")
    if addr == REG_PGA_DAC and not (0 <= val <= 15):
        raise SafetyError(f"A_DAC (0x3B) 索引必须在 0..15 之间，收到 {val}")
    if addr == REG_DIG_DAC:
        byte1 = (val >> 8) & 0xFF
        if byte1 != EXPECTED_0x66_BYTE1:
            raise SafetyError(
                f"安全拦截：拒绝将 0x66 写为 0x{val:08X}！"
                f"byte1 必须保持为 0x{EXPECTED_0x66_BYTE1:02X}（当前为 0x{byte1:02X}），"
                f"否则会触发与 OpenPEQ 相同的音量失灵/异常巨响 Bug！"
            )
    if addr == REG_DIG_ADC:
        byte1 = (val >> 8) & 0xFF
        if byte1 != 0x01:
            raise SafetyError(
                f"安全拦截：拒绝将 0x65 写为 0x{val:08X}！byte1 必须保持为 0x01（收到 0x{byte1:02X}）"
            )


def validate_eq_band(freq: float, gain: float, q: float, ftype: int) -> None:
    if ftype not in (0, 1, 2, 3, 4):
        raise SafetyError(f"EQ 滤波类型非法：{ftype}（仅允许 0..4）")
    if not (EQ_FREQ_MIN_HZ <= freq <= EQ_FREQ_MAX_HZ):
        raise SafetyError(f"EQ 频率 {freq} Hz 超出安全范围 ({EQ_FREQ_MIN_HZ}..{EQ_FREQ_MAX_HZ} Hz)")
    if not (EQ_GAIN_MIN_DB <= gain <= EQ_GAIN_MAX_DB):
        raise SafetyError(f"EQ 增益 {gain} dB 超出安全范围 ({EQ_GAIN_MIN_DB}..{EQ_GAIN_MAX_DB} dB)")
    if not (EQ_Q_MIN <= q <= EQ_Q_MAX):
        raise SafetyError(f"EQ Q 值 {q} 超出安全范围 ({EQ_Q_MIN}..{EQ_Q_MAX})")


def validate_dig_gain(db: float) -> None:
    if not (DIG_GAIN_MIN_DB <= db <= DIG_GAIN_MAX_DB):
        raise SafetyError(f"数字增益 {db} dB 超出安全范围 ({DIG_GAIN_MIN_DB}..{DIG_GAIN_MAX_DB} dB)")


PROTECTED_REG_LABELS_EN: Dict[int, str] = {
    0x00: "Firmware marker (REG:) [Read-only]",
    0x01: "Protocol / model flags (bit9=single-DAC) [Read-only]",
    0x04: "Firmware version [Read-only]",
    0x05: "Firmware version [Read-only]",
    0x08: "Build date [Read-only]",
    0x09: "Build date [Read-only]",
    0x0A: "Build date [Read-only]",
    0x0C: "Build time [Read-only]",
    0x0D: "Build time [Read-only]",
    0x10: "Build hash [Read-only]",
    0x11: "Build hash / reserved (DO NOT write! May lock volume) [Read-only]",
    0x36: "PerfCfg marker [Unknown / Blocked]",
    0x37: "PerfCfg marker [Unknown / Blocked]",
    0x5B: "USB VID:PID (DO NOT alter! May break detection) [Blocked]",
    0x61: "Unknown parameter [Blocked]",
    0x64: "Unknown parameter [Blocked]",
    0x67: "Unknown parameter [Blocked]",
    0x68: "Unknown parameter [Blocked]",
    0x69: "Unknown parameter [Blocked]",
    0x7A: "Unknown parameter [Blocked]",
    0xE1: "KT02H20 silicon magic (0x12345678) [Read-only]",
}
for _a in range(0x40, 0x48):
    PROTECTED_REG_LABELS_EN[_a] = "USB Manufacturer string [Blocked]"
for _a in range(0x48, 0x50):
    PROTECTED_REG_LABELS_EN[_a] = "USB Product string [Blocked]"
for _a in range(0x50, 0x57):
    PROTECTED_REG_LABELS_EN[_a] = "USB Serial string [Blocked]"


def describe_reg(addr: int, lang: str = "zh") -> str:
    if lang == "en":
        if addr in PROTECTED_REG_LABELS_EN:
            return PROTECTED_REG_LABELS_EN[addr]
        if addr == REG_EQ_ADC_EN:
            return "ADC (Mic) EQ enable [Allowlist: bit0 only]"
        if REG_EQ_ADC_BASE <= addr < REG_EQ_ADC_BASE + REG_EQ_BANDS * REG_EQ_STRIDE:
            idx = (addr - REG_EQ_ADC_BASE) // 2
            part = "Freq/Gain" if (addr - REG_EQ_ADC_BASE) % 2 == 0 else "Type/Q"
            return f"ADC (Mic) EQ Band {idx} {part} [Allowlist]"
        if addr == REG_EQ_DAC_EN:
            return "DAC (Headphone) EQ enable [Allowlist: bit0 only]"
        if REG_EQ_DAC_BASE <= addr < REG_EQ_DAC_BASE + REG_EQ_BANDS * REG_EQ_STRIDE:
            idx = (addr - REG_EQ_DAC_BASE) // 2
            part = "Freq/Gain" if (addr - REG_EQ_DAC_BASE) % 2 == 0 else "Type/Q"
            return f"DAC (Headphone) EQ Band {idx} {part} [Allowlist]"
        if addr == REG_PGA_ADC:
            return "A_ADC mic analog PGA [Allowlist]"
        if addr == REG_PGA_DAC:
            return "A_DAC headphone analog PGA [Allowlist]"
        if addr == REG_DIG_ADC:
            return "DIG_ADC mic digital gain [Allowlist: lock byte1=0x01]"
        if addr == REG_DIG_DAC:
            return "DIG_DAC headphone digital gain [Allowlist: lock byte1=0x02]"
        if addr in (0x71, 0x72, 0x73):
            return f"NoiseGate 0x{addr:02X} [Allowlist]"
        if addr in (0x78, 0x79):
            return f"Limiter 0x{addr:02X} [Allowlist]"
        return "Undefined / reserved [Blocked]"

    if addr in PROTECTED_REG_LABELS:
        return PROTECTED_REG_LABELS[addr]
    if addr == REG_EQ_ADC_EN:
        return "ADC (麦) EQ 开关 [白名单·仅改bit0]"
    if REG_EQ_ADC_BASE <= addr < REG_EQ_ADC_BASE + REG_EQ_BANDS * REG_EQ_STRIDE:
        idx = (addr - REG_EQ_ADC_BASE) // 2
        part = "Freq/Gain" if (addr - REG_EQ_ADC_BASE) % 2 == 0 else "Type/Q"
        return f"ADC (麦) EQ Band {idx} {part} [白名单]"
    if addr == REG_EQ_DAC_EN:
        return "DAC (耳机) EQ 开关 [白名单·仅改bit0]"
    if REG_EQ_DAC_BASE <= addr < REG_EQ_DAC_BASE + REG_EQ_BANDS * REG_EQ_STRIDE:
        idx = (addr - REG_EQ_DAC_BASE) // 2
        part = "Freq/Gain" if (addr - REG_EQ_DAC_BASE) % 2 == 0 else "Type/Q"
        return f"DAC (耳机) EQ Band {idx} {part} [白名单]"
    if addr == REG_PGA_ADC:
        return "A_ADC 麦克风模拟 PGA [白名单]"
    if addr == REG_PGA_DAC:
        return "A_DAC 耳机模拟 PGA [白名单]"
    if addr == REG_DIG_ADC:
        return "DIG_ADC 麦数字增益 [白名单·保护byte1=0x01]"
    if addr == REG_DIG_DAC:
        return "DIG_DAC 耳机数字增益 [白名单·锁死byte1=0x02]"
    if addr in (0x71, 0x72, 0x73):
        return f"NoiseGate 噪声门 0x{addr:02X} [白名单]"
    if addr in (0x78, 0x79):
        return f"Limiter 限幅器 0x{addr:02X} [白名单]"
    return "未定义/保留 [禁止写入]"
