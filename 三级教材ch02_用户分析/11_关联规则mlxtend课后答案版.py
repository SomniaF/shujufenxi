"""2.4 关联规则（mlxtend 课后答案版）

mlxtend 关联规则完整版：频繁项集、规则筛选与业务解读。
源 notebook：课后答案版-银行产品交叉销售分析-mlxtendApriori.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch24_mlxtend课后版"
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
# %%
show(rules)
# %%
# 确保 antecedents 和 consequents 是字符串类型
rules['antecedents'] = rules['antecedents'].astype(str)
rules['consequents'] = rules['consequents'].astype(str)

# 筛选 antecedents 和 consequents 包含 "财务通" 的规则
caiwutong_rules = rules[rules['antecedents'].str.contains('财务通') | rules['consequents'].str.contains('财务通')]

# 输出相关规则
print("与'财务通'相关的规则:")
print(caiwutong_rules)
save_table(caiwutong_rules, f"{PREFIX}_财务通相关规则")
# %%
show(caiwutong_rules)
# %% [markdown]
# ### 练习题2:开通什么产品的客户应该推荐“好享贷”？
# %%
# 筛选 antecedents 和 consequents 包含 "好享贷" 的规则
haoxiangdai_rules = rules[rules['consequents'].str.contains('好享贷')]

# 输出相关规则
print("与'好享贷'相关的规则:")
show(haoxiangdai_rules)
save_table(haoxiangdai_rules, f"{PREFIX}_好享贷相关规则")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
