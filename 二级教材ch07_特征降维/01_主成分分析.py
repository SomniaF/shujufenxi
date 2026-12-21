"""第7章 主成分分析

用 sklearn PCA 对城市与电信用户指标做降维，看累计方差贡献率与主成分载荷。
源 notebook：在 Python 中实现主成分分析.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch07_主成分"
use_data("ch07")
fig_n = 1


# %% [markdown]
# # 在 Python 中实现主成分分析.
# 一家电信运营商希望根据客户在几个主要业务上的使用情况，对客户进行分群
# 分析。
# %% [markdown]
# ![image.png](attachment:image.png)
# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
# %%
profile = pd.read_csv("profile_telecom.csv")
show(profile.head())
# %%
data = profile.loc[:,"cnt_call":]
show(data.corr(method = "pearson"))
# %%
from sklearn.preprocessing import scale
from sklearn.decomposition import PCA
data_scaled = scale(data)
pca = PCA(n_components = 2, whiten = True).fit(data_scaled)
show(pca.explained_variance_ratio_)
# %%
show(pca.components_)
# %%
show(pca.transform(data_scaled))

# %% [markdown]
# 方差贡献率、载荷矩阵与主成分得分
# %%
var_table = pd.DataFrame({
    "主成分": ["PC1", "PC2"],
    "方差贡献率": pca.explained_variance_ratio_,
    "累计贡献率": pca.explained_variance_ratio_.cumsum(),
})
show(var_table.round(4))
save_table(var_table.round(4), f"{PREFIX}_方差贡献率")

loadings = pd.DataFrame(pca.components_.T, index=data.columns, columns=["PC1", "PC2"])
show(loadings.round(3))
save_table(loadings.round(3), f"{PREFIX}_载荷矩阵", index=True)

scores = pd.DataFrame(pca.transform(data_scaled), columns=["PC1", "PC2"])
save_table(scores.round(4), f"{PREFIX}_主成分得分")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
