"""2.3.4 层次聚类（经济发展数据）

对区域经济发展指标做层次聚类并绘制树状图，给出城市分群结论。
源 notebook：2.3.4层次聚类(经济发展数据).ipynb
"""
import sys
from pathlib import Path
from scipy.spatial.distance import pdist

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch23_层次聚类"
use_data("ch23")
fig_n = 1


# %% [markdown]
# ### cities_10记录了十个沿海省份的经济指标，通过降维方法对各省、市经济发展情况
# 变量含义如下：
# |变量|含义|
# |:--:|:--:|
# |AREA|地区|
# |X1|GDP|
# |X2|人均GDP|
# |X3|工业增加值|
# |X4|第三产业增加值|
# |X5|固定资产投资|
# |X6|基本建设投资|
# |X7|社会消费品零售总额|
# |X8|海关出口总额|
# |X9|地方财政收入|
# …（后续说明见原 notebook）
# %% [markdown]
# ### 读取数据 -> 标准化 -> 因子分析
# %%
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from fa_kit import FactorAnalysis

#读取数据，中文编码`gbk`
cities = pd.read_csv("cities_10.csv", encoding='utf-8-sig')

# 学生标准化
scaler = StandardScaler()
scale_cities = scaler.fit_transform(cities.loc[:, 'X1':])

# 使用标准化后的数据进行因子分析
fa = FactorAnalysis.load_data_samples(
    scale_cities,
    preproc_demean=True,
    preproc_scale=True
)
fa.extract_components()      #  提取因子
fa.find_comps_to_retain(method='top_n',num_keep=2)   # 保留2个因子
fa.rotate_components(method='varimax') #  最大方差因子旋转
fa_scores = fa.get_component_scores(scale_cities)    # 计算因子得分
# Equals to ```np.dot(scale_cities, fa_comps)```
loadings = pd.DataFrame(fa.comps["rot"])
show(loadings.round(4))
save_table(loadings.round(4), f"{PREFIX}_旋转因子载荷", index=True)
# %% [markdown]
# ### 连接因子得分与原始数据，根据业务理解为每个因子取名
# %%
# 将因子得分连接到原始数据集，并为每个因子命名
cities_factor_analysis = cities.join(
    pd.DataFrame(fa_scores, columns=['Gross', 'Avg']))
show(cities_factor_analysis.to_csv('cities_FA_score.csv', index=False))
save_table(cities_factor_analysis.round(4), f"{PREFIX}_因子得分", index=True)
# %% [markdown]
# ### 层次聚类
# %%
import scipy.cluster.hierarchy as sch
import matplotlib.pyplot as plt
from pylab import mpl

mpl.rcParams['font.sans-serif'] = ['SimHei'] # 指定默认字体
mpl.rcParams['axes.unicode_minus'] = False   # 解决保存图像是负号'-'显示为方块的问题

#  生成点与点之间的欧式距离矩阵
distMat = pdist(
    cities_factor_analysis[['Gross','Avg']],'euclidean')

#  ward法进行层次聚类
Z = sch.linkage(distMat, method='ward')

#  生成聚类树状图
fig, ax = plt.subplots(figsize=(6, 4))
P = sch.dendrogram(
    Z,
    ax=ax,                                           # 设置绘制的轴
    labels=cities_factor_analysis['AREA'].tolist(),  # 设置标签
    leaf_font_size=15,                               # 设置标签字体大小
    leaf_rotation=90                                 # 设置标签字体方向
)

plt.savefig('plot_dendrogram1.png')
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# ### 选择簇数量，查看簇中心
# %%
#  根据聚类树状图，将样本聚为2个簇
labels = sch.cut_tree(Z, n_clusters=2)
cities_factor_analysis['cluster'] = labels

#  获取每个簇的中心
cluster_center = cities_factor_analysis.loc[:, 'X1':'X9'].groupby(
    cities_factor_analysis['cluster']).mean().T
show(cluster_center)
save_table(cluster_center.round(4), f"{PREFIX}_簇中心", index=True)

cluster_members = cities_factor_analysis[["AREA", "Gross", "Avg", "cluster"]] \
    .sort_values("cluster")
show(cluster_members)
save_table(cluster_members.round(4), f"{PREFIX}_城市分簇", index=False)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
