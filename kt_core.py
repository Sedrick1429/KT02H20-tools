"""Core KT02H20 codec, backup/restore manager, presets, and safety wrappers."""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import stat
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from kt_hid_win import KTWinHID
from kt_safety import (
    EXPECTED_0x66_BYTE1,
    EXPECTED_MAGIC,
    REG_DIG_ADC,
    REG_DIG_DAC,
    REG_EQ_ADC_BASE,
    REG_EQ_ADC_EN,
    REG_EQ_BANDS,
    REG_EQ_DAC_BASE,
    REG_EQ_DAC_EN,
    REG_EQ_STRIDE,
    REG_FLAGS,
    REG_LIM_BASE,
    REG_MAGIC,
    REG_MANUF,
    REG_NG_BASE,
    REG_PGA_ADC,
    REG_PGA_DAC,
    REG_PRODUCT,
    REG_SERIAL,
    REG_TIMESTAMP,
    REG_VERSION,
    REG_VIDPID,
    WRITABLE_REGS,
    SafetyError,
    describe_reg,
    validate_dig_gain,
    validate_eq_band,
)

BASE_DIR = Path(__file__).resolve().parent
BACKUP_DIR = BASE_DIR / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

PGA_ADC_GAINS = ["0 dB", "-6 dB", "8 dB", "14 dB", "20 dB", "26 dB", "32 dB", "44 dB"]
PGA_DAC_GAINS = ["mute"] + [f"{1.5 * (i - 1) - 18:+.1f} dB" for i in range(1, 16)]
FILTER_TYPES = {0: "P", 1: "LPF", 2: "HPF", 3: "LS", 4: "HS"}
TYPE_IDS = {v: k for k, v in FILTER_TYPES.items()}
NG_FLAGS = 0x3C

