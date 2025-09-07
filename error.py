import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats


def graph(group1, group2):
    # Bland-Altman 分析
    def bland_altman_plot(data1, data2):
        data1 = np.asarray(data1)
        data2 = np.asarray(data2)
        mean = np.mean([data1, data2], axis=0)  # 每对数据的平均值
        diff = data1 - data2                   # 每对数据的差值
        md = np.mean(diff)           # 平均差 (Bias)
        sd = np.std(diff, axis=0)    # 差值的标准差
        # 95%一致性界限 (Limits of Agreement)
        loa = [md - 1.96 * sd, md + 1.96 * sd]

        plt.figure(figsize=(8, 6))
        plt.scatter(mean, diff, alpha=0.5)
        plt.axhline(md, color='gray', linestyle='--',
                    label=f'Mean Difference: {md:.4f}')
        plt.axhline(loa[0], color='red', linestyle='--',
                    label=f'95% LoA Lower: {loa[0]:.4f}')
        plt.axhline(loa[1], color='red', linestyle='--',
                    label=f'95% LoA Upper: {loa[1]:.4f}')
        plt.axhline(0, color='blue', linestyle='-', alpha=0.2)

        plt.xlabel('Average of Two Measurements')
        plt.ylabel('Difference (Group1 - Group2)')
        plt.title('Bland-Altman Plot')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig('./plot.svg')

        return md, sd, loa

# 绘制Bland-Altman图并获取关键指标
    bias, std_diff, limits_of_agreement = bland_altman_plot(group1, group2)
    print("\n=== Bland-Altman 分析结果 ===")
    print(f"平均偏差 (Bias): {bias:.4f}")
    print(f"差值的标准差: {std_diff:.4f}")
    print(f"95% 一致性界限 (LoA): [{limits_of_agreement[0]:.4f}, {
          limits_of_agreement[1]:.4f}]")
