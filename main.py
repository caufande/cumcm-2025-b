import pandas as pd
import matplotlib.pyplot as plt
from itertools import starmap, tee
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

    def __init__(self, x, y=None):
        if y:
            self.x = x
            self.y = y
        else:
            (x, y) = tee(x)
            self.x = starmap(lambda x, _: x, x)
            self.y = starmap(lambda _, y: y, y)

    def map(self, is_x, fn):
        if is_x:
            self.x = map(fn, self.x)
        else:
            self.y = map(fn, self.y)

    def show(self):
        plt.plot(list(self.x), list(self.y), '-', linewidth=0.1, label='acc')
        plt.legend()
        plt.xlabel('time')
        plt.ylabel('number')
        plt.savefig('./plot.svg')

    def der(self):
        self.x


def read():
    a = pd.read_excel('附件/附件1.xlsx')
    x_axis = a['波数 (cm-1)']
    y_axis = a['反射率 (%)']
    return Points(x_axis, y_axis)


p = read()
p.map(True, lambda v: 10000000 / v)
p.show()
