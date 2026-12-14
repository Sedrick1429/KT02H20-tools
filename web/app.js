"use strict";

// ── Complete ZH / EN i18n dictionary ─────────────────────────────────────────
const I18N = {
  zh: {
    pageTitle: "KT02H20 安全 DSP 控制台",
    appTitle: "KT02H20 安全 DSP 控制台",
    subLoading: "正在读取设备状态…（本地 HTTP 桥接 · 兼容 Firefox / Chrome / Edge）",
    btnRefresh: "刷新读取",
    btnQuickRestore: "一键还原出厂 (RAM)",
    btnCommit: "固化到 Flash (0x53)",
    btnSaveNow: "立即保存出厂备份",
    noFactoryBannerText: "检测到当前本地尚无出厂备份！强烈建议在调音前先保存当前设备的完整 256 寄存器出厂快照。",
    pillLock: "安全锁：禁用 0x54 / 0x43 / 0x40..0x5B / 0x11",
    tabDac: "耳机 DAC（EQ & 增益）",
    tabAdc: "麦克风 ADC（EQ & 噪声门）",
    tabBackups: "备份与还原（安全中心）",
    tabRegs: "寄存器透视（只读）",
    dacEqTitle: "耳机 5 段硬件 PEQ 频响曲线",
    dacEqHint: "实时计算 RBJ Biquad 合成曲线。点击“应用到 RAM”后即时试听，拔插可复原；确认满意后再点顶部“固化到 Flash”。",
    lblEnableDacEq: "启用 DAC EQ",
    lblComp2x: "2x 频点折半补偿 (v1.0.1)",
    comp2xTitle: "早版 KT02H20 固件 (v1.0.1) 在 48kHz 下可能存在 2 倍频点偏移，勾选后写入设备的频率值将自动折半",
    presetSectionTitle: "调音哲学与目标曲线（参考 OpenPEQ · 安全适配：默认不改 0x66，改用软限幅器防破音）",
    dacTableTitle: "DAC 5 段参数均衡器（0x26..0x2F）",
    btnApplyDacEq: "应用耳机 EQ 到 RAM",
    dacGainTitle: "音量与模拟增益（护耳关键）",
    btnApplyDacGain: "应用增益到 RAM",
    lblPgaDac: "耳机模拟 PGA 0x3B（当前出厂为 0.0 dB，比 JM12 高 6 dB）",
    chipM12: "-12.0 dB（高敏塞）",
    chipM6: "-6.0 dB（JM12 默认）",
    chip0: "0.0 dB（本机出厂）",
    lblDigDac: "耳机数字增益 0x66 byte0（Preamp）",
    lblLock66: "安全锁定（不写 0x66）",
    hint66: "已安全锁定：不改动 0x66。即使解锁，后端也会强制保留 byte1=0x02，避免触发音量失灵 Bug。",
    limTitle: "Limiter 限幅器（防削波爆音）",
    btnApplyLim: "应用限幅器到 RAM",
    lblLimEn: "启用限幅器",
    lblLimSoft: "软膝盖 (SOFT)",
    lblLimPoint: "限幅阈值 (-36 .. -1 dB)",
    adcMicNotice: "当前处于 0BDA:0023 无麦模式，麦克风硬件接口未枚举；仍可查看/预调 ADC 寄存器（插回带麦耳机后会切到 31B2:0111 启用麦克风）。",
    adcEqTitle: "麦克风 5 段硬件 PEQ 频响曲线（0x1A..0x23）",
    adcEqHint: "可做低切（HPF 80~100Hz）去喷麦与电流嗡声、轻提 3kHz 增强通话清晰度。",
    lblEnableAdcEq: "启用 ADC EQ",
    btnPresetMic: "载入开黑清晰预设",
    btnApplyAdcEq: "应用麦克风 EQ 到 RAM",
    adcGainTitle: "麦克风增益",
    btnApplyGeneric: "应用到 RAM",
    lblPgaAdc: "麦克风模拟 PGA 0x3A",
    lblDigAdc: "麦克风数字增益 0x65 byte0",
    lblLock65: "安全锁定（不写 0x65）",
    ngTitle: "NoiseGate 噪声门（0x71..0x73）",
    btnApplyNg: "应用噪声门到 RAM",
    lblNgEn: "启用噪声门",
    lblNgGv: "压低音量 GateVol (dB)",
    lblNgThH: "开门阈值 THhigh (dB)",
    lblNgThL: "关门阈值 THlow (dB)",
    lblNgNt: "保持 noiseT (ms)",
    bkCreateTitle: "创建当前完整快照备份（含全部 256 寄存器 + SHA-256）",
    bkCreateHint: "带 🔒 标记的出厂备份由后端锁定保护，禁止覆盖或删除；所有备份均只保存在本地 backups/ 目录，不会上传到 GitHub。",
    phBkLabel: "备份标签，例如：我的流行调音_v1",
    phBkNote: "备注（可选，例如搭配的耳机型号）",
    btnCreateBk: "立即备份",
    btnImportBk: "导入 JSON 备份",
    bkListTitle: "本地备份库（backups/）",
    btnReloadList: "刷新列表",
    regsTitle: "全部响应寄存器透视（只读）",
    regsHint: "绿色 = 白名单可写 DSP 寄存器；青色 = 后端硬锁死保护，任何 API 均拒绝写入。",
    optNonzero: "仅非零寄存器",
    optWritable: "仅白名单可写",
    optProtected: "仅只读保护区",
    optAll: "全部 256 个",
    btnReloadRegs: "重新读取",
    thAddr: "地址",
    thVal: "十六进制值",
    thPerm: "权限",
    thDesc: "说明",
    btnCancel: "取消",
    btnConfirm: "确认执行",
    onbTitle: "首次使用：先备份你自己的出厂配置！",
    onbDesc: "为了安全与隐私，开源仓库不包含他人的固件备份。建议现在一键读取并锁定保存你这根小尾巴的完整 256 寄存器出厂信息（仅存于本机 backups/ 目录，不会上传），日后随时可安全还原。",
    onbDual: "同时保存 2 份独立只读镜像副本（推荐，防误删）",
    onbSkip: "暂不备份（稍后再说）",
    onbSave: "立即保存出厂备份",
    // Dynamic strings
    langToggleLabel: "EN",
    modeMic: "带麦模式",
    modeNoMic: "无麦模式",
    subReady: (v, p, s) => `${v} · ${p} · 序列号 ${s}（本地安全代理 · 兼容 Firefox）`,
    subFail: (e) => `读取失败：${e}`,
    pillFw: (v, d, h) => `FW v${v} (${d} · ${h})`,
    pillMagic: (m, ok) => `魔数 ${m} ${ok ? "正常" : "异常"}`,
    pill66: (h, ok) => `0x66=${h} (${ok ? "byte1=0x02 安全" : "异常! 请还原出厂"})`,
    typeOpts: { P: "P 峰值", LS: "LS 低架", HS: "HS 高架", HPF: "HPF 高通", LPF: "LPF 低通" },
    eqTypeLbl: "类型",
    eqFreqLbl: "频率 (Hz)",
    eqGainLbl: "增益 (dB)",
    eqQLbl: "Q 值",
    eqWriteHz: (f) => `写入: ${f} Hz`,
    presetPre: (p) => `建议 Preamp ${p >= 0 ? "+" : ""}${p.toFixed(1)} dB`,
    presetLim: (pt) => ` · 软限幅 ${pt} dB`,
    presetHintLocked: (n) => `已载入「${n}」（0x66 已安全锁定，建议配合右侧软限幅器防破音）`,
    presetHintUnlocked: (n, p) => `已载入「${n}」（已填入安全 Preamp ${p} dB，写入时强制保留 byte1=0x02）`,
    toastPresetLoaded: (n) => `已载入「${n}」到界面（尚未写入硬件，请点“应用”按钮试听）`,
    toastReadFail: (m) => `读取设备失败：${m}`,
    toastDacEqOk: (n) => `耳机 EQ 已写入 RAM（${n} 个寄存器校验通过）`,
    toastDacGainOk: (n) => `耳机增益已写入 RAM（${n} 个寄存器校验通过，0x66 byte1=0x02 保持完好）`,
    toastLimOk: "Limiter 限幅器已写入 RAM",
    toastAdcEqOk: (n) => `麦克风 EQ 已写入 RAM（${n} 个寄存器校验通过）`,
    toastAdcGainOk: "麦克风增益已写入 RAM",
    toastNgOk: "NoiseGate 噪声门已写入 RAM",
    toastNoFactory: "未找到有效的已锁定出厂备份！",
    toastRestoreOk: (f, n) => `已从 ${f} 恢复 ${n} 个寄存器（RAM 生效）`,
    toastRestoreCommitOk: (n, ack) => `已还原 ${n} 个寄存器并固化到 Flash（ACK=${ack}）`,
    toastFactoryQuickOk: (n) => `已还原出厂设置（${n} 个寄存器 MATCH）`,
    toastCommitOk: (ack, r66) => `Flash 固化成功（ACK=${ack}, 0x66=${r66}）`,
    toastBkCreated: (f) => `已创建备份：${f}`,
    toastBkDeleted: (f) => `已删除 ${f}`,
    toastBkImported: (f) => `导入并通过 SHA-256 与 0x66 校验：${f}`,
    toastBkImportErr: (m) => `导入被拒绝：${m}`,
    toastBkListErr: (m) => `读取备份列表失败：${m}`,
    toastRegErr: (m) => `读取寄存器表失败：${m}`,
    toastOnbSaved: (n) => `已保存 ${n} 份锁定出厂备份（仅本地保存）`,
    bkEmpty: "暂无备份文件。",
    bkLocked: "🔒 出厂锁定",
    bkValid: "SHA-256 正常",
    bkInvalid: "校验失败",
    bkExport: "导出 JSON",
    bkRestoreRam: "还原到 RAM",
    bkRestoreCommit: "还原并固化 Flash",
    bkDelete: "删除",
    permWritable: "白名单可写",
    permLocked: "只读锁死",
    modalRestoreRamT: "还原到 RAM",
    modalRestoreRamM: (lbl, fn, r66) => `将从「${lbl}」(${fn}) 恢复白名单 DSP 寄存器到 RAM。\n0x66 = ${r66}，不会写 Flash。`,
    modalRestoreCommitT: "还原并固化到 Flash",
    modalRestoreCommitM: (lbl, r66) => `将从「${lbl}」恢复白名单 DSP 寄存器，并发送 0x53 永久写入 Flash！\n0x66 = ${r66}，拔插不丢。`,
    modalRestoreCommitOk: "确认还原并固化",
    modalDelT: "删除用户备份",
    modalDelM: (fn) => `确定删除「${fn}」吗？`,
    modalDelOk: "删除",
    modalQuickT: "一键还原出厂 (RAM)",
    modalQuickM: (fn) => `将使用锁定出厂备份「${fn}」恢复全部白名单 DSP 寄存器到 RAM。\n（不写 Flash，拔插仍以 Flash 为准）`,
    modalQuickOk: "立即还原",
    modalCommitT: "固化当前 RAM 设置到 Flash (0x53)",
    modalCommitM: "执行前后端已强制校验 0x66 byte1=0x02 与 0x65 byte1=0x01。\n确定将当前试听满意的 DSP 设置永久写入 Flash 吗？",
    modalCommitOk: "确认固化",
    onbInfoFmt: (d, i, h) => `设备 ID: ${d.vid_hex}:${d.pid_hex} (${d.has_mic ? "带麦" : "无麦"})\n固件版本: v${i.version} (${i.build_date})\n魔数 0xE1: ${i.magic} | 0x66: ${h.reg_0x66_hex}`,
  },
  en: {
    pageTitle: "KT02H20 Safe DSP Console",
    appTitle: "KT02H20 Safe DSP Console",
    subLoading: "Reading device status… (Local HTTP bridge · Firefox / Chrome / Edge)",
    btnRefresh: "Refresh",
    btnQuickRestore: "Restore Factory (RAM)",
    btnCommit: "Commit to Flash (0x53)",
    btnSaveNow: "Back Up Factory Now",
    noFactoryBannerText: "No locked factory backup found locally. Please save a full 256-register factory snapshot before tuning.",
    pillLock: "Safety Guard: Blocks 0x54 / 0x43 / 0x40..0x5B / 0x11",
    tabDac: "Headphone DAC (EQ & Gain)",
    tabAdc: "Microphone ADC (EQ & Gate)",
    tabBackups: "Backups & Restore",
    tabRegs: "Registers (Read-Only)",
    dacEqTitle: "Headphone 5-Band Hardware PEQ Curve",
    dacEqHint: "Live RBJ biquad composite preview. 'Apply to RAM' is instant and reversible on replug; click 'Commit to Flash' when satisfied.",
    lblEnableDacEq: "Enable DAC EQ",
    lblComp2x: "2x Freq Halving (v1.0.1)",
    comp2xTitle: "Early KT02H20 firmware (v1.0.1) may double center frequencies at 48 kHz; check this to halve written Hz",
    presetSectionTitle: "Tuning Philosophies & Targets (from OpenPEQ · Safety-adapted: 0x66 locked by default, soft Limiter enabled)",
    dacTableTitle: "DAC 5-Band Parametric EQ (0x26..0x2F)",
    btnApplyDacEq: "Apply Headphone EQ (RAM)",
    dacGainTitle: "Volume & Analog Gain (Ear Safety)",
    btnApplyDacGain: "Apply Gain (RAM)",
    lblPgaDac: "Headphone Analog PGA 0x3B (stock 0.0 dB, +6 dB louder than JM12)",
    chipM12: "-12.0 dB (Sensitive IEM)",
    chipM6: "-6.0 dB (JM12 Stock)",
    chip0: "0.0 dB (Unit Stock)",
    lblDigDac: "DAC Digital Gain 0x66 byte0 (Preamp)",
    lblLock66: "Safety Lock (skip 0x66)",
    hint66: "Locked: 0x66 is untouched. Even if unlocked, the backend enforces byte1=0x02 to prevent volume lockout.",
    limTitle: "Limiter (Anti-Clipping)",
    btnApplyLim: "Apply Limiter (RAM)",
    lblLimEn: "Enable Limiter",
    lblLimSoft: "Soft Knee (SOFT)",
    lblLimPoint: "Threshold (-36 .. -1 dB)",
    adcMicNotice: "Currently in 0BDA:0023 No-Mic mode; microphone endpoint is not enumerated. You can still inspect/stage ADC registers (plug a TRRS headset to switch to 31B2:0111).",
    adcEqTitle: "Microphone 5-Band Hardware PEQ (0x1A..0x23)",
    adcEqHint: "Use an 80-100 Hz HPF to reduce plosives/hum and a gentle 3 kHz boost for voice clarity.",
    lblEnableAdcEq: "Enable ADC EQ",
    btnPresetMic: "Load Voice Chat Preset",
    btnApplyAdcEq: "Apply Mic EQ (RAM)",
    adcGainTitle: "Microphone Gain",
    btnApplyGeneric: "Apply to RAM",
    lblPgaAdc: "Mic Analog PGA 0x3A",
    lblDigAdc: "Mic Digital Gain 0x65 byte0",
    lblLock65: "Safety Lock (skip 0x65)",
    ngTitle: "NoiseGate (0x71..0x73)",
    btnApplyNg: "Apply NoiseGate (RAM)",
    lblNgEn: "Enable NoiseGate",
    lblNgGv: "GateVol (dB)",
    lblNgThH: "Open THhigh (dB)",
    lblNgThL: "Close THlow (dB)",
    lblNgNt: "Hold noiseT (ms)",
    bkCreateTitle: "Create Full Snapshot Backup (all 256 regs + SHA-256)",
    bkCreateHint: "🔒 Factory-locked backups cannot be overwritten or deleted. All backups remain local in backups/ and are ignored by Git.",
    phBkLabel: "Backup label, e.g. my_pop_v1",
    phBkNote: "Note (optional, e.g. IEM model)",
    btnCreateBk: "Back Up Now",
    btnImportBk: "Import JSON Backup",
    bkListTitle: "Local Backup Vault (backups/)",
    btnReloadList: "Reload List",
    regsTitle: "Live Register Inspector (Read-Only)",
    regsHint: "Green = allowlisted writable DSP registers; teal = hard-locked read-only by backend.",
    optNonzero: "Non-zero only",
    optWritable: "Allowlist writable",
    optProtected: "Read-only protected",
    optAll: "All 256 registers",
    btnReloadRegs: "Reload",
    thAddr: "Addr",
    thVal: "Hex Value",
    thPerm: "Access",
    thDesc: "Description",
    btnCancel: "Cancel",
    btnConfirm: "Confirm",
    onbTitle: "First-Time Setup: Back Up Your Factory Config",
    onbDesc: "For safety and privacy, this repository does not bundle anyone else's firmware dump. Please save a locked, read-only 256-register snapshot of your own dongle locally (stored only in backups/, never uploaded).",
    onbDual: "Save 2 independent read-only mirror copies (recommended)",
    onbSkip: "Skip for Now",
    onbSave: "Save Factory Backup",
    // Dynamic strings
    langToggleLabel: "中文",
    modeMic: "Mic Mode",
    modeNoMic: "No-Mic Mode",
    subReady: (v, p, s) => `${v} · ${p} · Serial ${s} (Local safe proxy · Firefox ready)`,
    subFail: (e) => `Read failed: ${e}`,
    pillFw: (v, d, h) => `FW v${v} (${d} · ${h})`,
    pillMagic: (m, ok) => `Magic ${m} ${ok ? "OK" : "BAD"}`,
    pill66: (h, ok) => `0x66=${h} (${ok ? "byte1=0x02 Safe" : "BAD! Restore factory"})`,
    typeOpts: { P: "P Peak", LS: "LS Low-Shelf", HS: "HS High-Shelf", HPF: "HPF High-Pass", LPF: "LPF Low-Pass" },
    eqTypeLbl: "Type",
    eqFreqLbl: "Freq (Hz)",
    eqGainLbl: "Gain (dB)",
    eqQLbl: "Q",
    eqWriteHz: (f) => `Write: ${f} Hz`,
    presetPre: (p) => `Rec. Preamp ${p >= 0 ? "+" : ""}${p.toFixed(1)} dB`,
    presetLim: (pt) => ` · Soft Lim ${pt} dB`,
    presetHintLocked: (n) => `Loaded "${n}" (0x66 safety-locked; soft Limiter staged to avoid clipping)`,
    presetHintUnlocked: (n, p) => `Loaded "${n}" (Preamp ${p} dB staged; byte1=0x02 strictly preserved)`,
    toastPresetLoaded: (n) => `Loaded "${n}" into UI (not written yet — click Apply to audition)`,
    toastReadFail: (m) => `Failed to read device: ${m}`,
    toastDacEqOk: (n) => `Headphone EQ written to RAM (${n} regs verified)`,
    toastDacGainOk: (n) => `Headphone gain written to RAM (${n} regs verified; 0x66 byte1=0x02 intact)`,
    toastLimOk: "Limiter written to RAM",
    toastAdcEqOk: (n) => `Mic EQ written to RAM (${n} regs verified)`,
    toastAdcGainOk: "Mic gain written to RAM",
    toastNgOk: "NoiseGate written to RAM",
    toastNoFactory: "No valid locked factory backup found!",
    toastRestoreOk: (f, n) => `Restored ${n} registers from ${f} (RAM only)`,
    toastRestoreCommitOk: (n, ack) => `Restored ${n} registers & committed to Flash (ACK=${ack})`,
    toastFactoryQuickOk: (n) => `Factory defaults restored (${n} regs MATCH)`,
    toastCommitOk: (ack, r66) => `Committed to Flash (ACK=${ack}, 0x66=${r66})`,
    toastBkCreated: (f) => `Backup saved: ${f}`,
    toastBkDeleted: (f) => `Deleted ${f}`,
    toastBkImported: (f) => `Imported & verified (SHA-256 + 0x66): ${f}`,
    toastBkImportErr: (m) => `Import rejected: ${m}`,
    toastBkListErr: (m) => `Failed to list backups: ${m}`,
    toastRegErr: (m) => `Failed to read registers: ${m}`,
    toastOnbSaved: (n) => `Saved ${n} locked factory backup copy(ies) locally`,
    bkEmpty: "No backups yet.",
    bkLocked: "🔒 Factory Locked",
    bkValid: "SHA-256 OK",
    bkInvalid: "Invalid",
    bkExport: "Export JSON",
    bkRestoreRam: "Restore (RAM)",
    bkRestoreCommit: "Restore & Commit Flash",
    bkDelete: "Delete",
    permWritable: "Allowlist RW",
    permLocked: "Read-Only",
    modalRestoreRamT: "Restore to RAM",
    modalRestoreRamM: (lbl, fn, r66) => `Restore allowlisted DSP registers from "${lbl}" (${fn}) to RAM.\n0x66 = ${r66}. Flash will NOT be written.`,
    modalRestoreCommitT: "Restore & Commit to Flash",
    modalRestoreCommitM: (lbl, r66) => `Restore allowlisted DSP registers from "${lbl}" and send 0x53 to persist to Flash!\n0x66 = ${r66}.`,
    modalRestoreCommitOk: "Restore & Commit",
    modalDelT: "Delete User Backup",
    modalDelM: (fn) => `Delete "${fn}"?`,
    modalDelOk: "Delete",
    modalQuickT: "Restore Factory (RAM)",
    modalQuickM: (fn) => `Restore all allowlisted DSP registers from locked factory backup "${fn}" to RAM.\n(Does not write Flash.)`,
    modalQuickOk: "Restore Now",
    modalCommitT: "Commit RAM Settings to Flash (0x53)",
    modalCommitM: "Backend strictly verifies 0x66 byte1=0x02 and 0x65 byte1=0x01 before committing.\nPersist current DSP settings to Flash?",
    modalCommitOk: "Commit to Flash",
    onbInfoFmt: (d, i, h) => `Device ID: ${d.vid_hex}:${d.pid_hex} (${d.has_mic ? "Mic" : "No-Mic"})\nFirmware: v${i.version} (${i.build_date})\nMagic 0xE1: ${i.magic} | 0x66: ${h.reg_0x66_hex}`,
  },
};

