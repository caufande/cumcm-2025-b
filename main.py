import pandas as pd
import matplotlib.pyplot as plt

def read():
	a = pd.read_excel('附件/附件1.xlsx');
	x_axis = a['波数 (cm-1)'].map(lambda v: 10000000 / v)
	y_axis = a['反射率 (%)']
	return zip(x_axis , y_axis)

def show(x_axis, y_axis):
	plt.plot(x_axis, y_axis, '-', linewidth=0.1, label='acc')
	plt.legend()
	plt.xlabel('time')
	plt.ylabel('number')
	plt.savefig('./plot.svg')