"""2.4.1 关联规则（银行产品交叉销售分析）

Apriori 算法挖掘银行产品的关联规则，计算支持度、置信度与提升度。
源 notebook：2.4.1.关联规则（银行产品交叉销售分析）.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch24_关联规则"
use_data("ch24")
fig_n = 1


# %% [markdown]
# ### Apriori
# %%
import pandas as pd

data = pd.read_csv('bank_prod_order.csv',encoding='utf-8-sig')
show(data.head())
# %%
baskets = data['PROD'].groupby(data['CSR_ID']).apply(list)
show(baskets.head())
# %%
import sys
sys.path.append('./myscript')
from apriori import arules

rules = arules(baskets, min_support=0.02)
show(rules.head())
# %% [markdown]
# 可以根据需要进行后续处理，例如按照confidence和lift过滤后，按support排序
# %%
conf = rules[(rules.confidence > 0.1) & (rules.lift > 1)]
show(conf.sort_values(by='support', ascending=False).head())
# %% [markdown]
# 如果有必要，我们也可以通过图形看一下规则在支持度、置信度和提升度上的分布情况
# %%
import matplotlib.pyplot as plt
# [notebook] %matplotlib inline

ax = plt.subplot()
ax.set_xlabel('lift')
conf.plot.scatter(x="lift", y="support",c="confidence",cmap='binary',
                  figsize=(6,4), ax=ax)

fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# ### FP_growth
# `pip install Orange3-Associate` first!
# [参考文档](https://orange3-associate.readthedocs.io/en/latest/scripting.html)
# %%
mapping = data['PROD'].drop_duplicates().to_dict()  # 生成{编号:产品}映射
inverse_mapping = {v:k for k, v in mapping.items()}     # 生成{产品:编号}映射

data['PROD'] = data['PROD'].replace(inverse_mapping)  # 将产品用编号替代
baskets = data['PROD'].groupby(data['CSR_ID']).apply(list)
show(baskets.head())
# %%
# 原 notebook 用 Orange3-Associate 的 FP-Growth；这里改用 mlxtend 的 fpgrowth（纯 Python，无需另装 Orange）
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import fpgrowth, association_rules

baskets_list = data['PROD'].groupby(data['CSR_ID']).apply(list).tolist()
te = TransactionEncoder()
onehot = pd.DataFrame(te.fit(baskets_list).transform(baskets_list), columns=te.columns_)
freq_items = fpgrowth(onehot, min_support=0.02, use_colnames=True)
rules_fp = association_rules(freq_items, metric='confidence', min_threshold=0.1)

result = rules_fp.copy()
to_names = lambda fsets: tuple(mapping[i] for i in sorted(fsets))
result['atecedent'] = result['antecedents'].map(to_names)
result['consequent'] = result['consequents'].map(to_names)
result = result[['atecedent', 'consequent', 'support', 'confidence', 'lift', 'leverage', 'conviction']]
show(result.head())
save_table(result, f"{PREFIX}_FP-Growth规则")
# %% [markdown]
# - atecedent (frozenset) – The LHS of the association rule.
# - consequent (frozenset) – The RHS of the association rule.
# - support (int) – Support as an absolute number of instances.
# - confidence (float) – The confidence percent, calculated as: total_support / lhs_rupport.
# - coverage (float) – Calculated as: lhs_support / n_examples
# - strength (float) – Calculated as: rhs_support / lhs_examples
# - lift (float) – Calculated as: n_examples * total_support / lhs_support / rhs_support
# - leverage (float) – Calculated as: (total_support * n_examples - lhs_support * rhs_support) / n_examples**2


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
