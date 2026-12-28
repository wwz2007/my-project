"""
test_complement.py  --  核心算法单元测试
运行：  python -m pytest test_complement.py -v
  或：  python test_complement.py
"""
import complement_core as core


def test_to_twos_comp_positive():
    assert core.to_twos_comp(5, 8) == "00000101"


def test_to_twos_comp_negative():
    assert core.to_twos_comp(-5, 8) == "11111011"


def test_from_twos_comp_roundtrip():
    for v in range(-128, 128):
        assert core.from_twos_comp(core.to_twos_comp(v, 8)) == v


def test_negate():
    assert core.negate_bitstr(core.to_twos_comp(3, 8)) == core.to_twos_comp(-3, 8)
    assert core.negate_bitstr(core.to_twos_comp(-7, 8)) == core.to_twos_comp(7, 8)


def test_add_bits_carry():
    s, c = core.add_bits("00000101", "00000011")
    assert s == "00001000"
    assert len(c) == 9


def test_overflow_positive():
    steps = core.simulate(127, 1, "add", 8)
    last = steps[-1]
    assert last.overflow is True


def test_overflow_negative():
    steps = core.simulate(-128, -1, "add", 8)
    assert steps[-1].overflow is True


def test_no_overflow_normal():
    steps = core.simulate(5, 3, "add", 8)
    assert steps[-1].overflow is False
    assert steps[-1].rows[-1][1] == "8"


def test_sub_as_add_no_overflow():
    # (-3) - (-7) = 4
    steps = core.simulate(-3, -7, "sub", 8)
    assert steps[-1].overflow is False
    assert steps[-1].rows[-1][1] == "4"


def test_range_error():
    try:
        core.to_twos_comp(200, 8)
        assert False, "应抛出越界异常"
    except ValueError:
        pass


def _run_all():
    fns = [v for k, v in sorted(globals().items())
           if k.startswith("test_") and callable(v)]
    passed = 0
    for fn in fns:
        fn()
        passed += 1
        print("PASS", fn.__name__)
    print("\n全部通过：{} 个用例".format(passed))


if __name__ == "__main__":
    _run_all()
