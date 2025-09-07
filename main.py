from itertools import count
from typing import Iterable, List, Tuple
from numpy import deg2rad, inf, mean, sin, sqrt
import pandas as pd
import pandas.io.clipboard as cb
import matplotlib.pyplot as plt
from Points import Points
from util import get_cv, half_round, get_se

n = 2.55
file = 1
deg = 10
ext_from = 8
ext_to = 28
area = 80
sample = 51


Ext = List[Tuple[bool, Tuple[float, float]]]


def read():
    """读数据"""
    a = pd.read_excel(f'附件/附件{file}.xlsx')
    x_axis = a['波数 (cm-1)']
    y_axis = a['反射率 (%)']
    return Points(x_axis, y_axis)


def draw_p(xs: Iterable[float], color=lambda _: 'black'):
    for x in xs:
        plt.plot([x, x], [0, 20], '-', color=color(x), linewidth=0.5)


def cp(i, ext: Ext):
    l1 = ext[0][1][0]
    r = ((i / 2) * l1) / (l1 - ext[i][1][0]) + 0.5
    return (round if ext[i][0] else half_round)(r)


def t(i, ext: Ext):
    return (cp(i, ext) - 0.5) * 0.001 * ext[i][1][0] / (2 * sqrt(n ** 2 - sin(deg2rad(deg)) ** 2))


def get_data(ext):
    return list(map(lambda i: t(i, ext), range(1, len(ext))))


def calc():
    ext = list(p.ext_ps(area, sample))
    min_cv = inf
    best_data = None
    best_interval = (0, 0)
    for i in range(len(ext)):
        for j in range(i + 15, len(ext)):
            data = get_data(ext[i:j])
            cv_now = get_cv(data)
            if cv_now < min_cv:
                min_cv = cv_now
                best_data = data
                best_interval = (i, j)
    return (ext, best_data, min_cv, get_se(best_data), best_interval)

p = read().map(True, lambda v: 10000000 /
                          v).filter(lambda x, y: y <= 20 and x <= 15000).denoise(sample)


(ext, data, cv, se, interval) = calc()

exted = ext[interval[0]:interval[1]]
a = cv
print(a)
cb.copy(a)

p.draw()
draw_p(map(lambda n: n[1][0],exted))
plt.savefig('./plot.svg')