let lang = (localStorage.getItem("kt_lang") === "en") ? "en" : "zh";
const t = (k) => I18N[lang][k];

const PGA_ADC_GAINS = ["0 dB", "-6 dB", "8 dB", "14 dB", "20 dB", "26 dB", "32 dB", "44 dB"];
const PGA_DAC_GAINS = ["mute"];
for (let i = 1; i <= 15; i++) {
  const g = 1.5 * (i - 1) - 18;
  PGA_DAC_GAINS.push((g >= 0 ? "+" : "") + g.toFixed(1) + " dB");
}

let appState = null;
let rawRegsCache = null;
let dacBands = [];
let adcBands = [];
let activePresetId = null;
let modalResolver = null;
let onboardDismissed = false;

// ── DOM helpers (no raw HTML injection) ──────────────────────────────────────
function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  if (attrs) {
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") node.className = v;
      else if (k === "style") node.setAttribute("style", v);
      else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2), v);
      else if (v !== undefined && v !== null) node.setAttribute(k, String(v));
    }
  }
  for (const ch of children) {
    if (ch === null || ch === undefined) continue;
    node.appendChild(typeof ch === "string" ? document.createTextNode(ch) : ch);
  }
  return node;
}

function toast(msg, kind = "ok") {
  const host = document.getElementById("toastHost");
  const node = el("div", { class: `toast ${kind}` }, msg);
  host.appendChild(node);
  setTimeout(() => node.remove(), kind === "err" ? 5500 : 3200);
}

