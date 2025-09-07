from collections import deque
from functools import reduce


def window(seq, n=2):
    """滑动窗口"""
    it = iter(seq)
    win = deque((next(it, None) for _ in range(n)), maxlen=n)
    yield win
    append = win.append
    for e in it:
        append(e)
        yield win


def cached_window(seq, n=2):
    """缓存的滑动窗口"""
    return map(lambda l: tuple(l), window(seq))


def average(li):
    """求迭代器 l 的平均数"""
    (sum, count) = reduce(lambda pre, now: (
        pre[0] + now, pre[1] + 1), li, (0, 0))
    return sum / count

def half_round(n):
    """半整数约分"""
    return round(n + 0.5) - 0.5
