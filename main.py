import pandas as pd
import matplotlib.pyplot as plt
from itertools import starmap
from collections import deque


def window(seq, n=2):
    it = iter(seq)
    win = deque((next(it, None) for _ in range(n)), maxlen=n)
    yield win
    append = win.append
    for e in it:
        append(e)
        yield win


class Points:

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def map(self, is_x, fn):
        if is_x:
            self.x = self.x.map(fn)
        else:
            self.y = self.y.map(fn)

    def show(self):
        plt.plot(self.x, self.y, '-', linewidth=0.1, label='acc')
        plt.legend()
        plt.xlabel('time')
        plt.ylabel('number')
        plt.savefig('./plot.svg')


def read():
    a = pd.read_excel('附件/附件1.xlsx')
    x_axis = a['波数 (cm-1)']
    y_axis = a['反射率 (%)']
    return Points(x_axis, y_axis)


p = read()
p.map(True, lambda v: 10000000 / v)
p.show()
