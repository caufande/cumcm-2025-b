from typing import Iterable, List, Tuple
from numpy import deg2rad, sin, sqrt
import pandas as pd
import matplotlib.pyplot as plt
from Points import Points
from util import half_round

n = 2.55
deg = 15
ext_from = 12
ext_to = 28



def read():
    """读数据"""
    a = pd.read_excel('附件/附件1.xlsx')
    x_axis = a['波数 (cm-1)']
    y_axis = a['反射率 (%)']
    return Points(x_axis, y_axis)


def draw_p(xs: Iterable[float], color=lambda _: 'black'):
    for x in xs:
        plt.plot([x, x], [0, 20], '-', color=color(x), linewidth=.1)


Ext = List[Tuple[bool, Tuple[float, float]]]


def cp(i, ext: Ext):
    l1 = ext[0][1][0]
    r = ((i / 2) * l1) / (l1 - ext[i][1][0]) + 0.5
    return (round if ext[i][0] else half_round)(r)


def t(i, ext: Ext):
    return (cp(i, ext) - 0.5) * 0.001 * ext[i][1][0] / (2 * sqrt(n ** 2 - sin(deg2rad(deg)) ** 2))


p = read().map(True, lambda v: 10000000 /
               v).filter(lambda x, y: y <= 20 and x <= 15000).denoise(50)
ext = list(p.ext_ps(30))
ext = ext[ext_from:ext_to]
p.draw()
draw_p(map(lambda n: n[1][0], ext), lambda n: 'red' if n in range(ext_from, ext_to) else 'black' )
plt.savefig('./plot.svg')

for i in range(1, len(ext)):
    print(i, cp(i, ext), t(i, ext))
