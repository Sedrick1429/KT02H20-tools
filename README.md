<a id="top"></a>

<div align="center">

# KT02H20 Safe DSP Console

**Safety-First, Allowlisted Windows DSP Control Hub & Backup Vault for KTMicro KT02H20 Dongles**

*Zero kernel drivers · Zero firmware flashing · Zero `pip` packages · Any modern browser (`127.0.0.1` Web UI) · Full EN / 中文*

<p>
  <img src="https://img.shields.io/badge/OS-Windows%2010%20%2F%2011-0078D6?style=for-the-badge&logo=windows" alt="Windows 10/11" />
  <img src="https://img.shields.io/badge/Python-3.8%2B%20Stdlib-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.8+" />
  <img src="https://img.shields.io/badge/Browser-Firefox%20%7C%20Chrome%20%7C%20Edge-FF7139?style=for-the-badge&logo=firefoxbrowser&logoColor=white" alt="Firefox Chrome Edge" />
  <img src="https://img.shields.io/badge/Transport-Win32%20HID%20(0x4B)-10B981?style=for-the-badge" alt="Win32 HID 0x4B" />
  <img src="https://img.shields.io/badge/Dependencies-Zero%20pip%20Packages-8B5CF6?style=for-the-badge" alt="Zero Dependencies" />
</p>

<p>
  <strong>Select Language / 选择语言：</strong>
  <a href="#english"><strong>🇬🇧 English</strong></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="#简体中文"><strong>🇨🇳 简体中文</strong></a>
</p>

</div>

---

```mermaid
flowchart LR
  UI["Web DSP Console (127.0.0.1:8765 · Firefox / Chrome / Edge · EN/ZH)"] <--> SRV["Local HTTP Bridge (server.py)"]
  CLI["CLI Tool (ktctl.py)"] <--> CORE
  SRV <--> CORE["Codec, Presets & Backup Vault (kt_core.py)"]
  CORE <--> SAFE["Hard Safety Allowlist & 0x66 Lock (kt_safety.py)"]
  SAFE <--> HID["Pure Win32 User-Mode HID (kt_hid_win.py)"]
  HID <-->|"Report 0x4B (11B · 0x52 / 0x57 / 0x53)"| HW["KT02H20 Dongle (0x0BDA:0x0023 / 0x31B2:0x0111)"]
```

---

## English

