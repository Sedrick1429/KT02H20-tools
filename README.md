# KT02H20 Safe DSP Console (Windows · Firefox 兼容 · 中/英双语)

一套面向 **昆腾微（KTMicro）KT02H20** USB 音频 DSP 小尾巴（常见于无麦 `0x0BDA:0x0023` / 带麦 `0x31B2:0x0111` 双模式公版及套壳方案，例如部分标称 `CX31993+MAX97220 PRO` 的转接线）的 **Windows 原生安全白名单调音与备份套件**。

> A safety-first, allowlisted Windows DSP console & backup manager for **KTMicro KT02H20** USB audio dongles (`0x0BDA:0x0023` / `0x31B2:0x0111`). Zero third-party Python dependencies, works natively in **Firefox / Chrome / Edge** without WebHID, with full **ZH / EN** UI switching and an automatic first-run factory backup wizard.

---

## 核心特性

- **完整中英文一键切换（ZH / EN）**：右上角 `EN / 中文` 按钮即时切换界面、预设名称/描述、表单、提示框、弹窗及只读寄存器表说明，偏好自动记忆在 `localStorage`。
- **Firefox / Chrome / Edge 全兼容**：纯 Python 标准库本地 HTTP 桥接（仅监听 `127.0.0.1`）+ 离线 HTML5/Canvas 前端，**无需 WebHID**，**无需 `pip install`**。
- **新用户首次启动自动备份弹窗**：开源仓库**不包含**作者本机的固件/寄存器备份；新用户双击 `start_ui.bat` 首次打开界面时，若本地 `backups/` 无出厂备份，会自动弹出**首次出厂备份向导**，一键读取并锁定保存当前设备的 **1 或 2 份**只读 SHA-256 校验快照（仅存本地，绝不上传）。
- **硬安全白名单保护**：所有 HID 包在底层统一校验，永久禁用 Bootloader (`0x54`) 与清 Flash (`0x43`)，锁死 USB 字符串/VID:PID (`0x40..0x5B`)、`0x11` 及未知寄存器。
- **根除 `0x66` 音量失灵 Bug**：`0x66`（`DIG_DAC`）默认锁定不写；即使手动解锁，后端也强制执行读-改-写并锁死 **`byte1 == 0x02`**（`0x65` 强制 **`byte1 == 0x01`**），防止把高字节清零导致音量失灵或最低音量依然巨响。
- **参考 [OpenPEQ](https://johnnyguerra.github.io/openpeq/) 的调音哲学（安全适配版）**：内置 **7 套通用目标曲线**、**3 套耳机参考曲线** 及 **4 套 KT02H20 实用预设**，默认先写入 **RAM 实时试听**，搭配**软膝盖 `Limiter`** 防破音，满意后再手动 **`0x53` 固化到 Flash**。
- **自动重枚举等待**：执行 `0x53 COMMIT` 后自动等待 Windows USB 重枚举完成并复核 `0xE1` 魔数与 `0x66`，避免误报离线。

---

## 环境要求（详见 [requirements.txt](./requirements.txt)）

- **操作系统**：Windows 10 / 11
- **Python**：Python 3.8+（**仅用标准库，无需安装任何第三方 pip 包**）
- **浏览器**：Firefox / Chrome / Edge 等任意现代浏览器

---

## 快速开始

### 1. 图形界面（推荐）
双击 **`start_ui.bat`**（纯 ASCII + CRLF，兼容任意 Windows 代码页），或在终端运行：

```powershell
python server.py --open
```

若默认浏览器不是 Firefox，将终端打印的 `http://127.0.0.1:8765/` 复制进 Firefox 打开即可。新用户打开后会自动提示保存自己设备的出厂备份。

### 2. 命令行工具（`ktctl.py`）

```powershell
python ktctl.py status                                          # 读取健康状态与 DSP 参数
python ktctl.py dump                                            # 只读列出全部响应寄存器
python ktctl.py backups                                         # 查看本地备份库
python ktctl.py backup --label "my_backup"                      # 新建全 256 寄存器快照
python ktctl.py restore factory_0BDA_0023_initial.json          # 还原到 RAM
python ktctl.py restore factory_0BDA_0023_initial.json --commit # 还原并固化到 Flash
python ktctl.py pga-dac 9                                       # 模拟 PGA 设为 -6.0 dB (RAM)
python ktctl.py lim --en 1 --soft 1 --point -2                  # 开启软限幅器 (RAM)
python ktctl.py commit                                          # 显式 0x53 固化到 Flash
```

---

## 内置调音哲学与预设

> 以下目标曲线与耳机参考曲线的频点设计参考自 **[OpenPEQ](https://johnnyguerra.github.io/openpeq/)**（源码仓库：[johnnyguerra/openpeq](https://github.com/johnnyguerra/openpeq)，MIT License），并针对 KT02H20 做了安全防破音改造（默认锁定 `0x66` + 自动挂载软限幅器）。

| 分类 | 预设 | 标签 | 调音哲学 | 建议 Preamp | 默认软限幅 |
| :--- | :--- | :--- | :--- | :---: | :---: |
| 目标曲线 | **Flat Bypass** | `0 dB Reset` | 硬件平直旁通复位 | `0.0 dB` | — |
| 目标曲线 | **JM-1 Target** | `Modern Target` | Jaytiss 现代人耳道阻抗目标：深沉低频 + 柔化 3 kHz | `-3.5 dB` | `SOFT -3 dB` |
| 目标曲线 | **IEF Neutral** | `Studio Flat` | Crinacle 监听参考曲线：低频平直、2.8 kHz 舒展 | `-1.5 dB` | `SOFT -2 dB` |
| 目标曲线 | **Harman In-Ear** | `2019 v2` | 哈曼 2019 v2：强力超低频 + 靠前人声耳廓增益 | `-3.5 dB` | `SOFT -4 dB` |
| 目标曲线 | **B&K 5128 DF** | `DF -10dB Tilt` | 扩散场 `-1 dB/oct` 倾斜：温润厚度 + 11 kHz 空气感 | `-2.2 dB` | `SOFT -2 dB` |
| 目标曲线 | **Optimum HiFi** | `USound Target` | Oratory1990 / USound：饱满中低频密度、顺滑人声 | `-3.2 dB` | `SOFT -3 dB` |
| 目标曲线 | **Late-Night ISO** | `Low-SPL Contour` | ISO 226 等响度夜间低音量补偿（`<65 dB`） | `-3.5 dB` | `SOFT -3 dB` |
| 耳机参考 | **BASN BmasterX 6** | `1DD+3BA+2PZT` | 收紧中低频、拉近人声、压制 9.8 kHz 尖峰 | `-2.5 dB` | `SOFT -2 dB` |
| 耳机参考 | **SIMGOT EW300 (Silver)** | `Steel Nozzle` | Simgot-Golden2023 目标，柔化中高频/PZT | `-2.8 dB` | `SOFT -3 dB` |
| 耳机参考 | **SIMGOT EW300 (Gold)** | `Copper Nozzle` | H-2019 目标，去中低频闷糊、提空气感 | `-2.2 dB` | `SOFT -2 dB` |
| 实用增强 | **高敏耳塞降底噪** | `Safety Trim` | `0x3B` 模拟 PGA 降至 `-6.0 dB` + 软限幅 `-1 dB` | `0.0 dB` | `SOFT -1 dB` |
| 实用增强 | **人声清透去齿音** | `Vocal Tuned` | 轻提 2.2 kHz 人声、柔化 6.5 kHz 齿音 | `-2.0 dB` | `SOFT -2 dB` |
| 实用增强 | **FPS 听声辨位** | `Gaming` | 80 Hz 高通去轰鸣、增强 2.5~6 kHz 脚步细节 | `-2.5 dB` | `SOFT -2 dB` |
| 麦克风 | **开黑麦克风清晰 + 噪声门** | `ADC Voice` | 90 Hz 高通 + 3 kHz 清晰度 + `NoiseGate` | — | — |

---

## 安全白名单边界

| 类别 | 寄存器 / 命令 | 权限 |
| :--- | :--- | :--- |
| Bootloader / 清 Flash | Report ID `0x54`、命令 `0x43` | **永久禁用** |
| USB 身份与 VID:PID | `0x40..0x5B` | **只读锁死** |
| 固件头与危险寄存器 | `0x00..0x17`（含 `0x11`） | **只读锁死** |
| 未知/未公开寄存器 | `0x36..0x37`、`0x61`、`0x64`、`0x67..0x69`、`0x7A` 等 | **只读锁死** |
| ADC / DAC EQ | `0x18`、`0x1A..0x23`、`0x24`、`0x26..0x2F` | **白名单可写**（开关位仅改 `bit0`） |
| 模拟 PGA | `0x3A` (`0..7`)、`0x3B` (`0..15`) | **白名单可写** |
| 数字增益 | `0x65`（锁 `byte1=0x01`）、`0x66`（锁 `byte1=0x02`） | **读-改-写受保护** |
| DRC | `0x71..0x73`（NoiseGate）、`0x78..0x79`（Limiter） | **白名单可写** |
| 固化提交 | `0x53 COMMIT` | 须确认令牌 + 固化前 `0x66`/`0x65` 自检 |

> **跨硬件提醒**：本套件在实测 `0x66 byte1=0x02`、`0x65 byte1=0x01`、`FW v1.0.1` 的设备上验证通过；其他 `KT02H20` 机型操作前请先用 `ktctl.py status` 核对高字节。同时**切勿**在 `0x0BDA:0x0023` 模式下使用未对 `0x0BDA:0x0023` 启用 `noPregain` 保护的第三方工具写入 `0x66`。

---

## 目录结构与 GitHub 上传隐私说明

```text
.
├── kt_safety.py        # 硬安全白名单、包校验、参数边界、0x66 保护锁
├── kt_hid_win.py       # 纯标准库 Win32 ctypes 原生 HID 驱动
├── kt_core.py          # 编解码、SHA-256 备份/还原、双语预设库、首次备份向导
├── server.py           # 127.0.0.1 本地 HTTP 桥接（Host/Origin/CSP 防护）
├── ktctl.py            # 命令行工具
├── start_ui.bat        # 纯 ASCII CRLF 双击启动脚本
├── requirements.txt    # 依赖说明（零第三方 PyPI 依赖）
├── .gitignore          # 已忽略 backups/*.json、TEST/、*.zip、.env、__pycache__/
├── web/                # 离线双语前端（index.html / styles.css / app.js）
└── backups/            # 仅本地保存用户自己的出厂备份（不上传 GitHub）
```

**上传 GitHub 时本地固件/备份会上传吗？**
- **不会。** `.gitignore` 已配置 `backups/*.json` 与 `!backups/.gitkeep`，所以你本机的 `factory_*.json` 与 `user_*.json` 都**不会被提交上传**；仓库只保留空目录 `backups/`，新用户首次运行 `start_ui.bat` 时会自动弹出向导，备份他自己设备的出厂配置。
- 本仓库也不包含任何 API Key、Token、账号密码、个人路径或个人邮箱。

---

## 致谢与开源协议（Acknowledgments）

特别感谢以下开源平台与项目为本项目提供的协议研究、调音理念与安全避坑参考：

- **[OpenPEQ — Hardware DSP Flasher & Web Equalizer Suite](https://johnnyguerra.github.io/openpeq/)**（GitHub 源码：[johnnyguerra/openpeq](https://github.com/johnnyguerra/openpeq)，MIT License，Copyright (c) 2026 Johnny Guerra）—— 提供目标曲线/调音哲学预设参考，以及关于 `KT02H20` 寄存器 `0x66` / `0x11` 音量锁死问题的宝贵文档。
- **[gxcreator/ktmicro-tools](https://github.com/gxcreator/ktmicro-tools)** —— 提供 `KT02H20` `0x4B` USB HID 协议与寄存器映射逆向资料。
- **[Ircama/ja11-config](https://github.com/Ircama/ja11-config)** —— 提供 `KT02H20` / `FiiO JA11` 生态与 `0x54` Bootloader 协议资料（说明本项目为何永久禁用 `0x54`）。

## 免责声明

本工具仅通过已验证的白名单寄存器进行音频 DSP 调整，默认不修改固件及 USB 描述符。因硬件个体差异或用户自行修改源码导致的任何风险请自行评估；操作前务必确认已保存自己设备的有效出厂备份。
