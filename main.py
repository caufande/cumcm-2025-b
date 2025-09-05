import pandas as pd
import matplotlib.pyplot as plt

a = pd.read_excel('附件/附件1.xlsx');
x_axis = a['波数 (cm-1)'].map(lambda v: 10000000/v)
y_axis = a['反射率 (%)']
data = zip(x_axis, y_axis)

plt.plot(x_axis, y_axis, 'b*--', alpha=0.5, linewidth=1, label='acc')
plt.legend() # 显示标签
plt.xlabel('time') # 设置x轴标签
plt.ylabel('number') # 设置y轴标签
plt.savefig('./plot.png')  # 保存到 Windows 目录