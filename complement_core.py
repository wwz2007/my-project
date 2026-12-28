"""
complement_core.py  --  补码加减法运算模拟器 · 核心计算模块
================================================================
设计要点
  一次完整运算被拆成有序的 Step(步骤)列表。界面(UI)只负责渲染第 i 个 Step，
  不参与任何补码计算，算法与本模块完全解耦，方便分工、演示与单元测试。

约定
  * 位串一律为字符串，最左位是符号位(0 正 / 1 负)。
  * 位下标从左往右编号：0 为符号位，bits-1 为最低位。
  * 纯计算，无 print、无 GUI 依赖。
"""
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class Step:
    """一个可渲染的运算步骤。"""
    title: str                                  # 步骤标题
    rows: List[Tuple[str, str]] = field(default_factory=list)  # [(标签, 内容), ...]
    carry: str = ""                             # 与位串对齐的进位链(最高进位在最左)
    highlights: List[int] = field(default_factory=list)  # 本步重点高亮的位下标
    explain: str = ""                           # 一句中文解释
    overflow: bool = False                      # 本步是否判定为溢出
    is_result: bool = False                     # 是否为最终结果步


# ---------------------------------------------------------------- 基础转换

def value_range(bits: int) -> Tuple[int, int]:
    """n 位补码可表示的真值范围。"""
    return -(1 << (bits - 1)), (1 << (bits - 1)) - 1


def to_twos_comp(value: int, bits: int) -> str:
    """十进制整数 -> bits 位补码位串。越界抛 ValueError。"""
    lo, hi = value_range(bits)
    if not (lo <= value <= hi):
        raise ValueError(f"输入 {value} 超出 {bits} 位补码范围 [{lo}, {hi}]")
    if value >= 0:
        return format(value, "0{}b".format(bits))
    mag = format(-value, "0{}b".format(bits))          # 绝对值原码
    inv = "".join("1" if c == "0" else "0" for c in mag)  # 按位取反
    return _bin_add_trunc(inv, "0" * (bits - 1) + "1")     # 末位加 1


def from_twos_comp(bitstr: str) -> int:
    """补码位串 -> 十进制真值。"""
    bits = len(bitstr)
    if bitstr[0] == "0":
        return int(bitstr, 2)
    inv = "".join("1" if c == "0" else "0" for c in bitstr)
    return -(int(inv, 2) + 1)


def _bin_add_trunc(a: str, b: str) -> str:
    """两个等长位串相加，截断到原宽度(模拟硬件丢弃最高进位)。"""
    res, _ = add_bits(a, b)
    return res


def negate_bitstr(bitstr: str) -> str:
    """对整个补码位串取负(求补)：按位取反后末位加 1。"""
    bits = len(bitstr)
    inv = "".join("1" if c == "0" else "0" for c in bitstr)
    return _bin_add_trunc(inv, "0" * (bits - 1) + "1")


# ---------------------------------------------------------------- 逐位加法

def add_bits(a: str, b: str) -> Tuple[str, str]:
    """
    逐位相加。
    返回 (sum_bits, carry_chain)：
      sum_bits   : 与输入等长的和位串
      carry_chain: 长度 bits+1 的进位串，最左是最终进位(将被硬件丢弃)，
                   其后每位是"产生该位结果后向更高位的进位"，逐位对齐便于动画。
    """
    bits = len(a)
    carry = 0
    result = ["0"] * bits
    # enter[i] = 进入第 i 位(从左数)时的进位输入
    enter = [0] * (bits + 1)
    for i in range(bits - 1, -1, -1):
        s = int(a[i]) + int(b[i]) + carry
        result[i] = str(s & 1)
        carry = s >> 1
        enter[i] = carry
    return "".join(result), "".join(str(x) for x in enter)


# ---------------------------------------------------------------- 溢出判断(三判据)

def overflow_judge(a_val: int, b_val: int, op: str, bits: int,
                   sum_bits: str, carry_chain: str) -> dict:
    """同时给出三种溢出判据。"""
    eff_b = b_val if op == "add" else -b_val          # 减法等价于加负数补码
    true_sum = a_val + eff_b
    lo, hi = value_range(bits)

    # 1) 进位异或法：符号位进位输入 与 次高数值位进位输出 不同则溢出
    #    carry_chain[0] 为符号位向外进位，carry_chain[1] 为进入符号位的进位
    carry_out_sign = int(carry_chain[0])
    carry_in_sign = int(carry_chain[1])
    xor_overflow = carry_out_sign ^ carry_in_sign
    xor_is_over = xor_overflow == 1

    # 2) 真值范围法
    range_overflow = not (lo <= true_sum <= hi)

    # 3) 双符号位(变形补码)法：结果符号 01=正溢出, 10=负溢出
    if true_sum > hi:
        double_sign = "01"
    elif true_sum < lo:
        double_sign = "10"
    else:
        double_sign = "00" if true_sum >= 0 else "11"
    double_overflow = double_sign in ("01", "10")

    return {
        "true_sum": true_sum,
        "lo": lo, "hi": hi,
        "carry_out_sign": carry_out_sign,
        "carry_in_sign": carry_in_sign,
        "xor_overflow": xor_is_over,
        "range_overflow": range_overflow,
        "double_sign": double_sign,
        "double_overflow": double_overflow,
        "overflow": xor_is_over or range_overflow or double_overflow,
        "machine_value": from_twos_comp(sum_bits),
    }


