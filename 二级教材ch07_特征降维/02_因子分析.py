"""第7章 因子分析

用因子分析提取潜在因子并旋转，给出因子载荷、方差贡献与因子得分。
源 notebook：在 Python 中实现因子分析.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch07_因子分析"
use_data("ch07")
fig_n = 1


# %% [markdown]
# # 主成分分析
# %% [markdown]
# ```
# X1	GDP
# X2	人均GDP
# X3	工业增加值
# X4	第三产业增加值
# X5	固定资产投资
# X6	基本建设投资
# X7	社会消费品零售总额
# X8	海关出口总额
# X9	地方财政收入
# ```
# %% [markdown]
# ## 导入数据
# %%
import pandas as pd
# %%
#1.导入数据
model_data = pd.read_csv("cities_10.csv",encoding='utf-8-sig')
show(model_data.head())
# %%
data = model_data.loc[ :,'X1':]
show(data.head())
# %% [markdown]
# ## 中心标准化
# %%
# 3.做主成分之前，进行中心标准化
from sklearn import preprocessing
data = preprocessing.scale(data)
# %%
show(data)
# %% [markdown]
# ## 计算各主成分解释的变异
# %%
# 4.使用sklearn的主成分分析，用于判断保留主成分的数量
from sklearn.decomposition import PCA
# %% [markdown]
# ```
# 说明：1、第一次的n_components参数应该设的大一点
# 说明：2、观察explained_variance_ratio_和explained_variance_的取值变化，建议explained_variance_ratio_累积大于0.85,explained_variance_需要保留的最后一个主成分大于0.8，
# ```
# %%
pca = PCA(n_components=9)
show(pca.fit(data))
# %%
print(pca.explained_variance_)#解释的方差（对于标准化数据来说，单个主成分解释的方差应该大于1）
print(pca.explained_variance_ratio_)
pca_var = pd.DataFrame({
    "主成分": [f"PC{i + 1}" for i in range(len(pca.explained_variance_ratio_))],
    "方差": pca.explained_variance_,
    "方差占比": pca.explained_variance_ratio_,
    "累计占比": pca.explained_variance_ratio_.cumsum(),
})
show(pca_var.round(4))
save_table(pca_var.round(4), f"{PREFIX}_主成分方差")
# %% [markdown]
# ## 选取主成分保留个数
# %%
pca = PCA(n_components=2).fit(data)
# %%
#特征值
show(pca.explained_variance_)
# %% [markdown]
# ## 计算主成分得分
# %% [markdown]
# # 因子分析
# %% [markdown]
# 安装fa_kit
# %% [markdown]
# ## 导入数据
# %%
# 1.因子分析的概念很多，作为刚入门的人，我们可以认为因子分析是主成分分析的延续
from fa_kit import FactorAnalysis
from fa_kit import plotting as fa_plotting
# %%
fa = FactorAnalysis.load_data_samples(
        data,     #标准化以后的数据
        preproc_demean=True,
        preproc_scale=True
        )
show(fa.extract_components())
# %% [markdown]
# ## 主成分法
# %%
# 2.设定提取主成分的方式。默认为“broken_stick”方法，建议使用“top_n”法
show(fa.find_comps_to_retain(method='top_n',num_keep=2))
# %% [markdown]
# ## 最大方差旋转法
# %%
# 3.通过最大方差法进行因子旋转
fa.rotate_components(method='varimax')
loadings = pd.DataFrame(fa.comps["rot"])
show(loadings)
save_table(loadings.round(4), f"{PREFIX}_旋转因子载荷", index=True)
# %% [markdown]
# ## 计算因子得分
# %%
# 4.获取因子得分
#以下是矩阵相乘的方式计算因子：因子=原始数据（n*k）*权重矩阵(k*num_keep)
# %%
import numpy as np
# %%
fas = pd.DataFrame(fa.comps["rot"])   #因子权重
data = pd.DataFrame(data)#注意data数据需要标准化
fa_score = pd.DataFrame(np.dot(data, fas))
# %%
show(data)
# %%
show(fas)
# %%
#因子得分
show(fa_score)
# %%
#因子命名
a=fa_score.rename(columns={0: "Gross", 1: "Avg"})
citi10_fa=model_data.join(a)
# %%
show(citi10_fa)
save_table(citi10_fa.round(4), f"{PREFIX}_城市因子得分", index=True)
# %%
from pylab import mpl
mpl.rcParams['font.sans-serif'] = ['SimHei'] # 指定默认字体
mpl.rcParams['axes.unicode_minus'] = False # 解决保存图像是负号'-'显示为方块的问题
# %%
import matplotlib.pyplot as plt
x=citi10_fa['Gross']
y=citi10_fa['Avg']
label=citi10_fa['AREA']
plt.scatter(x, y)
for a,b,l in zip(x,y,label):
    plt.text(a, b+0.1, '%s.' % l, ha='center', va= 'bottom',fontsize=14)

fig_n = show_all(PREFIX, fig_n)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
