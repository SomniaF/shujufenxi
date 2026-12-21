"""2.4.2 序列模式（银行产品交叉销售分析）

PrefixSpan/AprioriAll 挖掘客户购买产品的先后序列模式。
源 notebook：2.4.2.序列模式（银行产品交叉销售分析）.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch24_序列模式"
use_data("ch24")
fig_n = 1


# %% [markdown]
# ### AprioriAll
# %%
import pandas as pd

data = pd.read_csv('bank_prod_order.csv', encoding='utf-8-sig')

# 按照订单编号与用户编号分组汇总
baskets = data.groupby(['OrderNumber', 'CSR_ID'])['PROD'].apply(list)
show(baskets.head())
# %%
# 按照用户编号分组汇总
baskets = baskets.groupby(level=1).apply(list)
show(baskets.head())
# %%
import sys
sys.path.append('./myscript')  # aprioriAll.py放在'./myscript'文件夹下
from aprioriAll import aprioriAll

patterns = aprioriAll(baskets, min_support=0.1)
show(patterns.head())
save_table(patterns, f"{PREFIX}_AprioriAll模式")
# %% [markdown]
# ### prefixspan算法
# %%
import sys

sys.path.append('./myscript')  # prefixspan.py放在'./myscript'下

from prefixspan import SquencePattern, prefixSpan

patterns = prefixSpan(SquencePattern([], 1e4), baskets, threshold=100)
seq_rows = []
for pattern in patterns:
    print(pattern.squence, "-> support:", pattern.support)
    seq_rows.append({"sequence": " -> ".join(map(str, pattern.squence)),
                     "support": pattern.support})
seq_table = pd.DataFrame(seq_rows)
show(seq_table)
save_table(seq_table, f"{PREFIX}_PrefixSpan模式")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
