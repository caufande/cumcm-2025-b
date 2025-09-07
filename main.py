from itertools import starmap
from numpy import deg2rad, degrees, sin, sqrt
import pandas as pd
from Points import Points
from util import half_round

n = 2.55


def read():
    """读数据"""
    a = pd.read_excel('附件/附件1.xlsx')
    x_axis = a['波数 (cm-1)']
    y_axis = a['反射率 (%)']
    return Points(x_axis, y_axis)


def get_zeros(p: Points, p_d2: Points, plt=None):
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


def cp(i, zeros):
    l1 = zeros[0][1]
    r = ((i / 2) * l1) / (l1 - zeros[i][1]) + 0.5
    return (round if zeros[i][0] else half_round)(r)


def t(i, zeros):
    return (cp(i, zeros) - 0.5) * 0.001 * zeros[i][1] / (2 * sqrt(n ** 2 - sin(deg2rad(10)) ** 2))


p = read()
p.map(True, lambda v: 10000000 / v)
p.filter(lambda x, y: y <= 20 and x <= 15000)
p_graph = p.copy()
p.denoise(50)
p.der()
p_d2 = p.copy()
p_d2.der()
zeros = get_zeros(p, p_d2, p_graph.draw())
for i in range(1, 23 - 10):
    print(i, cp(i, zeros), t(i, zeros))
