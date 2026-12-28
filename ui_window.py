"""
ui_window.py  --  补码加减法运算模拟器 · Tkinter 界面
==================================================
界面只负责“渲染第 i 个 Step + 高亮”，所有补码计算都在 complement_core 中完成。
若本机无显示环境（如服务器），请用无界面模式：python main.py --demo。
"""
import tkinter as tk
from tkinter import ttk, messagebox

import complement_core as core

MONO = ("Courier New", 14, "bold")
MONO_SMALL = ("Courier New", 11)
BG_NORMAL = "#eef3fb"
BG_SIGN = "#ffe6cc"
BG_HL = "#b6e388"
BG_CARRY = "#fff2b2"
BG_OVERFLOW = "#ffd0d0"


class SimWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.steps = []
        self.idx = 0
        root.title("补码加减法运算模拟器")
        root.geometry("820x600")
        root.resizable(False, False)
        self._build()

    def _build(self):
        top = ttk.Frame(self.root, padding=8)
        top.pack(fill="x")
        ttk.Label(top, text="字长:").pack(side="left")
        self.bits_var = tk.StringVar(value="8")
        ttk.Combobox(top, textvariable=self.bits_var, values=["4", "8", "16"],
                     width=4, state="readonly").pack(side="left", padx=(2, 10))
        ttk.Label(top, text="A:").pack(side="left")
        self.a_var = tk.StringVar(value="5")
        ttk.Entry(top, textvariable=self.a_var, width=6).pack(side="left", padx=(2, 8))
        ttk.Label(top, text="B:").pack(side="left")
        self.b_var = tk.StringVar(value="3")
        ttk.Entry(top, textvariable=self.b_var, width=6).pack(side="left", padx=(2, 8))
        self.op_var = tk.StringVar(value="add")
        ttk.Radiobutton(top, text="加", variable=self.op_var, value="add").pack(side="left")
        ttk.Radiobutton(top, text="减", variable=self.op_var, value="sub").pack(side="left", padx=(4, 10))
        ttk.Button(top, text="运算", command=self.run).pack(side="left")

        self.status = tk.Label(self.root, text="输入操作数后点击『运算』。",
                               anchor="w", padx=10, pady=4, bg=BG_NORMAL)
        self.status.pack(fill="x")

        self.grid_frame = ttk.Frame(self.root, padding=10)
        self.grid_frame.pack(fill="both", expand=True)

        bottom = ttk.Frame(self.root, padding=8)
        bottom.pack(fill="x")
        ttk.Button(bottom, text="上一步", command=self.prev).pack(side="left", padx=4)
        ttk.Button(bottom, text="下一步", command=self.next).pack(side="left", padx=4)
        self.play_btn = ttk.Button(bottom, text="自动播放", command=self.toggle_play)
        self.play_btn.pack(side="left", padx=4)
        ttk.Button(bottom, text="重置", command=self.reset).pack(side="left", padx=4)
        self.pos_lbl = ttk.Label(bottom, text="")
        self.pos_lbl.pack(side="right")

    def run(self):
        self._stop_play()
        try:
            bits = int(self.bits_var.get())
            a = int(self.a_var.get())
            b = int(self.b_var.get())
            self.steps = core.simulate(a, b, self.op_var.get(), bits)
            self.idx = 0
            self.render()
        except ValueError as e:
            messagebox.showwarning("输入错误", str(e))

    def render(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()
        if not self.steps:
            return
        st = self.steps[self.idx]
        bits = self._cur_bits()
        bg = BG_OVERFLOW if st.overflow else BG_NORMAL
        self.status.config(text=st.title + "  |  " + st.explain, bg=bg)
        self._show_step(st, bits)
        self.pos_lbl.config(text="步骤 {}/{}".format(self.idx + 1, len(self.steps)))
        self.root.update_idletasks()

    def _cur_bits(self):
        try:
            return int(self.bits_var.get())
        except Exception:
            return 8

    def _show_step(self, st, bits):
        r = 0
        if st.carry:
            self._place_label(0, r, "进位", MONO_SMALL)
            for c, ch in enumerate(st.carry):
                self._bit_cell(c + 1, r, ch, BG_CARRY)
            r += 1
        for lab, cont in st.rows:
            self._place_label(0, r, lab, MONO_SMALL)
            if len(cont) == bits:
                for i, ch in enumerate(cont):
                    color = self._cell_color(i, st)
                    self._bit_cell(i + 1, r, ch, color)
            else:
                # 文字结果跨位宽显示，避免把“符号位”所在列撑宽
                self._place_label(1, r, cont, MONO, width=0,
                                  columnspan=bits, sticky="w", anchor="w")
            r += 1

    def _cell_color(self, i, st):
        if i in st.highlights:
            return BG_HL
        if i == 0:
            return BG_SIGN
        return "#ffffff"

    def _place_label(self, col, row, text, font, width=16, columnspan=1,
                     sticky="e", anchor="e"):
        tk.Label(self.grid_frame, text=text, font=font, anchor=anchor,
                 width=width).grid(row=row, column=col, columnspan=columnspan,
                                   sticky=sticky, padx=2, pady=1)

    def _bit_cell(self, col, row, ch, bg):
        tk.Label(self.grid_frame, text=ch, font=MONO, width=2, bg=bg,
                 relief="solid").grid(row=row, column=col, padx=1, pady=1)

    def prev(self):
        if self.idx > 0:
            self.idx -= 1
            self.render()

    def next(self):
        if self.idx < len(self.steps) - 1:
            self.idx += 1
            self.render()

    def reset(self):
        self._stop_play()
        self.idx = 0
        if self.steps:
            self.render()

    def toggle_play(self):
        if getattr(self, "_after", None):
            self._stop_play()
        else:
            self._play_tick()

    def _play_tick(self):
        if self.idx < len(self.steps) - 1:
            self.idx += 1
            self.render()
            self._after = self.root.after(1200, self._play_tick)
        else:
            self._stop_play()

    def _stop_play(self):
        if getattr(self, "_after", None):
            self.root.after_cancel(self._after)
            self._after = None


def launch():
    root = tk.Tk()
    SimWindow(root)
    root.mainloop()
