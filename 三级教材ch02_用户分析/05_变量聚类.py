"""2.3.3 变量聚类

对变量（指标）做系统聚类，把高度相关的指标归为一类，为后续降维与建模提供依据。
源 notebook：2.3.3变量聚类.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch23_变量聚类"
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
# %%
import sys
sys.path.append("./myscript")

import pandas as pd
from varSelec import var_select

# 读取数据
model_data = pd.read_csv("cities_10.csv", encoding='utf-8-sig')
model_data.head()
data = model_data.loc[ :,'X1':]

# 变量聚类，并选择保留k个变量
selected_data = var_select(data, k=2)
show(selected_data)

save_table(selected_data.round(4) if hasattr(selected_data, "round") else pd.DataFrame(selected_data),
           f"{PREFIX}_保留变量", index=True)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