function askConfirm(title, msg, okLabel) {
  return new Promise((resolve) => {
    modalResolver = resolve;
    document.getElementById("modalTitle").textContent = title;
    document.getElementById("modalMsg").textContent = msg;
    document.getElementById("modalOk").textContent = okLabel || t("btnConfirm");
    document.getElementById("modalBackdrop").hidden = false;
  });
}

function initModal() {
  const close = (ans) => {
    document.getElementById("modalBackdrop").hidden = true;
    if (modalResolver) {
      const r = modalResolver;
      modalResolver = null;
      r(ans);
    }
  };
  document.getElementById("modalCancel").addEventListener("click", () => close(false));
  document.getElementById("modalOk").addEventListener("click", () => close(true));
}

function applyStaticI18n() {
  document.documentElement.lang = lang === "en" ? "en" : "zh-CN";
  document.title = t("pageTitle");
  document.getElementById("btnLang").textContent = t("langToggleLabel");
  document.getElementById("lblComp2xWrap").title = t("comp2xTitle");
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    const key = node.dataset.i18n;
    if (typeof I18N[lang][key] === "string") node.textContent = I18N[lang][key];
  });
  document.querySelectorAll("[data-i18n-ph]").forEach((node) => {
    const key = node.dataset.i18nPh;
    if (typeof I18N[lang][key] === "string") node.placeholder = I18N[lang][key];
  });
}