# ---------------------------------------------------------------- 主流程

def simulate(a_val: int, b_val: int, op: str, bits: int = 8) -> List[Step]:
    """
    生成一次运算的全部步骤。
    op: 'add' 或 'sub'。
    越界输入会在转换阶段抛 ValueError，由 UI 捕获后给出友好提示。
    """
    steps: List[Step] = []

    a_bits = to_twos_comp(a_val, bits)
    b_bits = to_twos_comp(b_val, bits)
    lo, hi = value_range(bits)

    # 步骤 1：转补码
    steps.append(Step(
        title="① 转换为补码",
        rows=[("A  = {}".format(a_val), a_bits),
              ("B  = {}".format(b_val), b_bits)],
        explain="最高位为符号位；{} 位补码可表示范围 [{}, {}]。".format(bits, lo, hi)))

    if op == "sub":
        # 减法 -> 对 B 求补 -> 转成加法
        neg_b = negate_bitstr(b_bits)
        # 求补分步(按位取反 -> 末位加1)
        inv_b = "".join("1" if c == "0" else "0" for c in b_bits)
        steps.append(Step(
            title="② 减法转加法：对 B 求补 (按位取反)",
            rows=[("B", b_bits), ("取反", inv_b)],
            highlights=list(range(bits)),
            explain="A - B 等价于 A + (-B)。先对 B 连同符号位按位取反。"))
        steps.append(Step(
            title="③ 求补：末位加 1",
            rows=[("取反", inv_b), ("+ 1", "0" * (bits - 1) + "1"),
                  ("-B  = {}".format(-b_val), neg_b)],
            explain="取反后最低位加 1，得到 -B 的补码。"))
        operand_b = neg_b
    else:
        operand_b = b_bits

    # 逐位相加
    sum_bits, carry_chain = add_bits(a_bits, operand_b)
    # 进位链对齐：把最终进位单独放最左，展示进位行
    steps.append(Step(
        title="④ 逐位相加（含进位链）",
        rows=[("A ", a_bits),
              ("+B", operand_b),
              ("S ", sum_bits)],
        carry=carry_chain,
        highlights=[0],
        explain="逐位相加，最高位进位被硬件丢弃（只保留 {} 位）。".format(bits)))

    ov = overflow_judge(a_val, b_val, op, bits, sum_bits, carry_chain)

    if ov["overflow"]:
        steps.append(Step(
            title="⑤ 溢出判断：发生溢出！",
            rows=[("机器结果", sum_bits),
                  ("机器误读为", str(ov["machine_value"])),
                  ("真实结果应为", str(ov["true_sum"]))],
            highlights=[0],
            explain=("进位异或 {}⊕{}={} → 溢出；双符号位 {}；真值 {} 超出 [{}, {}]。"
                     .format(ov["carry_out_sign"], ov["carry_in_sign"],
                             ov["carry_out_sign"] ^ ov["carry_in_sign"],
                             ov["double_sign"], ov["true_sum"], ov["lo"], ov["hi"])),
            overflow=True, is_result=True))
    else:
        steps.append(Step(
            title="⑤ 溢出判断：未溢出",
            rows=[("机器结果", sum_bits),
                  ("真值", str(ov["machine_value"]))],
            explain=("进位异或 {}⊕{}=0 → 无溢出；双符号位 {}；结果真值 = {}。"
                     .format(ov["carry_out_sign"], ov["carry_in_sign"],
                             ov["double_sign"], ov["machine_value"])),
            is_result=True))

    return steps


# 演示用例：可直接在命令行运行 python complement_core.py 查看
def _demo():
    for a, b, op in [(5, 3, "add"), (127, 1, "add"),
                     (-128, -1, "add"), (-3, -7, "sub")]:
        print("=" * 60)
        print("用例: {} {} {}".format(a, "+" if op == "add" else "-", b))
        for st in simulate(a, b, op, 8):
            print("  " + st.title)
            for lab, cont in st.rows:
                print("      {:<14} {}".format(lab, cont))
            if st.carry:
                print("      {:<14} {}".format("carry", st.carry))
            print("      -> " + st.explain)


if __name__ == "__main__":
    _demo()
