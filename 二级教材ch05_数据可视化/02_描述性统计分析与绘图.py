"""第5章 描述性统计分析与绘图

描述统计量（均值、中位数、分位数、方差、偏度、峰度）与分布图的配合使用。
源 notebook：第5章 描述性统计分析与绘图.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch05_描述统计"
use_data("ch05")
fig_n = 1


# %% [markdown]
# 3.1.3 连续变量的分布与集中趋势
# %%
import pandas as pd
data = pd.read_csv('sndHsPr.csv')
# %%
show(data.price.agg(['mean','median','std']))
# %%
show(data. price.quantile([0.25,0.5,0.75]))
# %%
show(data.price.hist(bins=20))
# %% [markdown]
# 3.1.4 连续变量的离散程度
# %%
show(data.price.max()-data.price.min())
# %%
show(data.price.var())
# %%
show(data.price.std())
# %% [markdown]
# 3.1.5 数据分布的对称与高矮
# %%
import numpy as np
# %%
normal = pd.Series(np.random.randn(1000),name='normal')
# %%
show(normal.skew())
# %%
show(normal.kurtosis())
# %%
show(data[['AREA','price']].corr("pearson"))
# %%
show(data[['AREA','price']].corr("spearman"))
# %%
show(data[['AREA','price']].corr("kendall"))

# %% [markdown]
# 汇总 price 的主要描述统计量
# %%
desc = pd.DataFrame({
    "统计量": ["均值", "中位数", "标准差", "最小值", "25%分位", "75%分位", "最大值", "偏度", "峰度"],
    "price": [data.price.mean(), data.price.median(), data.price.std(), data.price.min(),
              data.price.quantile(0.25), data.price.quantile(0.75), data.price.max(),
              data.price.skew(), data.price.kurtosis()],
})
show(desc.round(4))
save_table(desc.round(4), f"{PREFIX}_price统计量")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