# Built-in safe presets:
# - Replicates OpenPEQ target-curve tuning philosophies (MIT, Copyright (c) 2026 Johnny Guerra)
#   plus safety-first KT02H20 additions.
# - SAFETY: Applying a preset NEVER wipes register 0x66 byte1 (0x02). Each preset carries a
#   recommended_preamp_db (used ONLY if the user explicitly unlocks 0x66, still RMW-guarded)
#   and a conservative soft Limiter configuration to prevent clipping without touching 0x66.
BUILTIN_PRESETS: List[Dict] = [
    # ── OpenPEQ Universal Target Curves / Tuning Philosophies ──
    {
        "id": "flat",
        "name": "Flat Bypass",
        "name_en": "Flat Bypass",
        "badge": "0 dB Reset",
        "group": "target",
        "target": "dac",
        "desc": "硬件平直旁通复位：5 个频段全部归零 0 dB，恢复未染色原声。",
        "desc_en": "Hardware bypass reset: sets all 5 bands to 0 dB for uncolored stock playback.",
        "eq_en": False,
        "recommended_preamp_db": 0.0,
        "bands": [
            {"type": "LS", "freq": 60, "gain": 0.0, "q": 0.71},
            {"type": "P", "freq": 250, "gain": 0.0, "q": 1.00},
            {"type": "P", "freq": 1000, "gain": 0.0, "q": 1.00},
            {"type": "P", "freq": 3500, "gain": 0.0, "q": 1.00},
            {"type": "HS", "freq": 10000, "gain": 0.0, "q": 0.71},
        ],
    },
    {
        "id": "jm_1",
        "name": "JM-1 Target",
        "name_en": "JM-1 Target",
        "badge": "Modern Target",
        "group": "target",
        "target": "dac",
        "desc": "Jaytiss 现代人耳道阻抗目标：深沉耐听的超低频下潜，配合柔化后的 3 kHz 耳廓增益，久听自然。",
        "desc_en": "Jaytiss human ear-canal impedance target: deep sub-bass punch with a softened 3 kHz pinna gain.",
        "eq_en": True,
        "recommended_preamp_db": -3.5,
        "bands": [
            {"type": "LS", "freq": 65, "gain": 3.0, "q": 0.71},
            {"type": "P", "freq": 220, "gain": -1.2, "q": 1.20},
            {"type": "P", "freq": 2700, "gain": 1.8, "q": 1.30},
            {"type": "P", "freq": 5200, "gain": -1.5, "q": 2.20},
            {"type": "HS", "freq": 10500, "gain": 1.0, "q": 0.71},
        ],
        "lim": {"en": True, "soft": True, "point": -3, "rt": 250, "at": 10},
    },
    {
        "id": "ief_neutral",
        "name": "IEF Neutral",
        "name_en": "IEF Neutral",
        "badge": "Studio Flat",
        "group": "target",
        "target": "dac",
        "desc": "Crinacle 监听参考曲线：低频克制平直，2.8 kHz 耳廓增益舒展不刺激，适合杂食与监听参考。",
        "desc_en": "Crinacle studio reference target: linear unboosted bass with relaxed 2.8 kHz ear gain.",
        "eq_en": True,
        "recommended_preamp_db": -1.5,
        "bands": [
            {"type": "LS", "freq": 80, "gain": 0.0, "q": 0.71},
            {"type": "P", "freq": 250, "gain": 0.0, "q": 1.00},
            {"type": "P", "freq": 2800, "gain": 1.5, "q": 1.50},
            {"type": "P", "freq": 5000, "gain": -1.2, "q": 2.00},
            {"type": "HS", "freq": 10000, "gain": 0.0, "q": 0.71},
        ],
        "lim": {"en": True, "soft": True, "point": -2, "rt": 250, "at": 10},
    },
    {
        "id": "harman_2019v2",
        "name": "Harman In-Ear",
        "name_en": "Harman In-Ear",
        "badge": "2019 v2",
        "group": "target",
        "target": "dac",
        "desc": "哈曼 2019 v2 流行偏好曲线：强力超低频氛围与靠前人声耳廓增益，流行/电音抓耳（建议开限幅）。",
        "desc_en": "Harman 2019 v2 preference curve: prominent sub-bass shelf and forward ear gain (use Limiter).",
        "eq_en": True,
        "recommended_preamp_db": -3.5,
        "bands": [
            {"type": "LS", "freq": 105, "gain": 4.5, "q": 0.71},
            {"type": "P", "freq": 200, "gain": -1.5, "q": 1.10},
            {"type": "P", "freq": 2850, "gain": 2.5, "q": 1.40},
            {"type": "P", "freq": 4800, "gain": -1.0, "q": 2.20},
            {"type": "HS", "freq": 10000, "gain": 0.0, "q": 0.71},
        ],
        "lim": {"en": True, "soft": True, "point": -4, "rt": 250, "at": 10},
    },
    {
        "id": "bk_5128_df",
        "name": "B&K 5128 DF",
        "name_en": "B&K 5128 DF",
        "badge": "DF -10dB Tilt",
        "group": "target",
        "target": "dac",
        "desc": "B&K 5128 扩散场 -1 dB/oct 温润倾斜曲线：保留自然饱满的中低频厚度与 11 kHz 空气感。",
        "desc_en": "B&K 5128 HRTF diffuse field (-1 dB/oct tilt): natural lower-mid body and airy 11 kHz extension.",
        "eq_en": True,
        "recommended_preamp_db": -2.2,
        "bands": [
            {"type": "LS", "freq": 85, "gain": 2.0, "q": 0.71},
            {"type": "P", "freq": 280, "gain": 0.6, "q": 1.10},
            {"type": "P", "freq": 2650, "gain": 1.4, "q": 1.35},
            {"type": "P", "freq": 4600, "gain": -1.6, "q": 2.10},
            {"type": "HS", "freq": 11000, "gain": 0.8, "q": 0.71},
        ],
        "lim": {"en": True, "soft": True, "point": -2, "rt": 250, "at": 10},
    },
    {
        "id": "oratory_usound",
        "name": "Optimum HiFi",
        "name_en": "Optimum HiFi",
        "badge": "USound Target",
        "group": "target",
        "target": "dac",
        "desc": "Oratory1990 / USound 发烧偏好曲线：温润丰厚的中低频与顺滑人声密度，无哈曼中低频凹陷。",
        "desc_en": "Oratory1990 / USound preference curve: lush vocal density without mid-bass scoop or 3 kHz shout.",
        "eq_en": True,
        "recommended_preamp_db": -3.2,
        "bands": [
            {"type": "LS", "freq": 100, "gain": 3.2, "q": 0.71},
            {"type": "P", "freq": 240, "gain": 0.8, "q": 1.15},
            {"type": "P", "freq": 2750, "gain": 1.2, "q": 1.40},
            {"type": "P", "freq": 5400, "gain": -1.4, "q": 2.00},
            {"type": "HS", "freq": 10000, "gain": -0.8, "q": 0.71},
        ],
        "lim": {"en": True, "soft": True, "point": -3, "rt": 250, "at": 10},
    },
    {
        "id": "iso_loudness",
        "name": "Late-Night ISO",
        "name_en": "Late-Night ISO",
        "badge": "Low-SPL Contour",
        "group": "target",
        "target": "dac",
        "desc": "ISO 226 等响度夜间低音量补偿（<65 dB）：小音量聆听时找回超低频量感与极高频光泽。",
        "desc_en": "ISO 226 equal-loudness contour (<65 dB): restores sub-bass weight and top-octave sparkle.",
        "eq_en": True,
        "recommended_preamp_db": -3.5,
        "bands": [
            {"type": "LS", "freq": 60, "gain": 3.5, "q": 0.71},
            {"type": "P", "freq": 210, "gain": -0.8, "q": 1.25},
            {"type": "P", "freq": 3200, "gain": -1.6, "q": 1.60},
            {"type": "P", "freq": 6200, "gain": -0.6, "q": 2.00},
            {"type": "HS", "freq": 10500, "gain": 2.2, "q": 0.71},
        ],
        "lim": {"en": True, "soft": True, "point": -3, "rt": 250, "at": 10},
    },
    # ── OpenPEQ IEM Reference Profiles ──
    {
        "id": "bmasterx6",
        "name": "BASN BmasterX 6",
        "name_en": "BASN BmasterX 6",
        "badge": "1DD+3BA+2PZT",
        "group": "iem",
        "target": "dac",
        "desc": "收紧动圈中低频暖度、拉近人声，并压制 9.8 kHz 压电陶瓷尖峰。",
        "desc_en": "Tighten 8 mm mid-bass warmth, pull vocals forward, and tame the 9.8 kHz ceramic peak.",
        "eq_en": True,
        "recommended_preamp_db": -2.5,
        "bands": [
            {"type": "LS", "freq": 50, "gain": 2.2, "q": 0.71},
            {"type": "P", "freq": 195, "gain": -2.4, "q": 1.10},
            {"type": "P", "freq": 2200, "gain": 1.6, "q": 1.30},
            {"type": "P", "freq": 4500, "gain": -1.8, "q": 2.50},
            {"type": "P", "freq": 9800, "gain": -3.2, "q": 3.00},
        ],
        "lim": {"en": True, "soft": True, "point": -2, "rt": 250, "at": 10},
    },
    {
        "id": "ew300_silver",
        "name": "SIMGOT EW300 (Silver)",
        "name_en": "SIMGOT EW300 (Silver)",
        "badge": "Steel Nozzle",
        "group": "iem",
        "target": "dac",
        "desc": "兴戈银钢嘴（Simgot-Golden2023 目标）：增强超低频弹性并柔化中高频/PZT 能量。",
        "desc_en": "Simgot-Golden2023 target: sub-bass punch with smoothed upper-mid and PZT energy.",
        "eq_en": True,
        "recommended_preamp_db": -2.8,
        "bands": [
            {"type": "LS", "freq": 55, "gain": 2.5, "q": 0.71},
            {"type": "P", "freq": 220, "gain": -1.2, "q": 1.40},
            {"type": "P", "freq": 2800, "gain": -1.8, "q": 2.00},
            {"type": "P", "freq": 5200, "gain": -2.2, "q": 2.80},
            {"type": "HS", "freq": 10500, "gain": -1.5, "q": 0.71},
        ],
        "lim": {"en": True, "soft": True, "point": -3, "rt": 250, "at": 10},
    },
    {
        "id": "ew300_gold",
        "name": "SIMGOT EW300 (Gold)",
        "name_en": "SIMGOT EW300 (Gold)",
        "badge": "Copper Nozzle",
        "group": "iem",
        "target": "dac",
        "desc": "兴戈金铜嘴（H-2019 目标）：消除中低频闷糊感，恢复极高频空气感与微细节。",
        "desc_en": "H-2019 target: de-mud lower mids and restore top-end air and micro-detail.",
        "eq_en": True,
        "recommended_preamp_db": -2.2,
        "bands": [
            {"type": "LS", "freq": 45, "gain": 1.5, "q": 0.71},
            {"type": "P", "freq": 180, "gain": -2.2, "q": 1.20},
            {"type": "P", "freq": 2000, "gain": 1.8, "q": 1.40},
            {"type": "P", "freq": 4200, "gain": -1.0, "q": 2.20},
            {"type": "HS", "freq": 9500, "gain": 2.0, "q": 0.71},
        ],
        "lim": {"en": True, "soft": True, "point": -2, "rt": 250, "at": 10},
    },
    # ── Suite Original Utility Presets ──
    {
        "id": "iem_quiet_safe",
        "name": "高敏耳塞降底噪",
        "name_en": "Sensitive IEM Trim",
        "badge": "Safety Trim",
        "group": "utility",
        "target": "dac",
        "desc": "模拟 PGA (0x3B) 降到 -6.0 dB（同 JM12 默认）+ 软膝盖 -1 dB 限幅器，显著改善 1%~2% 音量过粗/底噪。",
        "desc_en": "Lowers analog PGA (0x3B) to -6.0 dB (JM12 default) with a -1 dB soft limiter to cut hiss & coarse low steps.",
        "pga_dac_idx": 9,
        "recommended_preamp_db": 0.0,
        "lim": {"en": True, "soft": True, "point": -1, "rt": 300, "at": 10},
    },
    {
        "id": "vocal_desibilance",
        "name": "人声清透去齿音",
        "name_en": "Vocal De-Sibilance",
        "badge": "Vocal Tuned",
        "group": "utility",
        "target": "dac",
        "desc": "轻提 2.2 kHz 人声质感，柔化 6.5 kHz 齿音峰，久听不累。",
        "desc_en": "Gently brings forward 2.2 kHz vocal presence while taming harsh 6.5 kHz sibilance.",
        "eq_en": True,
        "recommended_preamp_db": -2.0,
        "bands": [
            {"type": "LS", "freq": 80, "gain": 0.5, "q": 0.707},
            {"type": "P", "freq": 350, "gain": -1.0, "q": 1.400},
            {"type": "P", "freq": 2200, "gain": 2.0, "q": 1.200},
            {"type": "P", "freq": 6500, "gain": -2.5, "q": 2.500},
            {"type": "HS", "freq": 11000, "gain": 0.5, "q": 0.707},
        ],
        "lim": {"en": True, "soft": True, "point": -2, "rt": 250, "at": 10},
    },
    {
        "id": "gaming_footsteps",
        "name": "FPS 听声辨位",
        "name_en": "FPS Footsteps",
        "badge": "Gaming",
        "group": "utility",
        "target": "dac",
        "desc": "切掉 80 Hz 以下隆隆爆炸声，增强 2.5~6 kHz 脚步与换弹细节。",
        "desc_en": "High-passes sub-80 Hz rumble and lifts 2.5-6 kHz footstep and reload cues.",
        "eq_en": True,
        "recommended_preamp_db": -2.5,
        "bands": [
            {"type": "HPF", "freq": 80, "gain": 0.0, "q": 0.707},
            {"type": "P", "freq": 250, "gain": -2.0, "q": 1.200},
            {"type": "P", "freq": 1800, "gain": 1.5, "q": 1.400},
            {"type": "P", "freq": 3200, "gain": 2.5, "q": 1.500},
            {"type": "P", "freq": 6000, "gain": 1.5, "q": 1.800},
        ],
        "lim": {"en": True, "soft": True, "point": -2, "rt": 200, "at": 5},
    },
    {
        "id": "mic_voice_chat",
        "name": "开黑麦克风清晰 + 噪声门",
        "name_en": "Voice Chat Mic + Gate",
        "badge": "ADC Voice",
        "group": "adc",
        "target": "adc",
        "desc": "90 Hz 高通去喷麦/低频嗡声，3 kHz 提清晰度，开启温和噪声门压键盘声。",
        "desc_en": "90 Hz high-pass cuts plosives/hum, 3 kHz boosts clarity, gentle NoiseGate suppresses keyboard noise.",
        "eq_en": True,
        "bands": [
            {"type": "HPF", "freq": 90, "gain": 0.0, "q": 0.707},
            {"type": "P", "freq": 350, "gain": -1.5, "q": 1.200},
            {"type": "P", "freq": 3000, "gain": 2.0, "q": 1.200},
            {"type": "P", "freq": 6500, "gain": -1.0, "q": 2.000},
            {"type": "LPF", "freq": 14000, "gain": 0.0, "q": 0.707},
        ],
        "ng": {"en": True, "gatevol": -30, "thhigh": -38, "thlow": -45, "rt": 20, "at": 10, "noiset": 500},
    },
]


