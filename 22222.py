import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.signal import find_peaks, savgol_filter
import matplotlib.font_manager as fm
import matplotlib as mpl
from matplotlib.font_manager import FontProperties
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np


plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'SimHei', 'Microsoft YaHei', 'Noto Sans CJK SC']

plt.rcParams['axes.unicode_minus'] = False

def normalize_arccos_argument(x):
    """
    将反余弦参数归一化到[-1, 1]范围内
    利用余弦函数的周期性: cos(θ) = cos(θ + 2πk) = cos(2πk - θ)
    """
    if abs(x) <= 1:
        return x, 0  # 已经在范围内，不需要调整

    # 找到最接近的整数k，使得 x + 2k 落在[-1, 1]范围内
    k = round((1 - x) / 2)  # 计算需要平移的周期数
    normalized_x = x + 2 * k

    # 如果还在范围外，继续调整
    while abs(normalized_x) > 1:
        if normalized_x > 1:
            normalized_x -= 2
            k -= 1
        else:
            normalized_x += 2
            k += 1

    return normalized_x, k


def calculate_thickness_single_max(file_path, a):
    """
    使用反射率最大的极大值点直接计算厚度h

    参数:
    file_path: 数据文件路径
    a: 入射角度(度)
    """
    # 读取数据
    data = pd.read_excel(file_path)
    wavenumber = data.iloc[:, 0].values  # 波数 (cm⁻¹)
    reflectance = data.iloc[:, 1].values  # 反射率 (%)

    # 参数设置
    n0 = 1.0  # 空气折射率
    n = 3.4424  # 硅折射率
    a0 = np.deg2rad(a)

    # 计算折射角 beta (斯涅尔定律)
    beta = np.arcsin(n0 * np.sin(a0) / n)

    # 计算振幅反射率 r1 (空气-硅) 和 r2 (硅-空气)
    r1 = abs((n0 - n) / (n0 + n))
    r2 = -r1

    print(f"已知参数:")
    print(f"  空气折射率 n0: {n0}")
    print(f"  硅折射率 n: {n}")
    print(f"  入射角 a: {a}°")
    print(f"  折射角 beta: {np.rad2deg(beta):.2f}°")
    print(f"  振幅反射率 r1: {r1:.6f}")
    print(f"  振幅反射率 r2: {r2:.6f}")
    print(f"  cos(beta): {np.cos(beta):.6f}")

    # ==================== 找到反射率最大的极大值点 ====================
    print("\n寻找反射率最大的极大值点...")

    # 对反射率数据进行平滑处理
    reflectance_smooth = savgol_filter(reflectance, window_length=11, polyorder=3)

    # 找峰值（反射率最高的点）
    peaks, _ = find_peaks(reflectance_smooth, prominence=1, distance=10)

    if len(peaks) == 0:
        print("未找到极大值点！")
        return None

    # 找到反射率最大的那个极大值点
    max_reflectance_idx = peaks[np.argmax(reflectance_smooth[peaks])]
    max_wavenumber = wavenumber[max_reflectance_idx]
    max_reflectance = reflectance[max_reflectance_idx]

    print(f"找到 {len(peaks)} 个极大值点")
    print(f"反射率最大的极大值点:")
    print(f"  位置: 第{max_reflectance_idx}个数据点")
    print(f"  波数: {max_wavenumber:.2f} cm⁻¹")
    print(f"  反射率: {max_reflectance:.2f}%")

    # 绘制光谱和最大极大值点
    plt.figure(figsize=(12, 6))
    plt.plot(wavenumber, reflectance, 'b-', label='原始反射率', alpha=0.5, linewidth=1)
    plt.plot(wavenumber, reflectance_smooth, 'g-', label='平滑后反射率', alpha=0.8, linewidth=1)
    plt.plot(wavenumber[peaks], reflectance_smooth[peaks], 'ro', label='极大值点', markersize=4, alpha=0.6)
    plt.plot(max_wavenumber, max_reflectance, 'ms', label='最大反射率点', markersize=10, markerfacecolor='none',
             markeredgewidth=2)
    plt.xlabel('波数 (cm⁻¹)')
    plt.ylabel('反射率 (%)')
    plt.title(f'反射光谱及最大反射率点 (θ={a}°)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    rand = np.random.randint(1, 100)
    plt.savefig(f'./plot{rand}.svg')

    # ==================== 使用最大反射率点计算厚度h ====================
    print("\n使用最大反射率点计算厚度h:")

    wavelength = 1e7 / max_wavenumber  # 波数转波长 (nm)
    R_measured = max_reflectance / 100  # 转换为0-1之间

    # 使用公式计算厚度h:
    # h = λ/(4πn cosβ) × arccos[(r₁² + r₂² - R(1 + r₁²r₂²))/(2r₁r₂(R - 1))]

    # 计算分子部分
    numerator = r1 ** 2 + r2 ** 2 - R_measured * (1 + (r1 * r2) ** 2)

    # 计算分母部分
    denominator = 2 * r1 * r2 * (R_measured - 1)

    # 避免除零错误
    if abs(denominator) < 1e-10:
        print("分母接近零，无法计算！")
        return None

    # 计算括号内的值
    inner_value = numerator / denominator

    print(f"计算过程:")
    print(f"  波长 λ: {wavelength:.2f} nm")
    print(f"  反射率 R: {R_measured:.4f}")
    print(f"  分子: r₁² + r₂² - R(1 + r₁²r₂²) = {numerator:.6f}")
    print(f"  分母: 2r₁r₂(R - 1) = {denominator:.6f}")
    print(f"  原始反余弦参数: {inner_value:.6f}")

    # 归一化反余弦参数到[-1, 1]范围内
    normalized_value, k = normalize_arccos_argument(inner_value)

    if abs(inner_value) > 1:
        print(f"  归一化后参数: {normalized_value:.6f} (平移 {k} 个周期)")

    # 检查值域是否在[-1, 1]范围内
    if abs(normalized_value) > 1:
        print(f"反余弦参数 {normalized_value:.6f} 仍然超出范围，无法计算！")
        return None

    # 计算反余弦
    arccos_value = np.arccos(normalized_value)

    # 如果进行了周期平移，需要调整相位
    if k != 0:
        # 利用余弦函数的周期性: cos(θ) = cos(θ + 2πk)
        # 所以 arccos(cos(θ)) = θ + 2πk 或 2πk - θ
        # 我们选择物理上合理的解（厚度为正）
        arccos_value = 2 * np.pi * abs(k) - arccos_value
        print(f"  调整后的arccos值: {arccos_value:.6f} rad (考虑周期平移)")

    # 计算厚度h
    h = (wavelength * arccos_value) / (4 * np.pi * n * np.cos(beta))

    print(f"  arccos值: {arccos_value:.6f} rad")
    print(f"  4πn cosβ: {4 * np.pi * n * np.cos(beta):.6f}")

    print(f"\n最终结果:")
    print(f"  厚度 h = (λ × arccos值) / (4πn cosβ)")
    print(f"        = ({wavelength:.2f} × {arccos_value:.6f}) / {4 * np.pi * n * np.cos(beta):.6f}")
    print(f"        = {h:.2f} nm")
    print(f"        = {h / 1000:.3f} μm")

    return h


# 计算两个附件的结果
print("=" * 80)
print("附件3 (10°入射角) - 使用最大反射率点计算")
print("=" * 80)
h_10 = calculate_thickness_single_max('附件/附件3.xlsx', 10)

print("\n" + "=" * 80)
print("附件4 (15°入射角) - 使用最大反射率点计算")
print("=" * 80)
h_15 = calculate_thickness_single_max('附件/附件4.xlsx', 15)

print("\n" + "=" * 80)
print("附件1 (10°入射角) - 使用最大反射率点计算")
print("=" * 80)
h_101 = calculate_thickness_single_max('附件/附件1.xlsx', 15)

print("\n" + "=" * 80)
print("附件2 (15°入射角) - 使用最大反射率点计算")
print("=" * 80)
h_151 = calculate_thickness_single_max('附件/附件2.xlsx', 15)

# 汇总最终结果
results = []
if h_10 is not None:
    results.append(('附件3 (10°)', h_10))
if h_15 is not None:
    results.append(('附件4 (15°)', h_15))
if h_101 is not None:
    results.append(('附件1 (10°)', h_101))
if h_151 is not None:
    results.append(('附件2 (15°)', h_151))

if results:
    print("\n" + "=" * 80)
    print("最终汇总结果")
    print("=" * 80)

    for name, thickness in results:
        print(f"{name}: {thickness:.2f} nm ({thickness / 1000:.3f} μm)")

    # 计算所有结果的平均值
    thicknesses = [t for _, t in results]
    avg_thickness = np.mean(thicknesses)
    std_thickness = np.std(thicknesses)

    print(f"\n所有结果平均厚度: {avg_thickness:.2f} nm ({avg_thickness / 1000:.3f} μm)")
    print(f"厚度标准差: {std_thickness:.2f} nm")
    print(f"相对误差: {std_thickness / avg_thickness * 100:.2f}%")
else:
    print("所有计算都失败，请检查数据或参数设置")
