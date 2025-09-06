import pandas as pd
from Points import Points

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
