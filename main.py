import pandas as pd

a = pd.read_excel('附件/附件1.xlsx');
data = zip(a['波数 (cm-1)'], a['反射率 (%)'])
print(list(data))

