"""Command-line tool for KT02H20 safe DSP control (Windows native, zero pip deps)."""

from __future__ import annotations

import argparse
import json
import sys

from kt_core import KTManager, PGA_ADC_GAINS, PGA_DAC_GAINS, TYPE_IDS
from kt_safety import SafetyError


def _print_status(s: dict) -> None:
    d = s["device"]
    i = s["info"]
    h = s["health"]
    v = s["volume"]
    print(f"设备模式: {d['vid_hex']}:{d['pid_hex']} — {d['mode_label']}")
    print(f"固件信息: {i['vendor']} / {i['product']} | v{i['version']} ({i['build_date']}, {i['build_hash']})")
    print(f"序列号:   {i['serial']} | NVRAM VID:PID={i['nvram_vidpid']} | Magic={i['magic']} ({'OK' if h['magic_ok'] else 'BAD!'})")
    print(f"安全健康: 0x66={h['reg_0x66_hex']} (byte1={h['reg_0x66_byte1']}, {'正常' if h['reg_0x66_ok'] else '异常!!'}) | 0x65={h['reg_0x65_hex']} ({'正常' if h['reg_0x65_ok'] else '异常!!'})")
    print(f"\n[音量增益]")
    print(f"  耳机模拟 PGA (0x3B): idx={v['pga_dac_idx']} ({v['pga_dac_label']})")
    print(f"  耳机数字增益 (0x66): {v['dig_dac_db']:+.1f} dB")
    print(f"  麦模拟 PGA   (0x3A): idx={v['pga_adc_idx']} ({v['pga_adc_label']})")
    print(f"  麦数字增益   (0x65): {v['dig_adc_db']:+.1f} dB")
    for ch, label in (("eq_dac", "耳机 DAC PEQ"), ("eq_adc", "麦克风 ADC PEQ")):
        blk = s[ch]
        print(f"\n[{label}] ({'开启' if blk['en'] else '关闭'}, raw={blk['raw_en']})")
        for b in blk["bands"]:
            print(f"  Band {b['index']}: {b['type']:>3} {b['freq']:>5} Hz  {b['gain']:+5.1f} dB  Q={b['q']:.3f}")
    ng = s["ng"]
    lm = s["lim"]
    print(f"\n[NoiseGate 噪声门] {'开启' if ng['en'] else '关闭'} | gateVol={ng['gatevol']}dB TH={ng['thlow']}/{ng['thhigh']}dB AT={ng['at']}ms RT={ng['rt']}ms noiseT={ng['noiset']}ms")
    print(f"[Limiter   限幅器] {'开启' if lm['en'] else '关闭'} | SOFT={lm['soft']} point={lm['point']}dB AT={lm['at']}ms RT={lm['rt']}ms")


def main() -> None:
    mgr = KTManager()
    ap = argparse.ArgumentParser(description="KT02H20 安全白名单 CLI 工具")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="读取并显示当前设备健康状态与 DSP 参数")
    sub.add_parser("dump", help="只读列出全部响应的寄存器 (0x00..0xFF)")
    sub.add_parser("backups", help="列出所有备份快照")

    p_bk = sub.add_parser("backup", help="创建当前全寄存器备份快照")
    p_bk.add_argument("--label", default="", help="备份标签")
    p_bk.add_argument("--note", default="", help="备注")

    p_rs = sub.add_parser("restore", help="从备份文件恢复 DSP 寄存器（带 SHA-256 与 0x66 校验）")
    p_rs.add_argument("file", help="backups/ 下的 JSON 文件名")
    p_rs.add_argument("--commit", action="store_true", help="恢复后立即执行 0x53 固化到 Flash")

    p_pga = sub.add_parser("pga-dac", help="设置耳机模拟 PGA (0x3B) 索引 0..15")
    p_pga.add_argument("idx", type=int, help="0=mute, 1=-18dB .. 9=-6dB .. 13=0dB .. 15=+3dB")

    p_lim = sub.add_parser("lim", help="设置限幅器 Limiter（RAM 实时生效）")
    p_lim.add_argument("--en", type=int, choices=[0, 1])
    p_lim.add_argument("--soft", type=int, choices=[0, 1])
    p_lim.add_argument("--point", type=int, help="阈值 -36..-1 dB")

    p_cm = sub.add_parser("commit", help="显式发送 0x53 将当前 RAM 固化到 Flash")
    p_cm.add_argument("--yes", action="store_true", help="跳过交互确认")

    p_sv = sub.add_parser("serve", help="启动兼容 Firefox 的本地 Web 控制台")
    p_sv.add_argument("--port", type=int, default=8765)
    p_sv.add_argument("--open", action="store_true")

    args = ap.parse_args()
    try:
        if args.cmd == "status":
            _print_status(mgr.get_status())
        elif args.cmd == "dump":
            raw = mgr.get_raw_256()
            print(f"共响应 {raw['total']} 个寄存器（带 [白名单] 可写，其余锁死只读）：")
            for r in raw["rows"]:
                print(f"  {r['addr_hex']}: {r['val_hex']}  [{r['ascii']}]  {r['desc']}")
        elif args.cmd == "backups":
            items = mgr.list_backups()
            for it in items:
                lock = "LOCKED" if it.get("locked") else "user  "
                ok = "OK" if it.get("valid") else f"ERR:{it.get('error')}"
                print(f"[{lock}] {it['filename']} | {it.get('vid_hex')}:{it.get('pid_hex')} | 0x66={it.get('reg_0x66')} | {it.get('label')} | {ok}")
        elif args.cmd == "backup":
            res = mgr.create_backup(label=args.label, note=args.note)
            print("已保存备份：", res["path"])
        elif args.cmd == "restore":
            res = mgr.restore_backup(args.file, commit=args.commit)
            print(f"已从 {args.file} 恢复 {res['count']} 个寄存器，全部匹配={res['all_ok']}")
            if res["commit"]:
                print("Flash 固化结果：", json.dumps(res["commit"], ensure_ascii=False))
        elif args.cmd == "pga-dac":
            res = mgr.apply_patch({"pga_dac_idx": args.idx})
            print(f"已将 A_DAC (0x3B) 设为 idx={args.idx} ({PGA_DAC_GAINS[args.idx]})（RAM 生效，未写 Flash）")
        elif args.cmd == "lim":
            lm = {}
            if args.en is not None:
                lm["en"] = bool(args.en)
            if args.soft is not None:
                lm["soft"] = bool(args.soft)
            if args.point is not None:
                lm["point"] = args.point
            mgr.apply_patch({"lim": lm})
            print("已更新 Limiter（RAM 生效，未写 Flash）")
        elif args.cmd == "commit":
            if not args.yes:
                ans = input("确认将当前 RAM 设置写入 Flash/NVRAM（0x53）？输入 COMMIT 确认: ").strip()
                if ans != "COMMIT":
                    print("已取消。")
                    return
            print(json.dumps(mgr.hid.commit_nvram(), ensure_ascii=False, indent=2))
        elif args.cmd == "serve":
            import server
            sys.argv = [sys.argv[0], "--port", str(args.port)] + (["--open"] if args.open else [])
            server.main()
    except (SafetyError, ConnectionError, FileNotFoundError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
