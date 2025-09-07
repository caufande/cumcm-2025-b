from itertools import count, starmap, tee
from typing import Deque, Iterable, List, Tuple

import matplotlib.pyplot as plt
from numpy import interp

from scipy.interpolate import UnivariateSpline, interp1d
from util import average, cached_window, window


class Points:
    """点集"""

    x: List[float]
    y: List[float]

    def __init__(self, x, y=None):
        if y is not None:
            self.x = list(x)
            self.y = list(y)
        else:
            (x, y) = tee(x)
            self.x = list(starmap(lambda x, _: x, x))
            self.y = list(starmap(lambda _, y: y, y))
        self.interp = interp1d(
            self.x, self.y, kind='quadratic', fill_value='extrapolate')

    def map(self, is_x, fn):
        """变换"""
        if is_x:
            return Points(list(map(fn, self.x)), self.y)
        else:
            return Points(self.x, list(map(fn, self.y)))

    def average(self):
        """点集平均点"""
        return tuple(sum(li) / len(li) for li in (self.x, self.y))

    def draw(self):
        """显示"""
        plt.plot(self.x, self.y, '-', linewidth=1, label='acc')
        plt.xlabel('wavelength')
        plt.ylabel('reflectance')
        plt.legend()
        return plt

    def der(self):
        """求导"""
        return Points(
            starmap(
                lambda p1, p2: ((p1[0] + p2[0]) / 2,
                                (p2[1] - p1[1]) / (p2[0] - p1[0])),
                window(zip(self.x, self.y))))

    def denoise(self, sample=3):
        """用 sample 个临近点来降噪"""
        return Points(
            map(lambda pl: Points(pl).average(),
                window(zip(self.x, self.y), sample)))

    def zeros(self, area=3):
        """求得零点"""
        checked = set()

        def check_in(n):
            f = n in checked
            for i in range(n - area, n + area + 1):
                checked.add(i)
            return f

        pairs: Iterable[Tuple[Tuple[Tuple[float, float], ...], float]] = zip(
            cached_window(zip(self.x, self.y)), count())
        return map(
            lambda p: (p[0][0][0] + p[0][1][0]) / 2,
            filter(lambda p: p[0][0][1] * p[0][1][1] <= 0 and not check_in(p[1]), pairs))

    def ext_ps(self, area=3, sample=3) -> Iterable[Tuple[bool, Tuple[float, float]]]:
        """求极值点"""
        d1 = self.der().denoise(sample)
        d2 = d1.der().denoise(sample)
        x = list(d1.zeros(area))
        poss = d2.interp(x)
        y = self.interp(x)
        return zip(map(lambda p: p < 0, poss), zip(x, y))

    def filter(self, fn):
        """过滤"""
        (z1, z2) = tee(zip(self.x, self.y))
        return Points(starmap(lambda _, p: p, filter(
            lambda n: n[0], zip(starmap(fn, z1), z2))))
