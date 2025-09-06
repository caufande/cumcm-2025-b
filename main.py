from functools import reduce
from numpy import degrees, sin, sqrt
import pandas as pd
import matplotlib.pyplot as plt
from itertools import count, starmap, tee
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


def cached_window(seq, n=2):
    return map(lambda l: tuple(l), window(seq))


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

    def draw(self):
        """显示，消耗掉自身"""
        plt.plot(list(self.x), list(self.y), '-', linewidth=0.1, label='acc')
        plt.xlabel('time')
        plt.ylabel('number')
        plt.legend()
        return plt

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

    def copy(self):
        """复制自己"""
        (x1, x2) = tee(self.x)
        (y1, y2) = tee(self.y)
        self.x = x1
        self.y = y1
        return Points(x2, y2)

    def zeros(self, sample=3):
        """求得零点，消耗掉自身"""
        checked = set()

        def check_in(n):
            f = n in checked
            for i in range(n - sample, n + sample + 1):
                checked.add(i)
            return f
        z = zip(cached_window(zip(self.x, self.y)), count())
        a = filter(lambda p: p[0][0][1] * p[0][1]
                   [1] <= 0 and not check_in(p[1]), z)
        return map(lambda p: (p[0][0][0] + p[0][1][0]) / 2, a)

    def filter(self, fn):
        """过滤"""
        (z1, z2) = tee(zip(self.x, self.y))
        self.merge(Points(starmap(lambda _, p: p, filter(
            lambda n: n[0], zip(starmap(fn, z1), z2)))))


def read():
    """读数据"""
    a = pd.read_excel('附件/附件1.xlsx')
    x_axis = a['波数 (cm-1)']
    y_axis = a['反射率 (%)']
    return Points(x_axis, y_axis)


def get_zeros(p: Points, d2: Points, plt=None):
    counter = 0
    checking = list(range(10, 23))
    zeros = []
    for z in p.zeros(10):
        counter += 1
        if plt:
            plt.plot([z, z], [0, 20], '-', color=(
                ('blue'if counter % 2 else 'orange') if counter in checking else 'black'), linewidth=0.1)
        if counter in checking:
            zeros.append((counter % 2, z))
    if plt:
        plt.savefig('./plot.svg')
    return zeros


p = read()
p.map(True, lambda v: 10000000 / v)
p.filter(lambda x, y: y <= 20 and x <= 15000)
p1 = p.copy()
p.denoise(50)
p.der()
draw_zeros(p, p1.draw())