> **Switch Language:** **English** | [简体中文](#简体中文)

### Overview

**KT02H20 Safe DSP Console** is a lightweight, zero-dependency, safety-first control workbench for **KTMicro KT02H20** USB-C audio DSP dongles—including dual-mode OEM/rebadged units that switch USB IDs between **TRS No-Mic (`0x0BDA:0x0023`)** and **TRRS Mic (`0x31B2:0x0111`)** (such as dongles labeled `CX31993+MAX97220 PRO`).

Instead of relying on WebHID or risky firmware cross-flashing, all USB communication runs locally inside pure Python Win32 user-mode HID (`SetupAPI` + `hid.dll` + overlapped `WriteFile`/`ReadFile`). Every outgoing 11-byte `Report ID 0x4B` packet is validated against a strict register allowlist, **permanently blocking bootloader (`0x54`) and clear-flash (`0x43`) commands** and locking sensitive upper bytes (`0x66 byte1 = 0x02`, `0x65 byte1 = 0x01`) against corruption.

### System Requirements & Prerequisites

| Item | Requirement / Condition | Notes |
| :--- | :--- | :--- |
| **Operating System** | **Windows 10 / Windows 11** (`x64` / `x86`) | Uses native Win32 DLLs (`hid.dll`, `setupapi.dll`, `kernel32.dll`). Linux/macOS are not supported. |
| **Python Runtime** | **Python 3.8+** (tested on **Python 3.11**) | **Stdlib only**—zero third-party `pip` packages (see [`requirements.txt`](./requirements.txt)). |
| **PATH Setup** | `py` launcher or `python.exe` in `PATH` | Required when double-clicking `start_ui.bat`. Verified against the Windows Store stub. |
| **Web Browser** | **Firefox / Chrome / Edge** | No WebHID required; renders the offline `http://127.0.0.1:8765/` console with zero external CDN requests. |
| **Hardware Device** | **KTMicro KT02H20** (`0x31B2:0x0111` / `0x0BDA:0x0023`) | Validated on magic `0xE1 = 0x12345678`, `FW v1.0.1` (`Apr 22 2024`, `0x66 byte1 = 0x02`, `0x65 byte1 = 0x01`). |
| **Local Port** | `127.0.0.1:8765` (auto-fallback `+20` ports) | Loopback-only HTTP server with `Host`, cross-origin `Origin`, path-traversal, and CSP guards. |

### Safety & Feature Comparison

| Capability | Generic WebHID Tools (e.g. unguarded `0x0BDA:0x0023`) | KT02H20 Safe DSP Console |
| :--- | :--- | :--- |
| **Browser Support** | Chromium-only (WebHID) | **Firefox, Chrome, Edge** (local `127.0.0.1` HTTP bridge) |
| **Register `0x66` Protection** | Writing `[gain, 0, 0, 0]` to `0x0BDA:0x0023` wipes `byte1` (`0x02 → 0x00`), causing volume lockout / loud minimum volume | **Locked by default**; even when unlocked, enforces Read-Modify-Write keeping **`byte1 = 0x02`** (and **`0x65 byte1 = 0x01`**) |
| **Bootloader / Wipe Commands** | Tools often expose `0x54` / `0x43` | **Permanently blocked** in `kt_safety.py`; `0x40..0x5B`, `0x11`, and unknown regs are read-only |
| **Tuning Workflow** | Easy to overwrite NVRAM accidentally | **RAM-first live audition** (unplug to revert) + explicit **`0x53 COMMIT`** with `confirm=COMMIT` and pre-commit `0x66`/`0x65` checks |
| **Backup & Rollback** | Optional / manual | **First-run Backup Wizard** auto-prompts new users to save 1–2 locked, read-only, SHA-256 verified full 256-register snapshots locally |
| **DAC + ADC DSP** | Usually DAC PEQ only | Full **DAC 5-band PEQ**, **ADC 5-band PEQ**, analog **PGA (`0x3B` / `0x3A`)**, **Limiter**, and **NoiseGate** |
| **Post-Commit Re-Enumeration** | Immediate refresh can fail mid-reconnect | Waits and polls up to `8s` for USB re-enumeration, then re-verifies `0xE1` and `0x66` |
| **Localization** | Single language | Complete live **English / 简体中文** toggle persisted in `localStorage` |

### Quick Start

1. **Optional Dependency Check** (zero downloads; confirms Python stdlib environment):
   ```powershell
   pip install -r requirements.txt
   ```
2. **Launch Web Console** (portable pure-ASCII CRLF `start_ui.bat`—works on any Windows code page):
   - Double-click **`start_ui.bat`**, or run in terminal:
     ```powershell
     python server.py --open
     ```
   - It works in **any modern browser** (Chrome, Edge, Firefox, etc.—no WebHID required). If a tab does not open automatically, paste the printed `http://127.0.0.1:8765/` URL into your preferred browser.
3. **First-Time Backup Wizard (Recommended)**:
   - Because this repository does **not** include any personal backups (`backups/*.json` is git-ignored), new users automatically see a **First-Time Setup** modal on launch.
   - Click **Save Factory Backup** to capture **2 independent, read-only, SHA-256 verified** snapshots of *your own* dongle into `backups/`.
4. **CLI Usage (`ktctl.py`)**:
   ```powershell
   python ktctl.py status                                          # Health check & decoded DSP state
   python ktctl.py dump                                            # Read-only dump of all 256 registers
   python ktctl.py backups                                         # List local backup vault
   python ktctl.py backup --label "my_tuning"                      # Save full 256-reg snapshot
   python ktctl.py restore factory_0BDA_0023_initial.json          # Restore to RAM (instant)
   python ktctl.py restore factory_0BDA_0023_initial.json --commit # Restore & persist via 0x53
   python ktctl.py pga-dac 9                                       # Analog PGA 0x3B -> -6.0 dB (RAM)
   python ktctl.py lim --en 1 --soft 1 --point -2                  # Soft limiter -> -2 dB (RAM)
   python ktctl.py commit                                          # Persist RAM to Flash (0x53)
   ```

### Built-In Tuning Philosophies & Presets (14 Total)

> Target curves and IEM reference profiles are adapted from **[OpenPEQ](https://johnnyguerra.github.io/openpeq/)** ([`johnnyguerra/openpeq`](https://github.com/johnnyguerra/openpeq), MIT License). Instead of wiping `0x66` for negative preamp, each preset locks `0x66` by default, records a `recommended_preamp_db`, and stages a soft-knee **Limiter**.

- **Target Curves (`target`, 7)**: `Flat Bypass` (`0 dB Reset`) · `JM-1 Target` (`Modern Target`) · `IEF Neutral` (`Studio Flat`) · `Harman In-Ear` (`2019 v2`) · `B&K 5128 DF` (`DF -10dB Tilt`) · `Optimum HiFi` (`USound Target`) · `Late-Night ISO` (`Low-SPL Contour`)
- **IEM References (`iem`, 3)**: `BASN BmasterX 6` (`1DD+3BA+2PZT`) · `SIMGOT EW300 (Silver)` (`Steel Nozzle`) · `SIMGOT EW300 (Gold)` (`Copper Nozzle`)
- **Suite Utilities (`utility` / `adc`, 4)**: `Sensitive IEM Trim` (`0x3B -> -6.0 dB` + `-1 dB` soft limiter) · `Vocal De-Sibilance` · `FPS Footsteps` · `Voice Chat Mic + Gate` (ADC `90 Hz` HPF + `3 kHz` clarity + `NoiseGate`)

### Hardware, Allowlist & Protocol Summary

- **Packet Format**: 11-byte HID interrupt packet led by `Report ID 0x4B` (`'K'`).
  - `0x52` (`'R'`): Read 32-bit LE register (`0x00..0xFF`)
  - `0x57` (`'W'`): Write allowlisted 32-bit LE register (requires `ACK 0x03` + immediate `0x52` readback match)
  - `0x53` (`'S'`): Commit RAM to NVRAM (gated by `confirm=COMMIT` + `0xE1`, `0x66 byte1=0x02`, and `0x65 byte1=0x01` checks)
- **Strict Write Allowlist**:
  - **Writable**: `0x18` / `0x24` (bit0 only, preserving upper bits), `0x1A..0x23` (ADC EQ), `0x26..0x2F` (DAC EQ), `0x3A` (`A_ADC` `0..7`), `0x3B` (`A_DAC` `0..15`), `0x65` (RMW `byte1=0x01`), `0x66` (RMW `byte1=0x02`), `0x71..0x73` (NoiseGate), `0x78..0x79` (Limiter)
  - **Blocked Forever**: Report ID `0x54` (Bootloader), opcode `0x43` (Clear Flash), `0x00..0x17` (incl. `0x11`), `0x40..0x5B` (USB strings & VID:PID), and all undocumented registers (`0x36..0x37`, `0x61`, `0x64`, `0x67..0x69`, `0x7A`, etc.)
- **4 Web Console Tabs**: `Headphone DAC (EQ & Gain)` · `Microphone ADC (EQ & Gate)` · `Backups & Restore` · `Registers (Read-Only)`.
- **Other KT02H20 Firmware Revisions**: Always run `python ktctl.py status` / `dump` first to verify whether your firmware shares `0x66 byte1 = 0x02` and `0x65 byte1 = 0x01` before modifying gain registers.

### Repository Layout & Privacy Guarantee

```text
KT02H20_Safe_DSP_Console/
├── server.py            # Loopback-only 127.0.0.1 HTTP server, Host/Origin/CSP guards & REST API
├── kt_core.py           # Binary codec, SHA-256 backup/restore, dual-copy wizard & 14 presets
├── kt_safety.py         # Hard packet/register allowlist, bounds checks & 0x66/0x65 locks
├── kt_hid_win.py        # Pure-stdlib Win32 ctypes HID driver (overlapped I/O + re-enum wait)
├── ktctl.py             # CLI companion sharing kt_core
├── web/                 # Offline bilingual UI (index.html, styles.css, app.js) — zero CDNs
├── backups/             # Local-only user/factory snapshots (.gitkeep tracked; *.json ignored)
├── requirements.txt     # Documents zero third-party PyPI dependencies (Python >= 3.8 stdlib)
├── .gitignore           # Excludes backups/*.json, TEST/, *.zip, .env, *.key, __pycache__/
└── start_ui.bat         # Pure-ASCII CRLF portable launcher
```

> **Privacy Note**: `.gitignore` excludes `backups/*.json`, `TEST/`, `*.zip`, `.env`, and `__pycache__/`. Your local device backups, API keys, and personal paths are **never** committed or uploaded.

### Acknowledgments

- **[OpenPEQ — Hardware DSP Flasher & Web Equalizer Suite](https://johnnyguerra.github.io/openpeq/)** ([`johnnyguerra/openpeq`](https://github.com/johnnyguerra/openpeq), MIT License, Copyright (c) 2026 Johnny Guerra) — Tuning philosophies/target curves and documentation of KT02H20 `0x66`/`0x11` volume lockout behavior.
- **[`gxcreator/ktmicro-tools`](https://github.com/gxcreator/ktmicro-tools)** — KT02H20 `0x4B` USB HID protocol and register map reverse-engineering reference.
- **[`Ircama/ja11-config`](https://github.com/Ircama/ja11-config)** — KT02H20 / JA11 ecosystem and `0x54` bootloader protocol documentation (basis for permanently blocking `0x54` in this suite).

### Disclaimer

This tool modifies only allowlisted DSP registers and never flashes firmware or alters USB descriptors. Use at your own risk, verify your own device's register layout before editing, and always keep a verified factory backup.

<p align="right"><a href="#top">Back to Top</a></p>

---

## 简体中文

> **切换语言：** [English](#english) | **简体中文**

### 项目简介

**KT02H20 Safe DSP Console** 是专为 **昆腾微（KTMicro）KT02H20** USB-C 音频 DSP 小尾巴打造的轻量级、零依赖、安全优先控制工作台，重点适配无麦 **`0x0BDA:0x0023`** 与带麦 **`0x31B2:0x0111`** 双模切换的公版及套壳方案（例如部分标称 `CX31993+MAX97220 PRO` 的转接线）。

项目不依赖 WebHID，也不做高风险刷固件操作，完全通过纯 Python 标准库调用 Win32 用户态 HID 接口（`SetupAPI` + `hid.dll` + `FILE_FLAG_OVERLAPPED` 异步读写）通信。每一帧发往硬件的 11 字节 `Report ID 0x4B` 报文都必须经过底层硬白名单校验——**永久禁用 Bootloader (`0x54`) 与清 Flash (`0x43`)**，并锁死敏感高字节（`0x66 byte1 = 0x02`、`0x65 byte1 = 0x01`）防止音量失灵。

### 环境要求与前置条件

| 项目 | 版本 / 运行条件 | 说明 |
| :--- | :--- | :--- |
| **操作系统** | **Windows 10 / Windows 11**（`x64` / `x86`） | 依赖 Win32 原生动态库（`hid.dll`、`setupapi.dll`、`kernel32.dll`），不支持 Linux / macOS。 |
| **Python 版本** | **Python 3.8+**（已在 **Python 3.11** 实机验证） | **零第三方 `pip` 依赖**，仅使用 Python 标准库（详见 [`requirements.txt`](./requirements.txt)）。 |
| **环境变量** | `py` 启动器或 `python.exe` 加入 `PATH` | 双击 `start_ui.bat` 时自动探测并跳过微软商店空壳 `python.exe`。 |
| **浏览器** | **Firefox / Chrome / Edge** | 无需 WebHID；离线渲染本地 `http://127.0.0.1:8765/` 控制台，无任何外部 CDN 请求。 |
| **硬件设备** | **KTMicro KT02H20**（`0x31B2:0x0111` / `0x0BDA:0x0023`） | 已在魔数 `0xE1 = 0x12345678`、`FW v1.0.1`（`Apr 22 2024`、`0x66 byte1=0x02`、`0x65 byte1=0x01`）实机验证。 |
| **本地端口** | `127.0.0.1:8765`（占用时自动向后探测 20 个端口） | 仅绑定回环地址，内置 `Host`、跨站 `Origin`、路径遍历拦截与 `CSP` 防护。 |

### 安全性与功能对比

| 功能项 | 未针对 `0x0BDA:0x0023` 保护的通用 WebHID 工具 | KT02H20 Safe DSP Console |
| :--- | :--- | :--- |
| **浏览器兼容性** | 仅限 Chromium 系（依赖 WebHID） | **Firefox / Chrome / Edge 全兼容**（本地 `127.0.0.1` HTTP 桥接） |
| **寄存器 `0x66` 保护** | 对 `0x0BDA:0x0023` 直接写 `[gain, 0, 0, 0]` 会将 `byte1`（`0x02 → 0x00`）清零，引发音量失灵/最低音量依然巨响 | **默认锁定不写 `0x66`**；即使手动解锁，后端也强制读-改-写并锁死 **`byte1 = 0x02`**（`0x65` 锁死 **`0x01`**） |
| **刷机 / 清空指令** | 常暴露 `0x54` / `0x43` | 在 `kt_safety.py` **永久禁用**；`0x40..0x5B`、`0x11` 及未知寄存器全部只读锁死 |
| **调音写入流程** | 易误把未验证参数写死进 NVRAM | **先写 RAM 实时试听**（拔插即复原）+ 显式确认 **`0x53 COMMIT`**，固化前强制二次自检 `0x66`/`0x65` |
| **备份与回滚** | 需手动操作 | **新用户首次启动自动弹出备份向导**，一键将*自己设备*的全 256 寄存器保存为 1~2 份只读锁定 + SHA-256 校验快照 |
| **DAC + ADC 完整能力** | 多仅开放 DAC PEQ | **DAC 5 段 PEQ**、**ADC 5 段 PEQ**、模拟 **PGA (`0x3B` / `0x3A`)**、**Limiter 限幅器**与 **NoiseGate 噪声门** |
| **固化后重枚举处理** | 立即刷新易在重连窗口误报错 | 自动等待并轮询最长 `8s` 直至设备重新枚举上线并复核 `0xE1` 与 `0x66` |
| **多语言支持** | 单一语言 | 完整 **简体中文 / English** 实时一键切换（`localStorage` 记忆） |

### 快速开始

1. **依赖检查（可选）**：确认无需安装任何第三方包（无下载直接结束）：
   ```powershell
   pip install -r requirements.txt
   ```
2. **启动可视化控制台**（`start_ui.bat` 为纯 ASCII + CRLF，兼容任意 Windows 代码页）：
   - 双击 **`start_ui.bat`**，或在终端运行：
     ```powershell
     python server.py --open
     ```
   - **兼容任意现代浏览器**（Chrome / Edge / Firefox 等均可直接使用，无需 WebHID）。如果浏览器未自动弹出，将终端打印的 `http://127.0.0.1:8765/` 复制到你常用的浏览器打开即可。
3. **新用户首次出厂备份向导（强烈推荐）**：
   - 开源仓库**不包含**作者本机的固件/寄存器备份（`.gitignore` 已忽略 `backups/*.json`）。新用户首次打开界面时会自动弹出向导，点击 **「立即保存出厂备份」** 即可在本机生成 **2 份独立只读镜像副本**。
4. **命令行工具（`ktctl.py`）**：
   ```powershell
   python ktctl.py status                                          # 查看健康状态与 DSP 参数
   python ktctl.py dump                                            # 只读列出全部 256 寄存器
   python ktctl.py backups                                         # 查看本地备份库
   python ktctl.py backup --label "my_tuning"                      # 新建全 256 寄存器快照
   python ktctl.py restore factory_0BDA_0023_initial.json          # 还原到 RAM（实时生效）
   python ktctl.py restore factory_0BDA_0023_initial.json --commit # 还原并 0x53 固化到 Flash
   python ktctl.py pga-dac 9                                       # 模拟 PGA 0x3B 设为 -6.0 dB (RAM)
   python ktctl.py lim --en 1 --soft 1 --point -2                  # 开启软膝盖 -2 dB 限幅器 (RAM)
   python ktctl.py commit                                          # 显式 0x53 固化到 Flash
   ```

### 内置调音哲学与预设（共 14 套）

> 目标曲线与耳机参考曲线的频点设计参考自 **[OpenPEQ](https://johnnyguerra.github.io/openpeq/)**（源码：[`johnnyguerra/openpeq`](https://github.com/johnnyguerra/openpeq)，MIT License）。安全改造：默认锁定 `0x66`，附带 `recommended_preamp_db` 提示并自动挂载软膝盖 **`Limiter`** 防削波。

- **通用目标曲线（`target`，7 套）**：`Flat Bypass`（`0 dB Reset`）· `JM-1 Target`（`Modern Target`）· `IEF Neutral`（`Studio Flat`）· `Harman In-Ear`（`2019 v2`）· `B&K 5128 DF`（`DF -10dB Tilt`）· `Optimum HiFi`（`USound Target`）· `Late-Night ISO`（`Low-SPL Contour`）
- **耳机参考曲线（`iem`，3 套）**：`BASN BmasterX 6`（`1DD+3BA+2PZT`）· `SIMGOT EW300 (Silver)`（`Steel Nozzle`）· `SIMGOT EW300 (Gold)`（`Copper Nozzle`）
- **本套件实用预设（`utility` / `adc`，4 套）**：`高敏耳塞降底噪`（`0x3B -> -6.0 dB` + `-1 dB` 软限幅）· `人声清透去齿音` · `FPS 听声辨位` · `开黑麦克风清晰 + 噪声门`（ADC 端 `90 Hz` HPF + `3 kHz` 清晰度 + `NoiseGate`）

### 硬件、安全白名单与协议摘要

- **报文格式**：11 字节 HID 中断报表，首字节固定为 `Report ID 0x4B`（`'K'`）。
  - `0x52`（`'R'`）：读取 32 位小端寄存器（`0x00..0xFF`）
  - `0x57`（`'W'`）：写入白名单 32 位小端寄存器（强制校验 `ACK 0x03` 并立即 `0x52` 回读一致）
  - `0x53`（`'S'`）：将 RAM 固化至 NVRAM（须 `confirm=COMMIT` + 复核 `0xE1`、`0x66 byte1=0x02`、`0x65 byte1=0x01`）
- **严格写入白名单**：
  - **允许写入**：`0x18` / `0x24`（仅改 `bit0`，保留高位）、`0x1A..0x23`（ADC EQ）、`0x26..0x2F`（DAC EQ）、`0x3A`（`A_ADC` `0..7`）、`0x3B`（`A_DAC` `0..15`）、`0x65`（读-改-写 `byte1=0x01`）、`0x66`（读-改-写 `byte1=0x02`）、`0x71..0x73`（NoiseGate）、`0x78..0x79`（Limiter）
  - **永久拦截**：Report ID `0x54`（Bootloader）、命令 `0x43`（清 Flash）、`0x00..0x17`（含 `0x11`）、`0x40..0x5B`（USB 名称/序列号/VID:PID）及所有未公开寄存器（`0x36..0x37`、`0x61`、`0x64`、`0x67..0x69`、`0x7A` 等）
- **4 大控制台页签**：`耳机 DAC（EQ & 增益）` · `麦克风 ADC（EQ & 噪声门）` · `备份与还原（安全中心）` · `寄存器透视（只读）`。
- **跨固件提示**：其他批次 `KT02H20` 硬件操作前请先运行 `python ktctl.py status` / `dump` 核对 `0x66`/`0x65` 高字节是否同样为 `0x02` / `0x01`。

### 目录结构与隐私保障

```text
KT02H20_Safe_DSP_Console/
├── server.py            # 仅监听 127.0.0.1 的本地 HTTP 服务、Host/Origin/CSP 防护与 REST API
├── kt_core.py           # 编解码、SHA-256 备份/还原、双份首次备份向导与 14 套预设
├── kt_safety.py         # 硬安全白名单、包校验、参数边界与 0x66/0x65 保护锁
├── kt_hid_win.py        # 纯标准库 Win32 ctypes 原生 HID 驱动（异步 I/O + 重枚举等待）
├── ktctl.py             # 共用 kt_core 的命令行工具
├── web/                 # 离线双语前端（index.html、styles.css、app.js），零外部 CDN
├── backups/             # 仅本地保存用户自己的出厂备份（.gitkeep 入库，*.json 已忽略）
├── requirements.txt     # 声明零第三方 PyPI 依赖（仅 Python >= 3.8 标准库）
├── .gitignore           # 忽略 backups/*.json、TEST/、*.zip、.env、*.key、__pycache__/
└── start_ui.bat         # 纯 ASCII CRLF 便携启动脚本
```

> **隐私保障**：`.gitignore` 已默认屏蔽 `backups/*.json`、`TEST/`、`*.zip`、`.env` 与 `__pycache__/`，你的本地固件备份、API 密钥和本机绝对路径均**不会**被上传至 GitHub。

### 致谢（Acknowledgments）

特别感谢以下开源平台与项目提供的调音哲学、协议文档与避坑经验：

- **[OpenPEQ — Hardware DSP Flasher & Web Equalizer Suite](https://johnnyguerra.github.io/openpeq/)**（GitHub 源码：[`johnnyguerra/openpeq`](https://github.com/johnnyguerra/openpeq)，MIT License，Copyright (c) 2026 Johnny Guerra）—— 提供目标曲线/调音哲学预设参考，以及 `KT02H20` 寄存器 `0x66`/`0x11` 音量锁死问题的宝贵文档。
- **[`gxcreator/ktmicro-tools`](https://github.com/gxcreator/ktmicro-tools)** —— 提供 `KT02H20` `0x4B` USB HID 协议与寄存器映射逆向参考。
- **[`Ircama/ja11-config`](https://github.com/Ircama/ja11-config)** —— 提供 `KT02H20` / `FiiO JA11` 生态与 `0x54` Bootloader 协议资料（亦是本项目永久禁用 `0x54` 的依据）。

### 免责声明

本工具仅读写白名单内的 DSP 寄存器，默认不刷写固件及 USB 描述符。因硬件个体差异或自行修改源码导致的风险请自行评估；操作前务必确认已保存自己设备的有效出厂备份。

<p align="right"><a href="#top">返回顶部</a></p>
