import pandas as pd
import matplotlib.pyplot as plt
from itertools import starmap, tee
from collections import deque


def window(seq, n=2):
    """滑动窗口"""
    it = iter(seq)
    win = deque((next(it, None) for _ in range(n)), maxlen=n)
    yield win
    append = win.append
    for e in it:
        append(e)
        yield win


def average(li):
    """求迭代器 l 的平均数"""
    (sum, count) = reduce(lambda pre, now: (
        pre[0] + now, pre[1] + 1), li, (0, 0))
    return sum / count


class Points:
    """点集"""

    def __init__(self, x, y=None):
        if y is not None:
            self.x = x
            self.y = y
        else:
            (x, y) = tee(x)
            self.x = starmap(lambda x, _: x, x)
            self.y = starmap(lambda _, y: y, y)

    def map(self, is_x, fn):
        """变换"""
        if is_x:
            self.x = map(fn, self.x)
        else:
            self.y = map(fn, self.y)

    def average(self):
        """点集平均点，消耗掉自身"""
        return tuple(average(li) for li in (self.x, self.y))

    def merge(self, p):
        """合并点集 p 到自身"""
        self.x = p.x
        self.y = p.y

    def show(self):
        """显示"""
        plt.plot(list(self.x), list(self.y), '-', linewidth=0.1, label='acc')
        plt.legend()
        plt.xlabel('time')
        plt.ylabel('number')
        plt.savefig('./plot.svg')

    def der(self):
        """求导"""
        self.merge(
            Points(
                starmap(
                    lambda p1, p2: ((p1[0] + p2[0]) / 2, (p2[1] - p1[1]) /
                                    (p2[0] - p1[0])),
                    window(zip(self.x, self.y)))))

    def denoise(self, sample=3):
        """用 sample 个临近点来降噪"""

        self.merge(
            Points(
                map(lambda pl: Points(pl).average(),
                    window(zip(self.x, self.y), sample))))


def read():
    """读数据"""
    a = pd.read_excel('附件/附件1.xlsx')
    x_axis = a['波数 (cm-1)']
    y_axis = a['反射率 (%)']
    return Points(x_axis, y_axis)


p = read()
p.map(True, lambda v: 10000000 / v)
p.denoise()
p.show()