async function toggleLanguage() {
  lang = lang === "zh" ? "en" : "zh";
  localStorage.setItem("kt_lang", lang);
  applyStaticI18n();
  if (appState) hydrateState(appState, /*keepEdits*/ true);
  await refreshBackups();
  if (document.getElementById("tab-regs").classList.contains("active")) {
    await refreshRegs();
  }
}

async function apiGet(url) {
  const res = await fetch(url, { cache: "no-store" });
  const j = await res.json();
  if (!res.ok || !j.ok) throw new Error(j.error || `HTTP ${res.status}`);
  return j.data;
}

async function apiPost(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  });
  const j = await res.json();
  if (!res.ok || !j.ok) throw new Error(j.error || `HTTP ${res.status}`);
  return j.data;
}

// ── RBJ Audio EQ Cookbook frequency response ─────────────────────────────────
function biquadCoeffs(type, freq, gainDb, q, fs = 48000) {
  const f = Math.max(10, Math.min(fs * 0.48, Number(freq) || 1000));
  const qq = Math.max(0.1, Number(q) || 0.707);
  const g = Number(gainDb) || 0;
  const w0 = (2 * Math.PI * f) / fs;
  const cosw = Math.cos(w0);
  const sinw = Math.sin(w0);
  const A = Math.pow(10, g / 40);
  const alpha = sinw / (2 * qq);
  let b0 = 1, b1 = 0, b2 = 0, a0 = 1, a1 = 0, a2 = 0;

  if (type === "P") {
    b0 = 1 + alpha * A; b1 = -2 * cosw; b2 = 1 - alpha * A;
    a0 = 1 + alpha / A; a1 = -2 * cosw; a2 = 1 - alpha / A;
  } else if (type === "LPF") {
    b0 = (1 - cosw) / 2; b1 = 1 - cosw; b2 = (1 - cosw) / 2;
    a0 = 1 + alpha; a1 = -2 * cosw; a2 = 1 - alpha;
  } else if (type === "HPF") {
    b0 = (1 + cosw) / 2; b1 = -(1 + cosw); b2 = (1 + cosw) / 2;
    a0 = 1 + alpha; a1 = -2 * cosw; a2 = 1 - alpha;
  } else if (type === "LS") {
    const sqA = Math.sqrt(A);
    b0 = A * ((A + 1) - (A - 1) * cosw + 2 * sqA * alpha);
    b1 = 2 * A * ((A - 1) - (A + 1) * cosw);
    b2 = A * ((A + 1) - (A - 1) * cosw - 2 * sqA * alpha);
    a0 = (A + 1) + (A - 1) * cosw + 2 * sqA * alpha;
    a1 = -2 * ((A - 1) + (A + 1) * cosw);
    a2 = (A + 1) + (A - 1) * cosw - 2 * sqA * alpha;
  } else if (type === "HS") {
    const sqA = Math.sqrt(A);
    b0 = A * ((A + 1) + (A - 1) * cosw + 2 * sqA * alpha);
    b1 = -2 * A * ((A - 1) + (A + 1) * cosw);
    b2 = A * ((A + 1) + (A - 1) * cosw - 2 * sqA * alpha);
    a0 = (A + 1) - (A - 1) * cosw + 2 * sqA * alpha;
    a1 = 2 * ((A - 1) - (A + 1) * cosw);
    a2 = (A + 1) - (A - 1) * cosw - 2 * sqA * alpha;
  }
  return [b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0];
}

function evalBiquadDb(c, freq, fs = 48000) {
  const [b0, b1, b2, a1, a2] = c;
  const w = (2 * Math.PI * freq) / fs;
  const cos1 = Math.cos(w), sin1 = Math.sin(w);
  const cos2 = Math.cos(2 * w), sin2 = Math.sin(2 * w);
  const numR = b0 + b1 * cos1 + b2 * cos2;
  const numI = -(b1 * sin1 + b2 * sin2);
  const denR = 1 + a1 * cos1 + a2 * cos2;
  const denI = -(a1 * sin1 + a2 * sin2);
  const mag2 = (numR * numR + numI * numI) / Math.max(1e-18, denR * denR + denI * denI);
  return 10 * Math.log10(Math.max(1e-18, mag2));
}