# ── Pure encode / decode helpers ──────────────────────────────────────────────

def _decode_ascii(regs: Dict[int, int], start: int, count: int) -> str:
    chars: List[str] = []
    for i in range(count):
        v = regs.get(start + i)
        if v is None:
            break
        for b in v.to_bytes(4, "little"):
            if 32 <= b < 127:
                chars.append(chr(b))
    return "".join(chars).strip()


def _signed_byte_to_db(b: int) -> float:
    return (b - 256 if b >= 0x80 else b) / 2.0


def _db_to_signed_byte(db: float) -> int:
    validate_dig_gain(db)
    v = int(round(db * 2.0))
    return v & 0xFF


def _ng_byte_to_db(b: int) -> int:
    return b - 256


def _db_to_ng_byte(db: int) -> int:
    v = 256 + int(round(db))
    if not (0 <= v <= 255):
        raise SafetyError(f"DRC 阈值 {db} dB 超出范围 (-256..-1 dB)")
    return v


def decode_eq_band(va: int, vb: int, compensate_2x: bool = False) -> Dict:
    raw_freq = (va >> 16) & 0xFFFF
    lo16 = va & 0xFFFF
    if lo16 >= 0x8000:
        lo16 -= 0x10000
    ftype = (vb >> 16) & 0x7
    q = (vb & 0xFFFF) / 1000.0
    eff_freq = raw_freq * 2 if compensate_2x else raw_freq
    return {
        "freq": eff_freq,
        "raw_freq": raw_freq,
        "gain": round(lo16 / 10.0, 1),
        "ftype": ftype,
        "type": FILTER_TYPES.get(ftype, "P"),
        "q": round(q, 3),
    }


