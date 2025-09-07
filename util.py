from collections import deque
from functools import reduce
from typing import Deque, Iterable, Tuple, TypeVar

from numpy import mean, sqrt, std


T = TypeVar('T')


def window(seq: Iterable[T], n=2) -> Iterable[Deque[T]]:
    """滑动窗口"""
    it = iter(seq)
    win = deque((next(it) for _ in range(n)), maxlen=n)
    yield win
    append = win.append
    for e in it:
        append(e)
        yield win


def cached_window(seq, n=2):
    """缓存的滑动窗口"""
    return map(lambda l: tuple(l), window(seq))


def average(li: Iterable[float]) -> float:
    """求迭代器 l 的平均数"""
    (sum, count) = reduce(lambda pre, now: (
        pre[0] + now, pre[1] + 1), li, (0, 0))
    return sum / count


def half_round(n: float) -> float:
    """半整数约分"""
    return round(n + 0.5) - 0.5


def get_cv(data):
    """变异系数"""
    return std(data, ddof=1) / mean(data)


def get_se(data):
    """标准误差"""
    return std(data, ddof=1) / sqrt(len(data))
