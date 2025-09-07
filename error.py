import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats


def graph(group1, group2):
    """
    Bland-Altman 分析
    """
    def bland_altman_plot(data1, data2):
        data1 = np.asarray(data1)
        data2 = np.asarray(data2)
        diff = data1 - data2
        md = np.mean(diff)
        sd = np.std(diff, axis=0)
        loa = [md - 1.96 * sd, md + 1.96 * sd]

        return md, sd, loa

    bias, std_diff, limits_of_agreement = bland_altman_plot(group1, group2)
    print(f"平均偏差: {bias:.4f}")
    print(f"差值的标准差: {std_diff:.4f}")
    print(f"95% 一致性界限 (LoA): [{limits_of_agreement[0]:.4f}, {
          limits_of_agreement[1]:.4f}]")