function drawEqCanvas(canvasId, bands, enabled, preampDb = 0) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  const padL = 44, padR = 18, padT = 16, padB = 26;
  const pw = W - padL - padR, ph = H - padT - padB;
  const fMin = 20, fMax = 20000;
  const dbMin = -18, dbMax = 15;

  const fx = (f) => padL + (Math.log10(f / fMin) / Math.log10(fMax / fMin)) * pw;
  const dy = (d) => padT + ((dbMax - Math.max(dbMin, Math.min(dbMax, d))) / (dbMax - dbMin)) * ph;

  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = "#0b0f14";
  ctx.fillRect(0, 0, W, H);

  ctx.lineWidth = 1;
  ctx.font = "11px ui-monospace, Consolas, monospace";
  const gridFreqs = [20, 30, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
  for (const f of gridFreqs) {
    const x = Math.round(fx(f)) + 0.5;
    ctx.strokeStyle = [100, 1000, 10000].includes(f) ? "#273244" : "#18202c";
    ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, H - padB); ctx.stroke();
    ctx.fillStyle = "#7f90a6";
    ctx.textAlign = "center";
    ctx.fillText(f >= 1000 ? `${f / 1000}k` : String(f), x, H - 8);
  }
  for (let d = -15; d <= 15; d += 5) {
    const y = Math.round(dy(d)) + 0.5;
    ctx.strokeStyle = d === 0 ? "#3c4c63" : "#18202c";
    ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
    ctx.fillStyle = d === 0 ? "#a9b8cb" : "#7f90a6";
    ctx.textAlign = "right";
    ctx.fillText((d > 0 ? "+" : "") + d, padL - 6, y + 4);
  }

  const coeffs = bands.map((b) => biquadCoeffs(b.type, b.freq, b.gain, b.q, 48000));
  const steps = 280;
  const xs = [], ys = [];
  const colors = ["#4f9cf9", "#a78bfa", "#f5b041", "#f472b6", "#38bdf8"];

  if (enabled) {
    for (let bi = 0; bi < bands.length; bi++) {
      ctx.strokeStyle = colors[bi % colors.length] + "55";
      ctx.lineWidth = 1.25;
      ctx.beginPath();
      for (let i = 0; i <= steps; i++) {
        const f = fMin * Math.pow(fMax / fMin, i / steps);
        const d = evalBiquadDb(coeffs[bi], f, 48000);
        const x = fx(f), y = dy(d);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
  }

  for (let i = 0; i <= steps; i++) {
    const f = fMin * Math.pow(fMax / fMin, i / steps);
    let total = preampDb;
    if (enabled) {
      for (const c of coeffs) total += evalBiquadDb(c, f, 48000);
    }
    xs.push(fx(f));
    ys.push(dy(total));
  }

  ctx.beginPath();
  ctx.moveTo(xs[0], dy(0));
  for (let i = 0; i < xs.length; i++) ctx.lineTo(xs[i], ys[i]);
  ctx.lineTo(xs[xs.length - 1], dy(0));
  ctx.closePath();
  ctx.fillStyle = enabled ? "rgba(34, 197, 166, 0.16)" : "rgba(139, 153, 171, 0.10)";
  ctx.fill();

  ctx.beginPath();
  for (let i = 0; i < xs.length; i++) {
    if (i === 0) ctx.moveTo(xs[i], ys[i]); else ctx.lineTo(xs[i], ys[i]);
  }
  ctx.strokeStyle = enabled ? "#22c5a6" : "#6c7b8f";
  ctx.lineWidth = 2.4;
  ctx.stroke();
}

// ── EQ Table Builder ─────────────────────────────────────────────────────────
function renderEqTable(containerId, bands, isDac) {
  const host = document.getElementById(containerId);
  host.replaceChildren();
  const comp2x = isDac && document.getElementById("chkComp2x").checked;
  const typeMap = t("typeOpts");

  bands.forEach((b, idx) => {
    const meta = el("div", { class: "eq-meta" }, t("eqWriteHz")(isDac && comp2x ? Math.round(b.freq / 2) : Math.round(b.freq)));
    const sel = el("select", {
      onchange: (e) => { b.type = e.target.value; redrawCurves(); },
    });
    for (const val of ["P", "LS", "HS", "HPF", "LPF"]) {
      const opt = el("option", { value: val }, typeMap[val]);
      if (val === b.type) opt.selected = true;
      sel.appendChild(opt);
    }

    const freqRng = el("input", { type: "range", min: 20, max: 20000, step: 1, value: b.freq });
    const freqNum = el("input", { type: "number", min: 20, max: 20000, step: 1, value: b.freq });
    const syncFreq = (val) => {
      const v = Math.max(20, Math.min(20000, Math.round(Number(val) || 1000)));
      b.freq = v; freqRng.value = v; freqNum.value = v;
      meta.textContent = t("eqWriteHz")(isDac && document.getElementById("chkComp2x").checked ? Math.round(v / 2) : v);
      redrawCurves();
    };
    freqRng.addEventListener("input", () => syncFreq(freqRng.value));
    freqNum.addEventListener("change", () => syncFreq(freqNum.value));

    const gainRng = el("input", { type: "range", min: -15, max: 12, step: 0.1, value: b.gain });
    const gainNum = el("input", { type: "number", min: -15, max: 12, step: 0.1, value: b.gain });
    const syncGain = (val) => {
      const v = Math.max(-15, Math.min(12, Math.round((Number(val) || 0) * 10) / 10));
      b.gain = v; gainRng.value = v; gainNum.value = v;
      redrawCurves();
    };
    gainRng.addEventListener("input", () => syncGain(gainRng.value));
    gainNum.addEventListener("change", () => syncGain(gainNum.value));

    const qRng = el("input", { type: "range", min: 0.2, max: 16, step: 0.05, value: b.q });
    const qNum = el("input", { type: "number", min: 0.2, max: 16, step: 0.01, value: b.q });
    const syncQ = (val) => {
      const v = Math.max(0.2, Math.min(16, Math.round((Number(val) || 0.707) * 1000) / 1000));
      b.q = v; qRng.value = v; qNum.value = v;
      redrawCurves();
    };
    qRng.addEventListener("input", () => syncQ(qRng.value));
    qNum.addEventListener("change", () => syncQ(qNum.value));

    host.appendChild(el("div", { class: "eq-row" },
      el("div", { class: "eq-band-tag" }, `Band ${idx + 1}`),
      el("div", { class: "eq-cell" }, el("label", null, t("eqTypeLbl")), sel),
      el("div", { class: "eq-cell" }, el("label", null, t("eqFreqLbl")), el("div", { class: "eq-cell-inline" }, freqRng, freqNum)),
      el("div", { class: "eq-cell" }, el("label", null, t("eqGainLbl")), el("div", { class: "eq-cell-inline" }, gainRng, gainNum)),
      el("div", { class: "eq-cell" }, el("label", null, t("eqQLbl")), el("div", { class: "eq-cell-inline" }, qRng, qNum)),
      meta,
    ));
  });
}

function redrawCurves() {
  const dacPre = document.getElementById("chkLock66").checked ? 0 : Number(document.getElementById("inpDigDac").value || 0);
  drawEqCanvas("dacCanvas", dacBands, document.getElementById("dacEqEn").checked, dacPre);
  drawEqCanvas("adcCanvas", adcBands, document.getElementById("adcEqEn").checked, 0);
}

// ── State Hydration ──────────────────────────────────────────────────────────
function populateSelects() {
  const sd = document.getElementById("selPgaDac");
  sd.replaceChildren();
  PGA_DAC_GAINS.forEach((lbl, i) => sd.appendChild(el("option", { value: i }, `[${i}] ${lbl}`)));
  const sa = document.getElementById("selPgaAdc");
  sa.replaceChildren();
  PGA_ADC_GAINS.forEach((lbl, i) => sa.appendChild(el("option", { value: i }, `[${i}] ${lbl}`)));
}

function presetName(p) {
  return lang === "en" ? (p.name_en || p.name) : p.name;
}
function presetDesc(p) {
  return lang === "en" ? (p.desc_en || p.desc) : p.desc;
}

function renderPresetGrid(presets) {
  const pg = document.getElementById("dacPresetGrid");
  pg.replaceChildren();
  const groupOrder = { target: 0, iem: 1, utility: 2 };
  const dacPresets = presets
    .filter((x) => x.target === "dac")
    .sort((a, b) => (groupOrder[a.group] ?? 9) - (groupOrder[b.group] ?? 9));
  for (const p of dacPresets) {
    const preTxt = p.recommended_preamp_db !== undefined ? t("presetPre")(p.recommended_preamp_db) : "";
    const limTxt = p.lim && p.lim.en ? t("presetLim")(p.lim.point) : "";
    const badgeCls = p.group === "target" ? "preset-card-badge target" : p.group === "utility" ? "preset-card-badge utility" : "preset-card-badge";
    pg.appendChild(el("button", {
      class: "preset-card" + (p.id === activePresetId ? " active" : ""),
      type: "button",
      "data-preset-id": p.id,
      onclick: () => applyPresetToForm(p),
    },
      el("div", { class: "preset-card-top" },
        el("span", { class: "preset-card-title" }, presetName(p)),
        el("span", { class: badgeCls }, p.badge || p.group || "EQ"),
      ),
      el("div", { class: "preset-card-desc" }, presetDesc(p)),
      (preTxt || limTxt) ? el("div", { class: "preset-card-meta" }, preTxt + limTxt) : null,
    ));
  }
}

function hydrateState(s, keepEdits = false) {
  appState = s;
  const d = s.device, info = s.info, h = s.health, v = s.volume;

  const dot = document.getElementById("connDot");
  dot.className = "brand-dot " + (h.magic_ok && h.reg_0x66_ok ? "ok" : "err");
  document.getElementById("subInfo").textContent = t("subReady")(info.vendor, info.product, info.serial);

  const pMode = document.getElementById("pillMode");
  pMode.textContent = `${d.vid_hex}:${d.pid_hex} ${d.has_mic ? t("modeMic") : t("modeNoMic")}`;
  pMode.className = "pill " + (d.has_mic ? "ok" : "warn");

  document.getElementById("pillFw").textContent = t("pillFw")(info.version, info.build_date, info.build_hash);

  const pMagic = document.getElementById("pillMagic");
  pMagic.textContent = t("pillMagic")(info.magic, h.magic_ok);
  pMagic.className = "pill " + (h.magic_ok ? "ok" : "bad");

  const p66 = document.getElementById("pill66");
  p66.textContent = t("pill66")(h.reg_0x66_hex, h.reg_0x66_ok);
  p66.className = "pill " + (h.reg_0x66_ok ? "ok" : "bad");
  document.getElementById("btnCommit").disabled = !h.reg_0x66_ok;

  document.getElementById("adcMicNotice").style.display = d.has_mic ? "none" : "block";
  document.getElementById("noFactoryBanner").style.display = s.has_factory_backup ? "none" : "flex";

  if (!keepEdits) {
    document.getElementById("selPgaDac").value = String(v.pga_dac_idx);
    document.getElementById("rngDigDac").value = String(v.dig_dac_db);
    document.getElementById("inpDigDac").value = String(v.dig_dac_db);
    document.getElementById("dacEqEn").checked = s.eq_dac.en;
    dacBands = s.eq_dac.bands.map((b) => ({ type: b.type, freq: b.freq, gain: b.gain, q: b.q }));

    document.getElementById("selPgaAdc").value = String(v.pga_adc_idx);
    document.getElementById("rngDigAdc").value = String(v.dig_adc_db);
    document.getElementById("inpDigAdc").value = String(v.dig_adc_db);
    document.getElementById("adcEqEn").checked = s.eq_adc.en;
    adcBands = s.eq_adc.bands.map((b) => ({ type: b.type, freq: b.freq, gain: b.gain, q: b.q }));

    document.getElementById("limEn").checked = s.lim.en;
    document.getElementById("limSoft").checked = s.lim.soft;
    document.getElementById("rngLimPoint").value = String(s.lim.point);
    document.getElementById("inpLimPoint").value = String(s.lim.point);
    document.getElementById("inpLimAt").value = String(s.lim.at);
    document.getElementById("inpLimRt").value = String(s.lim.rt);

    document.getElementById("ngEn").checked = s.ng.en;
    document.getElementById("inpNgGv").value = String(s.ng.gatevol);
    document.getElementById("inpNgThH").value = String(s.ng.thhigh);
    document.getElementById("inpNgThL").value = String(s.ng.thlow);
    document.getElementById("inpNgAt").value = String(s.ng.at);
    document.getElementById("inpNgRt").value = String(s.ng.rt);
    document.getElementById("inpNgNt").value = String(s.ng.noiset);
  }

  renderEqTable("dacEqTable", dacBands, true);
  renderEqTable("adcEqTable", adcBands, false);
  renderPresetGrid(s.presets);
  if (activePresetId) {
    const curP = s.presets.find((x) => x.id === activePresetId);
    if (curP) {
      document.getElementById("presetActiveHint").textContent =
        document.getElementById("chkLock66").checked
          ? t("presetHintLocked")(presetName(curP))
          : t("presetHintUnlocked")(presetName(curP), curP.recommended_preamp_db ?? 0);
    }
  }
  redrawCurves();

  // First-run onboarding backup wizard for new users
  document.getElementById("onbInfo").textContent = t("onbInfoFmt")(d, info, h);
  if (!s.has_factory_backup && h.magic_ok && h.reg_0x66_ok && !onboardDismissed) {
    document.getElementById("onboardBackdrop").hidden = false;
  }
}

function applyPresetToForm(p) {
  const name = presetName(p);
  if (p.target === "dac") {
    activePresetId = p.id;
    document.querySelectorAll(".preset-card").forEach((c) => {
      c.classList.toggle("active", c.dataset.presetId === p.id);
    });
    if (p.bands) {
      dacBands = p.bands.map((b) => ({ ...b }));
      document.getElementById("dacEqEn").checked = Boolean(p.eq_en);
      renderEqTable("dacEqTable", dacBands, true);
    }
    if (p.pga_dac_idx !== undefined) {
      document.getElementById("selPgaDac").value = String(p.pga_dac_idx);
    }
    if (p.recommended_preamp_db !== undefined) {
      if (!document.getElementById("chkLock66").checked) {
        document.getElementById("rngDigDac").value = String(p.recommended_preamp_db);
        document.getElementById("inpDigDac").value = String(p.recommended_preamp_db);
      }
      document.getElementById("presetActiveHint").textContent =
        document.getElementById("chkLock66").checked
          ? t("presetHintLocked")(name)
          : t("presetHintUnlocked")(name, p.recommended_preamp_db);
    }
    if (p.lim) {
      document.getElementById("limEn").checked = p.lim.en;
      document.getElementById("limSoft").checked = p.lim.soft;
      document.getElementById("rngLimPoint").value = String(p.lim.point);
      document.getElementById("inpLimPoint").value = String(p.lim.point);
      document.getElementById("inpLimAt").value = String(p.lim.at);
      document.getElementById("inpLimRt").value = String(p.lim.rt);
    }
    redrawCurves();
    toast(t("toastPresetLoaded")(name));
  } else if (p.target === "adc") {
    if (p.bands) {
      adcBands = p.bands.map((b) => ({ ...b }));
      document.getElementById("adcEqEn").checked = Boolean(p.eq_en);
      renderEqTable("adcEqTable", adcBands, false);
    }
    if (p.ng) {
      document.getElementById("ngEn").checked = p.ng.en;
      document.getElementById("inpNgGv").value = String(p.ng.gatevol);
      document.getElementById("inpNgThH").value = String(p.ng.thhigh);
      document.getElementById("inpNgThL").value = String(p.ng.thlow);
      document.getElementById("inpNgAt").value = String(p.ng.at);
      document.getElementById("inpNgRt").value = String(p.ng.rt);
      document.getElementById("inpNgNt").value = String(p.ng.noiset);
    }
    redrawCurves();
    toast(t("toastPresetLoaded")(name));
  }
}

async function refreshStatus() {
  try {
    const s = await apiGet("/api/status");
    hydrateState(s);
  } catch (err) {
    document.getElementById("connDot").className = "brand-dot err";
    document.getElementById("subInfo").textContent = t("subFail")(err.message);
    toast(t("toastReadFail")(err.message), "err");
  }
}

// ── Backups UI ───────────────────────────────────────────────────────────────
async function refreshBackups() {
  try {
    const items = await apiGet("/api/backups");
    const host = document.getElementById("backupList");
    host.replaceChildren();
    if (!items.length) {
      host.appendChild(el("div", { class: "hint" }, t("bkEmpty")));
      return;
    }
    for (const it of items) {
      const badges = el("span", null,
        it.locked ? el("span", { class: "badge lock" }, t("bkLocked")) : null,
        " ",
        it.valid ? el("span", { class: "badge ok" }, t("bkValid")) : el("span", { class: "badge bad" }, t("bkInvalid")),
      );
      const actions = el("div", { class: "bk-actions" },
        el("a", { class: "btn ghost", href: `/api/backups/download?file=${encodeURIComponent(it.filename)}` }, t("bkExport")),
        el("button", {
          class: "btn warn", type: "button", disabled: !it.valid ? "disabled" : null,
          onclick: async () => {
            const ok = await askConfirm(t("modalRestoreRamT"), t("modalRestoreRamM")(it.label, it.filename, it.reg_0x66), t("bkRestoreRam"));
            if (!ok) return;
            try {
              const r = await apiPost("/api/restore", { filename: it.filename, commit: false });
              toast(t("toastRestoreOk")(it.filename, r.count));
              await refreshStatus();
            } catch (e) { toast(e.message, "err"); }
          },
        }, t("bkRestoreRam")),
        el("button", {
          class: "btn danger", type: "button", disabled: !it.valid ? "disabled" : null,
          onclick: async () => {
            const ok = await askConfirm(t("modalRestoreCommitT"), t("modalRestoreCommitM")(it.label, it.reg_0x66), t("modalRestoreCommitOk"));
            if (!ok) return;
            try {
              const r = await apiPost("/api/restore", { filename: it.filename, commit: true, confirm: "COMMIT" });
              toast(t("toastRestoreCommitOk")(r.count, r.commit && r.commit.ack_ok));
              await refreshStatus();
            } catch (e) { toast(e.message, "err"); }
          },
        }, t("bkRestoreCommit")),
      );
      if (!it.locked) {
        actions.appendChild(el("button", {
          class: "btn ghost", type: "button",
          onclick: async () => {
            const ok = await askConfirm(t("modalDelT"), t("modalDelM")(it.filename), t("modalDelOk"));
            if (!ok) return;
            try {
              await apiPost("/api/backups/delete", { filename: it.filename });
              toast(t("toastBkDeleted")(it.filename));
              await refreshBackups();
            } catch (e) { toast(e.message, "err"); }
          },
        }, t("bkDelete")));
      }
      host.appendChild(el("div", { class: "bk-item" + (it.locked ? " locked" : "") },
        el("div", null,
          el("div", { class: "bk-title" }, it.label || it.filename, badges),
          el("div", { class: "bk-meta" }, `${it.filename} | ${it.vid_hex}:${it.pid_hex} | 0x66=${it.reg_0x66} | ${it.created_at} | sha256:${it.sha256_short}`),
          it.note ? el("div", { class: "bk-note" }, it.note) : null,
          !it.valid && it.error ? el("div", { class: "bk-note", style: "color:#ff9c9c" }, it.error) : null,
        ),
        actions,
      ));
    }
  } catch (err) {
    toast(t("toastBkListErr")(err.message), "err");
  }
}

// ── Raw Registers Inspector ──────────────────────────────────────────────────
async function refreshRegs() {
  try {
    rawRegsCache = await apiGet(`/api/raw?lang=${encodeURIComponent(lang)}`);
    renderRegTable();
  } catch (err) {
    toast(t("toastRegErr")(err.message), "err");
  }
}

function renderRegTable() {
  if (!rawRegsCache) return;
  const mode = document.getElementById("selRegFilter").value;
  const tbody = document.getElementById("regTbody");
  tbody.replaceChildren();
  for (const r of rawRegsCache.rows) {
    if (mode === "nonzero" && r.val === 0) continue;
    if (mode === "writable" && !r.writable) continue;
    if (mode === "protected" && (r.writable || r.val === 0)) continue;
    tbody.appendChild(el("tr", null,
      el("td", { class: "mono" }, r.addr_hex),
      el("td", { class: "mono" }, r.val_hex),
      el("td", { class: "mono" }, r.ascii),
      el("td", null, el("span", { class: "badge " + (r.writable ? "ok" : "lock") }, r.writable ? t("permWritable") : t("permLocked"))),
      el("td", null, r.desc),
    ));
  }
}

// ── Event wiring ─────────────────────────────────────────────────────────────
function wirePair(rngId, inpId, onChange) {
  const r = document.getElementById(rngId);
  const n = document.getElementById(inpId);
  r.addEventListener("input", () => { n.value = r.value; if (onChange) onChange(); });
  n.addEventListener("change", () => { r.value = n.value; if (onChange) onChange(); });
}

async function runFirstRunBackup() {
  const dual = document.getElementById("chkOnbDual").checked;
  try {
    const r = await apiPost("/api/backup/factory", { dual_copy: dual });
    document.getElementById("onboardBackdrop").hidden = true;
    toast(t("toastOnbSaved")(r.saved.length));
    await refreshStatus();
    await refreshBackups();
  } catch (e) {
    toast(e.message, "err");
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  initModal();
  populateSelects();
  applyStaticI18n();

  document.getElementById("btnLang").addEventListener("click", toggleLanguage);
  document.getElementById("btnOnbSkip").addEventListener("click", () => {
    onboardDismissed = true;
    document.getElementById("onboardBackdrop").hidden = true;
  });
  document.getElementById("btnOnbSave").addEventListener("click", runFirstRunBackup);
  document.getElementById("btnBannerBackup").addEventListener("click", () => {
    document.getElementById("onboardBackdrop").hidden = false;
  });

  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      const name = btn.dataset.tab;
      document.getElementById("tab-" + name).classList.add("active");
      if (name === "backups") refreshBackups();
      if (name === "regs") refreshRegs();
      if (name === "dac" || name === "adc") redrawCurves();
    });
  });

  wirePair("rngDigDac", "inpDigDac", redrawCurves);
  wirePair("rngDigAdc", "inpDigAdc", null);
  wirePair("rngLimPoint", "inpLimPoint", null);

  document.getElementById("chkLock66").addEventListener("change", (e) => {
    const locked = e.target.checked;
    document.getElementById("rngDigDac").disabled = locked;
    document.getElementById("inpDigDac").disabled = locked;
    redrawCurves();
  });
  document.getElementById("chkLock65").addEventListener("change", (e) => {
    const locked = e.target.checked;
    document.getElementById("rngDigAdc").disabled = locked;
    document.getElementById("inpDigAdc").disabled = locked;
  });
  document.getElementById("dacEqEn").addEventListener("change", redrawCurves);
  document.getElementById("adcEqEn").addEventListener("change", redrawCurves);
  document.getElementById("chkComp2x").addEventListener("change", () => renderEqTable("dacEqTable", dacBands, true));

  document.querySelectorAll(".chip[data-pga-dac]").forEach((c) => {
    c.addEventListener("click", () => { document.getElementById("selPgaDac").value = c.dataset.pgaDac; });
  });

  document.getElementById("btnRefresh").addEventListener("click", refreshStatus);
  document.getElementById("btnReloadBk").addEventListener("click", refreshBackups);
  document.getElementById("btnReloadRegs").addEventListener("click", refreshRegs);
  document.getElementById("selRegFilter").addEventListener("change", renderRegTable);

  document.getElementById("btnPresetMic").addEventListener("click", () => {
    const p = appState && appState.presets.find((x) => x.id === "mic_voice_chat");
    if (p) applyPresetToForm(p);
  });

  document.getElementById("btnApplyDacEq").addEventListener("click", async () => {
    try {
      const r = await apiPost("/api/apply", {
        compensate_2x: document.getElementById("chkComp2x").checked,
        eq_dac: { en: document.getElementById("dacEqEn").checked, bands: dacBands },
      });
      toast(t("toastDacEqOk")(r.count));
      await refreshStatus();
    } catch (e) { toast(e.message, "err"); }
  });

  document.getElementById("btnApplyDacGain").addEventListener("click", async () => {
    const body = { pga_dac_idx: Number(document.getElementById("selPgaDac").value) };
    if (!document.getElementById("chkLock66").checked) {
      body.dig_dac_db = Number(document.getElementById("inpDigDac").value);
    }
    try {
      const r = await apiPost("/api/apply", body);
      toast(t("toastDacGainOk")(r.count));
      await refreshStatus();
    } catch (e) { toast(e.message, "err"); }
  });

  document.getElementById("btnApplyLim").addEventListener("click", async () => {
    try {
      await apiPost("/api/apply", {
        lim: {
          en: document.getElementById("limEn").checked,
          soft: document.getElementById("limSoft").checked,
          point: Number(document.getElementById("inpLimPoint").value),
          at: Number(document.getElementById("inpLimAt").value),
          rt: Number(document.getElementById("inpLimRt").value),
        },
      });
      toast(t("toastLimOk"));
      await refreshStatus();
    } catch (e) { toast(e.message, "err"); }
  });

  document.getElementById("btnApplyAdcEq").addEventListener("click", async () => {
    try {
      const r = await apiPost("/api/apply", {
        eq_adc: { en: document.getElementById("adcEqEn").checked, bands: adcBands },
      });
      toast(t("toastAdcEqOk")(r.count));
      await refreshStatus();
    } catch (e) { toast(e.message, "err"); }
  });

  document.getElementById("btnApplyAdcGain").addEventListener("click", async () => {
    const body = { pga_adc_idx: Number(document.getElementById("selPgaAdc").value) };
    if (!document.getElementById("chkLock65").checked) {
      body.dig_adc_db = Number(document.getElementById("inpDigAdc").value);
    }
    try {
      await apiPost("/api/apply", body);
      toast(t("toastAdcGainOk"));
      await refreshStatus();
    } catch (e) { toast(e.message, "err"); }
  });

  document.getElementById("btnApplyNg").addEventListener("click", async () => {
    try {
      await apiPost("/api/apply", {
        ng: {
          en: document.getElementById("ngEn").checked,
          gatevol: Number(document.getElementById("inpNgGv").value),
          thhigh: Number(document.getElementById("inpNgThH").value),
          thlow: Number(document.getElementById("inpNgThL").value),
          at: Number(document.getElementById("inpNgAt").value),
          rt: Number(document.getElementById("inpNgRt").value),
          noiset: Number(document.getElementById("inpNgNt").value),
        },
      });
      toast(t("toastNgOk"));
      await refreshStatus();
    } catch (e) { toast(e.message, "err"); }
  });

  document.getElementById("btnQuickRestore").addEventListener("click", async () => {
    try {
      const items = await apiGet("/api/backups");
      const factory = items.find((x) => x.locked && x.valid && x.filename.includes("_initial")) || items.find((x) => x.locked && x.valid);
      if (!factory) { toast(t("toastNoFactory"), "err"); return; }
      const ok = await askConfirm(t("modalQuickT"), t("modalQuickM")(factory.filename), t("modalQuickOk"));
      if (!ok) return;
      const r = await apiPost("/api/restore", { filename: factory.filename, commit: false });
      toast(t("toastFactoryQuickOk")(r.count));
      await refreshStatus();
    } catch (e) { toast(e.message, "err"); }
  });

  document.getElementById("btnCommit").addEventListener("click", async () => {
    const ok = await askConfirm(t("modalCommitT"), t("modalCommitM"), t("modalCommitOk"));
    if (!ok) return;
    try {
      const r = await apiPost("/api/commit", { confirm: "COMMIT" });
      toast(t("toastCommitOk")(r.ack_ok, r.checked_0x66));
      await refreshStatus();
    } catch (e) { toast(e.message, "err"); }
  });

  document.getElementById("btnCreateBk").addEventListener("click", async () => {
    try {
      const r = await apiPost("/api/backup", {
        label: document.getElementById("inpBkLabel").value,
        note: document.getElementById("inpBkNote").value,
      });
      document.getElementById("inpBkLabel").value = "";
      document.getElementById("inpBkNote").value = "";
      toast(t("toastBkCreated")(r.filename));
      await refreshBackups();
    } catch (e) { toast(e.message, "err"); }
  });

  document.getElementById("inpImportBk").addEventListener("change", async (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    try {
      const txt = await file.text();
      const rec = JSON.parse(txt);
      const r = await apiPost("/api/backups/import", { record: rec });
      toast(t("toastBkImported")(r.filename));
      await refreshBackups();
    } catch (err) {
      toast(t("toastBkImportErr")(err.message), "err");
    } finally {
      e.target.value = "";
    }
  });

  await refreshStatus();
  await refreshBackups();
});