def encode_eq_band(freq: float, gain: float, q: float, ftype: int, compensate_2x: bool = False) -> Tuple[int, int]:
    validate_eq_band(freq, gain, q, ftype)
    raw_freq = int(round(freq / 2.0)) if compensate_2x else int(round(freq))
    raw_freq = max(1, min(65535, raw_freq))
    g10 = int(round(gain * 10.0)) & 0xFFFF
    q1000 = int(round(q * 1000.0)) & 0xFFFF
    va = (raw_freq << 16) | g10
    vb = ((ftype & 0x7) << 16) | q1000
    return va, vb


def decode_state(dev: Dict, regs: Dict[int, int]) -> Dict:
    r66 = regs.get(REG_DIG_DAC, 0)
    r66_b1 = (r66 >> 8) & 0xFF
    r65 = regs.get(REG_DIG_ADC, 0)
    r65_b1 = (r65 >> 8) & 0xFF
    pga_adc = regs.get(REG_PGA_ADC, 0) & 0xFF
    pga_dac = regs.get(REG_PGA_DAC, 0) & 0xFF
    vp = regs.get(REG_VIDPID, 0)
    v71 = regs.get(REG_NG_BASE, 0)
    v72 = regs.get(REG_NG_BASE + 1, 0)
    v73 = regs.get(REG_NG_BASE + 2, 0)
    v78 = regs.get(REG_LIM_BASE, 0)
    v79 = regs.get(REG_LIM_BASE + 1, 0)
    flags = regs.get(REG_FLAGS, 0)

    def _bands(base: int) -> List[Dict]:
        out = []
        for i in range(REG_EQ_BANDS):
            a = base + i * REG_EQ_STRIDE
            out.append({"index": i, **decode_eq_band(regs.get(a, 0), regs.get(a + 1, 0), compensate_2x=False)})
        return out

    return {
        "device": dev,
        "info": {
            "marker": _decode_ascii(regs, 0x00, 1),
            "version": _decode_ascii(regs, REG_VERSION, 2),
            "build_date": _decode_ascii(regs, REG_TIMESTAMP, 6),
            "build_hash": _decode_ascii(regs, 0x10, 2),
            "vendor": _decode_ascii(regs, REG_MANUF, 8),
            "product": _decode_ascii(regs, REG_PRODUCT, 8),
            "serial": _decode_ascii(regs, REG_SERIAL, 7),
            "nvram_vidpid": f"0x{vp & 0xFFFF:04X}:0x{(vp >> 16) & 0xFFFF:04X}" if vp else "?",
            "magic": f"0x{regs.get(REG_MAGIC, 0):08X}",
            "protocol_flags": f"0x{flags:08X}",
            "single_dac": bool(flags & 0x200),
        },
        "health": {
            "reg_0x66_hex": f"0x{r66:08X}",
            "reg_0x66_byte1": f"0x{r66_b1:02X}",
            "reg_0x66_ok": r66_b1 == EXPECTED_0x66_BYTE1,
            "reg_0x65_hex": f"0x{r65:08X}",
            "reg_0x65_ok": r65_b1 == 0x01,
            "magic_ok": regs.get(REG_MAGIC) == EXPECTED_MAGIC,
        },
        "volume": {
            "pga_adc_idx": pga_adc,
            "pga_adc_label": PGA_ADC_GAINS[pga_adc] if pga_adc < len(PGA_ADC_GAINS) else "?",
            "pga_dac_idx": pga_dac,
            "pga_dac_label": PGA_DAC_GAINS[pga_dac] if pga_dac < len(PGA_DAC_GAINS) else "?",
            "dig_adc_db": _signed_byte_to_db(r65 & 0xFF),
            "dig_dac_db": _signed_byte_to_db(r66 & 0xFF),
        },
        "eq_adc": {
            "en": bool(regs.get(REG_EQ_ADC_EN, 0) & 1),
            "raw_en": f"0x{regs.get(REG_EQ_ADC_EN, 0):08X}",
            "bands": _bands(REG_EQ_ADC_BASE),
        },
        "eq_dac": {
            "en": bool(regs.get(REG_EQ_DAC_EN, 0) & 1),
            "raw_en": f"0x{regs.get(REG_EQ_DAC_EN, 0):08X}",
            "bands": _bands(REG_EQ_DAC_BASE),
        },
        "ng": {
            "en": bool((v71 >> 24) & 0x80),
            "flags": (v71 >> 24) & 0x7F,
            "gatevol": _ng_byte_to_db((v71 >> 16) & 0xFF),
            "thhigh": _ng_byte_to_db((v71 >> 8) & 0xFF),
            "thlow": _ng_byte_to_db(v71 & 0xFF),
            "rt": (v72 >> 16) & 0xFFFF,
            "at": v72 & 0xFFFF,
            "noiset": (v73 >> 16) & 0xFFFF,
            "hold": v73 & 0xFFFF,
        },
        "lim": {
            "en": bool((v78 >> 24) & 0x80),
            "soft": bool((v78 >> 24) & 0x40),
            "point": _ng_byte_to_db(v78 & 0xFF),
            "rt": (v79 >> 16) & 0xFFFF,
            "at": v79 & 0xFFFF,
        },
    }


