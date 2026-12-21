"""2.4 关联规则（mlxtend 上课版）

用 mlxtend 的 Apriori/association_rules 复现银行产品交叉销售的关联规则分析。
源 notebook：上课版-银行产品交叉销售分析-mlxtendApriori copy.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch24_mlxtend上课版"
use_data("ch24/mlxtend")
fig_n = 1


# %%
import pandas as pd
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules
# %%
file_path = 'bank_prod_order(1).csv'  # 教材原为作者本机绝对路径，改为同目录数据文件
data = pd.read_csv(file_path, encoding='utf-8-sig')
show(data.head())
# %%
grouped = data.groupby('CSR_ID')['PROD'].apply(list)
# %%
show(grouped)
# %%
te = TransactionEncoder()
te_ary = te.fit(grouped).transform(grouped)
df = pd.DataFrame(te_ary, columns=te.columns_)
show(df)
# %%
#函数
def encode_units(x):
    if x ==True:
        return 1
    else:
        return 0
# %%
df=df.map(encode_units)
show(df.head())
# %%
frequent_itemsets = apriori(df, min_support=0.01, use_colnames=True)
show(frequent_itemsets)
# %%
rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1)
show(rules)
# %%
#可以根据需要进行后续处理，如按照confidence和lift过滤后，按support排序
conf = rules[(rules.confidence > 0.1) & (rules.lift > 1)]
conf_sorted = conf.sort_values(by='support', ascending=False)
show(conf_sorted.head())
save_table(frequent_itemsets, f"{PREFIX}_频繁项集")
save_table(rules.sort_values("lift", ascending=False).head(50), f"{PREFIX}_关联规则Top50")
save_table(conf_sorted.head(50), f"{PREFIX}_筛选后规则Top50")
# %%
#如果有必要，也可以通过图形看一下规则在支持度，置信度和提升度上的分布情况
import matplotlib.pyplot as plt
# [notebook] %matplotlib inline

ax = plt.subplot()
ax.set_xlabel('lift')
conf.plot.scatter(x="lift", y="support",c="confidence",cmap='binary',
                  figsize=(6,4), ax=ax)

fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# ### 练习题1:开通“财务通”的客户应该推荐什么产品？
# %% [markdown]
# ### 练习题2:开通什么产品的客户应该推荐“好享贷”？


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
