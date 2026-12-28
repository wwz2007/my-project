"""
main.py  --  程序入口
====================
启动图形界面：      python main.py
无界面命令行演示：  python main.py --demo   (无显示器/服务器上查看分步结果)
"""
import sys


def main_cli():
    import complement_core as core
    cases = [(5, 3, "add"), (127, 1, "add"), (-128, -1, "add"), (-3, -7, "sub")]
    for a, b, op in cases:
        print("=" * 64)
        print("算式: {} {} {}".format(a, "+" if op == "add" else "-", b))
        for st in core.simulate(a, b, op, 8):
            print("  " + st.title)
            for lab, cont in st.rows:
                print("      {:<14} {}".format(lab, cont))
            if st.carry:
                print("      {:<14} {}".format("carry", st.carry))
            print("      -> " + st.explain)


def main_gui():
    from ui_window import launch
    launch()


if __name__ == "__main__":
    if "--demo" in sys.argv:
        main_cli()
    else:
        try:
            main_gui()
        except Exception as exc:
            sys.stderr.write(
                "无法启动图形界面（可能没有显示环境）：{}\n"
                "可改用命令行演示：python main.py --demo\n".format(exc))