def _backup_hash(regs_hex: Dict[str, str]) -> str:
    payload = json.dumps(regs_hex, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _sanitize_name(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_\-\u4e00-\u9fff]+", "_", (name or "").strip())
    return cleaned[:48].strip("_") or "snapshot"


def build_backup_record(
    regs: Dict[int, int],
    *,
    label: str,
    vid_hex: str,
    pid_hex: str,
    locked: bool = False,
    source: str = "live_dump",
    note: str = "",
) -> Dict:
    regs_hex = {f"0x{a:02X}": f"0x{v:08X}" for a, v in sorted(regs.items())}
    dsp_hex = {f"0x{a:02X}": f"0x{regs[a]:08X}" for a in sorted(WRITABLE_REGS) if a in regs}
    return {
        "schema": "kt02h20-backup-v1",
        "label": label,
        "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "vid_hex": vid_hex,
        "pid_hex": pid_hex,
        "locked": bool(locked),
        "source": source,
        "note": note,
        "magic": f"0x{regs.get(REG_MAGIC, 0):08X}",
        "reg_0x66": f"0x{regs.get(REG_DIG_DAC, 0):08X}",
        "sha256_all_regs": _backup_hash(regs_hex),
        "sha256_dsp_regs": _backup_hash(dsp_hex),
        "dsp_regs": dsp_hex,
        "all_regs": regs_hex,
    }


def verify_backup_record(rec: Dict) -> Dict[int, int]:
    """Verify backup schema, magic, SHA-256 checksums, and 0x66 integrity.
    Returns allowlisted integer {addr: val} ready for restore."""
    if not isinstance(rec, dict) or rec.get("schema") != "kt02h20-backup-v1":
        raise SafetyError("备份格式不支持（需要 kt02h20-backup-v1）")
    all_regs = rec.get("all_regs")
    dsp_regs = rec.get("dsp_regs")
    if not isinstance(all_regs, dict) or not isinstance(dsp_regs, dict):
        raise SafetyError("备份文件缺少寄存器表")
    if _backup_hash(all_regs) != rec.get("sha256_all_regs"):
        raise SafetyError("备份完整性校验失败：all_regs SHA-256 不匹配（文件可能被篡改或损坏）")
    if _backup_hash(dsp_regs) != rec.get("sha256_dsp_regs"):
        raise SafetyError("备份完整性校验失败：dsp_regs SHA-256 不匹配（文件可能被篡改或损坏）")
    magic_s = all_regs.get(f"0x{REG_MAGIC:02X}")
    if not magic_s or int(magic_s, 16) != EXPECTED_MAGIC:
        raise SafetyError(f"备份魔数不匹配：{magic_s}（期望 0x{EXPECTED_MAGIC:08X}）")
    out: Dict[int, int] = {}
    for k, v in dsp_regs.items():
        addr = int(k, 16)
        val = int(v, 16)
        if addr not in WRITABLE_REGS:
            raise SafetyError(f"备份包含非白名单寄存器 0x{addr:02X}，已拒绝导入/还原")
        if addr == REG_DIG_DAC and ((val >> 8) & 0xFF) != EXPECTED_0x66_BYTE1:
            raise SafetyError(
                f"备份中的 0x66 为 0x{val:08X}（byte1 != 0x02），疑似被 OpenPEQ 污染，拒绝恢复！"
            )
        if addr == REG_DIG_ADC and ((val >> 8) & 0xFF) != 0x01:
            raise SafetyError(f"备份中的 0x65 为 0x{val:08X}（byte1 != 0x01），拒绝恢复！")
        out[addr] = val
    if REG_DIG_DAC not in out:
        raise SafetyError("备份缺少 0x66，拒绝不完整还原")
    return out


class KTManager:
    def __init__(self, hid: Optional[KTWinHID] = None, backup_dir: Optional[Path] = None) -> None:
        self.hid = hid or KTWinHID()
        self.backup_dir = Path(backup_dir) if backup_dir else BACKUP_DIR
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def has_factory_backup(self) -> bool:
        return any(it.get("locked") and it.get("valid") for it in self.list_backups())

    def get_status(self) -> Dict:
        dev, regs = self.hid.read_all_256()
        state = decode_state(dev, regs)
        state["presets"] = BUILTIN_PRESETS
        state["has_factory_backup"] = self.has_factory_backup()
        return state

    def get_raw_256(self, lang: str = "zh") -> Dict:
        dev, regs = self.hid.read_all_256()
        rows = []
        for a in range(256):
            v = regs.get(a)
            if v is None:
                continue
            asc = "".join(chr(b) if 32 <= b < 127 else "." for b in v.to_bytes(4, "little"))
            rows.append({
                "addr": a,
                "addr_hex": f"0x{a:02X}",
                "val": v,
                "val_hex": f"0x{v:08X}",
                "ascii": asc,
                "writable": a in WRITABLE_REGS,
                "desc": describe_reg(a, lang=lang),
            })
        return {"device": dev, "total": len(rows), "rows": rows}

    def create_backup(self, label: str = "", locked: bool = False, filename: Optional[str] = None, note: str = "") -> Dict:
        dev, regs = self.hid.read_all_256()
        return self._write_backup_files(dev, regs, label=label, locked=locked, filename=filename, note=note)

    def _write_backup_files(
        self,
        dev: Dict,
        regs: Dict[int, int],
        *,
        label: str,
        locked: bool,
        filename: Optional[str],
        note: str,
    ) -> Dict:
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        tag = _sanitize_name(label or f"snapshot_{ts}")
        fname = filename or f"user_{ts}_{tag}.json"
        if Path(fname).name != fname:
            raise SafetyError("非法备份文件名")
        path = self.backup_dir / fname
        if path.exists():
            try:
                existing = json.loads(path.read_text(encoding="utf-8"))
                if existing.get("locked"):
                    raise SafetyError(f"安全拦截：{fname} 是已锁定的出厂备份，禁止覆盖！")
            except json.JSONDecodeError:
                pass
        rec = build_backup_record(
            regs,
            label=label or tag,
            vid_hex=dev["vid_hex"],
            pid_hex=dev["pid_hex"],
            locked=locked,
            source="live_dump",
            note=note,
        )
        path.write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
        if locked:
            try:
                os.chmod(path, stat.S_IREAD)
            except OSError:
                pass
        return {"filename": fname, "path": str(path), "meta": self._backup_meta(fname, rec)}

    def create_factory_backup_pair(self, dual_copy: bool = True, note: str = "") -> Dict:
        """First-run onboarding: snapshot live 256 regs into 1 or 2 locked read-only factory backups."""
        dev, regs = self.hid.read_all_256()
        r66 = regs.get(REG_DIG_DAC, 0)
        if ((r66 >> 8) & 0xFF) != EXPECTED_0x66_BYTE1:
            raise SafetyError(
                f"当前 0x66=0x{r66:08X}（byte1 != 0x02），疑似异常状态，暂不锁定为出厂备份！"
            )
        vid_s = dev["vid_hex"][2:]
        pid_s = dev["pid_hex"][2:]
        f1 = f"factory_{vid_s}_{pid_s}_initial.json"
        f2 = f"factory_{vid_s}_{pid_s}_mirror.json"
        if (self.backup_dir / f1).exists():
            raise SafetyError(f"已存在出厂备份 {f1}，禁止覆盖。")
        saved = [
            self._write_backup_files(
                dev,
                regs,
                label=f"Factory Backup #1 ({vid_s}:{pid_s})",
                locked=True,
                filename=f1,
                note=note or "First-run live 256-register factory snapshot (SHA-256 verified, read-only locked).",
            )
        ]
        if dual_copy and not (self.backup_dir / f2).exists():
            saved.append(
                self._write_backup_files(
                    dev,
                    regs,
                    label=f"Factory Backup #2 Mirror ({vid_s}:{pid_s})",
                    locked=True,
                    filename=f2,
                    note=note or "Mirror copy of the first-run factory snapshot (read-only locked).",
                )
            )
        return {"device": dev, "saved": saved, "has_factory_backup": True}

    def _backup_meta(self, fname: str, rec: Dict) -> Dict:
        valid = True
        err = None
        try:
            verify_backup_record(rec)
        except Exception as exc:
            valid = False
            err = str(exc)
        return {
            "filename": fname,
            "label": rec.get("label", fname),
            "created_at": rec.get("created_at", ""),
            "vid_hex": rec.get("vid_hex", "?"),
            "pid_hex": rec.get("pid_hex", "?"),
            "locked": bool(rec.get("locked", False)),
            "source": rec.get("source", ""),
            "note": rec.get("note", ""),
            "reg_0x66": rec.get("reg_0x66", "?"),
            "sha256_short": str(rec.get("sha256_dsp_regs", ""))[:16],
            "reg_count": len(rec.get("all_regs", {})),
            "dsp_count": len(rec.get("dsp_regs", {})),
            "valid": valid,
            "error": err,
        }

    def list_backups(self) -> List[Dict]:
        items: List[Dict] = []
        for p in sorted(self.backup_dir.glob("*.json")):
            try:
                rec = json.loads(p.read_text(encoding="utf-8"))
                items.append(self._backup_meta(p.name, rec))
            except Exception as exc:
                items.append({"filename": p.name, "label": p.name, "valid": False, "error": str(exc), "locked": False})
        items.sort(key=lambda x: (not x.get("locked", False), x.get("filename", "")))
        return items

    def load_backup(self, filename: str) -> Dict:
        if Path(filename).name != filename or not filename.endswith(".json"):
            raise SafetyError("非法备份文件名")
        p = self.backup_dir / filename
        if not p.is_file():
            raise FileNotFoundError(f"备份文件不存在：{filename}")
        return json.loads(p.read_text(encoding="utf-8"))

    def import_backup_json(self, rec: Dict, label: Optional[str] = None) -> Dict:
        verify_backup_record(rec)
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        tag = _sanitize_name(label or rec.get("label") or "imported")
        fname = f"user_{ts}_{tag}.json"
        rec_copy = dict(rec)
        rec_copy["locked"] = False
        if label:
            rec_copy["label"] = label
        path = self.backup_dir / fname
        path.write_text(json.dumps(rec_copy, indent=2, ensure_ascii=False), encoding="utf-8")
        return {"filename": fname, "meta": self._backup_meta(fname, rec_copy)}

    def delete_backup(self, filename: str) -> Dict:
        rec = self.load_backup(filename)
        if rec.get("locked"):
            raise SafetyError(f"安全拦截：{filename} 是已锁定的出厂备份，禁止删除！")
        (self.backup_dir / filename).unlink()
        return {"deleted": filename}

    def restore_backup(self, filename: str, *, commit: bool = False) -> Dict:
        rec = self.load_backup(filename)
        dsp_map = verify_backup_record(rec)
        # Put 0x66 first so volume path is immediately healthy
        ops = [(REG_DIG_DAC, dsp_map[REG_DIG_DAC])]
        for addr in sorted(dsp_map.keys()):
            if addr != REG_DIG_DAC:
                ops.append((addr, dsp_map[addr]))
        dev, results = self.hid.write_batch(ops)
        commit_res = None
        if commit:
            commit_res = self.hid.commit_nvram()
        return {
            "restored_from": filename,
            "device": dev,
            "count": len(results),
            "all_ok": all(r["ok"] for r in results),
            "results": results,
            "commit": commit_res,
        }

    def apply_patch(self, patch: Dict) -> Dict:
        """Apply partial safe DSP configuration in RAM with RMW protection & readback."""
        compensate_2x = bool(patch.get("compensate_2x", False))

        def _build_ops(read_fn) -> List[Tuple[int, int]]:
            ops: List[Tuple[int, int]] = []

            if "pga_dac_idx" in patch and patch["pga_dac_idx"] is not None:
                idx = int(patch["pga_dac_idx"])
                if not (0 <= idx <= 15):
                    raise SafetyError(f"A_DAC 索引必须在 0..15，收到 {idx}")
                ops.append((REG_PGA_DAC, idx))

            if "pga_adc_idx" in patch and patch["pga_adc_idx"] is not None:
                idx = int(patch["pga_adc_idx"])
                if not (0 <= idx <= 7):
                    raise SafetyError(f"A_ADC 索引必须在 0..7，收到 {idx}")
                ops.append((REG_PGA_ADC, idx))

            # Digital gains: strictly Read-Modify-Write preserving byte1..3!
            if "dig_dac_db" in patch and patch["dig_dac_db"] is not None:
                cur = read_fn(REG_DIG_DAC)
                if cur is None or ((cur >> 8) & 0xFF) != EXPECTED_0x66_BYTE1:
                    raise SafetyError(
                        f"安全拦截：当前 0x66={hex(cur) if cur is not None else 'None'}，byte1 异常，请先从出厂备份恢复 0x66！"
                    )
                b0 = _db_to_signed_byte(float(patch["dig_dac_db"]))
                ops.append((REG_DIG_DAC, (cur & ~0xFF) | b0))

            if "dig_adc_db" in patch and patch["dig_adc_db"] is not None:
                cur = read_fn(REG_DIG_ADC)
                if cur is None or ((cur >> 8) & 0xFF) != 0x01:
                    raise SafetyError(
                        f"安全拦截：当前 0x65={hex(cur) if cur is not None else 'None'}，byte1 异常！"
                    )
                b0 = _db_to_signed_byte(float(patch["dig_adc_db"]))
                ops.append((REG_DIG_ADC, (cur & ~0xFF) | b0))

            for key, en_addr, base_addr in (
                ("eq_dac", REG_EQ_DAC_EN, REG_EQ_DAC_BASE),
                ("eq_adc", REG_EQ_ADC_EN, REG_EQ_ADC_BASE),
            ):
                blk = patch.get(key)
                if not isinstance(blk, dict):
                    continue
                if "bands" in blk and isinstance(blk["bands"], list):
                    for i, b in enumerate(blk["bands"][:REG_EQ_BANDS]):
                        ft_raw = b.get("ftype", TYPE_IDS.get(str(b.get("type", "P")).upper(), 0))
                        va, vb = encode_eq_band(
                            float(b["freq"]),
                            float(b["gain"]),
                            float(b["q"]),
                            int(ft_raw),
                            compensate_2x=compensate_2x if key == "eq_dac" else False,
                        )
                        addr_a = base_addr + i * REG_EQ_STRIDE
                        ops.append((addr_a, va))
                        ops.append((addr_a + 1, vb))
                if "en" in blk and blk["en"] is not None:
                    cur = read_fn(en_addr)
                    if cur is None:
                        raise SafetyError(f"读取 0x{en_addr:02X} 失败，中止写入")
                    # Preserve upper bits (e.g. 0x02 on 0x18 and 0x24)!
                    new_v = (cur | 1) if bool(blk["en"]) else (cur & ~1)
                    ops.append((en_addr, new_v))

            if isinstance(patch.get("ng"), dict):
                ng = patch["ng"]
                c71 = read_fn(REG_NG_BASE)
                c72 = read_fn(REG_NG_BASE + 1)
                c73 = read_fn(REG_NG_BASE + 2)
                if c71 is None or c72 is None or c73 is None:
                    raise SafetyError("读取 NoiseGate 当前值失败")
                en = bool(ng["en"]) if "en" in ng else bool((c71 >> 24) & 0x80)
                flags = (c71 >> 24) & 0x7F or NG_FLAGS
                gv = int(ng.get("gatevol", _ng_byte_to_db((c71 >> 16) & 0xFF)))
                thh = int(ng.get("thhigh", _ng_byte_to_db((c71 >> 8) & 0xFF)))
                thl = int(ng.get("thlow", _ng_byte_to_db(c71 & 0xFF)))
                rt = max(1, min(5000, int(ng.get("rt", (c72 >> 16) & 0xFFFF))))
                at = max(1, min(5000, int(ng.get("at", c72 & 0xFFFF))))
                noiset = max(10, min(10000, int(ng.get("noiset", (c73 >> 16) & 0xFFFF))))
                hold = (c73 & 0xFFFF) or 0x000A
                b3 = flags | (0x80 if en else 0x00)
                v71 = (b3 << 24) | (_db_to_ng_byte(gv) << 16) | (_db_to_ng_byte(thh) << 8) | _db_to_ng_byte(thl)
                ops.append((REG_NG_BASE, v71))
                ops.append((REG_NG_BASE + 1, (rt << 16) | at))
                ops.append((REG_NG_BASE + 2, (noiset << 16) | hold))

            if isinstance(patch.get("lim"), dict):
                lm = patch["lim"]
                c78 = read_fn(REG_LIM_BASE)
                c79 = read_fn(REG_LIM_BASE + 1)
                if c78 is None or c79 is None:
                    raise SafetyError("读取 Limiter 当前值失败")
                en = bool(lm["en"]) if "en" in lm else bool((c78 >> 24) & 0x80)
                soft = bool(lm["soft"]) if "soft" in lm else bool((c78 >> 24) & 0x40)
                pt = int(lm.get("point", _ng_byte_to_db(c78 & 0xFF)))
                if not (-36 <= pt <= -1):
                    raise SafetyError(f"Limiter 阈值 {pt} dB 超出安全范围 (-36..-1 dB)")
                rt = max(1, min(5000, int(lm.get("rt", (c79 >> 16) & 0xFFFF))))
                at = max(1, min(5000, int(lm.get("at", c79 & 0xFFFF))))
                b3 = (0x80 if en else 0x00) | (0x40 if soft else 0x00)
                v78 = (b3 << 24) | _db_to_ng_byte(pt)
                ops.append((REG_LIM_BASE, v78))
                ops.append((REG_LIM_BASE + 1, (rt << 16) | at))

            if not ops:
                raise SafetyError("没有需要写入的有效参数")
            return ops

        dev, results = self.hid.read_modify_write(_build_ops)
        return {
            "device": dev,
            "count": len(results),
            "all_ok": all(r["ok"] for r in results),
            "results": results,
            "note": "已写入 RAM（即时生效，未写入 Flash；拔插会还原，确认满意后再点“固化到 Flash”）。",
        }
