"""第6章 数据预处理

缺失值、异常值处理与 WOE 编码，数据为电信营销活动原始明细。
源 notebook：数据预处理.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch06_数据预处理"
use_data("ch06b")
fig_n = 1


# %%
import pandas as pd
import os
import numpy as np
# 导入数据
camp = pd.read_csv(r"teleco_camp_orig.csv")
# 脏数据或数据不正确
import matplotlib.pyplot as plt
plt.hist(camp["AvgIncome"],bins=20)#,normed=True)#查看分布情况
# %%
show(camp["AvgIncome"].describe(include="all"))
# %%
show(camp["AvgHomeValue"].describe(include="all"))
# %%
#这里的 0值应该是缺失值，处理 0值。
camp["AvgIncome"]=camp["AvgIncome"].replace({0:np.nan})
# %%
#像这种外部获取的数据要比较小心，经常出现意义不清晰或这错误值。AvgHomeValue也有这种情况
plt.hist(camp["AvgIncome"],bins=20,range=(camp.AvgIncome.min(),camp.AvgIncome.max()))
#由于数据中存在缺失值 ,需要指定绘图的值域
# %%
show(camp["AvgHomeValue"].describe(include="all"))

# %% [markdown]
# 清洗后的字段质量汇总
# %%
quality = pd.DataFrame({
    "指标": ["有效样本量", "缺失数", "均值", "中位数", "最小值", "最大值"],
    "AvgIncome": [camp["AvgIncome"].count(), int(camp["AvgIncome"].isna().sum()),
                  camp["AvgIncome"].mean(), camp["AvgIncome"].median(),
                  camp["AvgIncome"].min(), camp["AvgIncome"].max()],
    "AvgHomeValue": [camp["AvgHomeValue"].count(), int(camp["AvgHomeValue"].isna().sum()),
                     camp["AvgHomeValue"].mean(), camp["AvgHomeValue"].median(),
                     camp["AvgHomeValue"].min(), camp["AvgHomeValue"].max()],
})
show(quality.round(2))
save_table(quality.round(2), f"{PREFIX}_字段质量汇总")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
