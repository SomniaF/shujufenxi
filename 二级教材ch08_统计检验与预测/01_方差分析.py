"""第8章 假设检验与方差分析

单因素方差分析检验不同组别的均值差异，并用 statsmodels 输出方差分析表。
源 notebook：方差分析.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch08_方差分析"
use_data("ch08_anova")
fig_n = 1


# %% [markdown]
# # 单因素方差分析
# %%
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm
import pandas as pd
# %%
data = pd.read_csv('creditcard_exp.csv')
df = data[['avg_exp','edu_class','gender']].dropna(how='any',axis=0)
df['edu_class'] = df['edu_class'].astype('str')
df['gender'] = df['gender'].astype('str')
# %%
df['avg_exp'] = df['avg_exp'].apply(lambda x: 0 if x==' ' else x)
df['avg_exp'] = df['avg_exp'].astype('float')
# %%
formula = f'avg_exp ~ C(edu_class) + C(gender)'
anova = ols(formula=formula, data=df).fit()
anova_results = anova.summary()
print(anova_results)
anova_single = anova
single_coef = pd.DataFrame({
    "参数": anova.params.index, "系数": anova.params.values,
    "标准误": anova.bse.values, "t值": anova.tvalues.values, "p值": anova.pvalues.values,
})
save_table(single_coef.round(4), f"{PREFIX}_单因素模型系数")
# %% [markdown]
# # 多因素方差分析
# %%
data = pd.read_csv('creditcard_exp.csv')
df = data[['avg_exp','edu_class','gender']].dropna(how='any',axis=0)
df['edu_class'] = df['edu_class'].astype('str')
df['gender'] = df['gender'].astype('str')
df['avg_exp'] = df['avg_exp'].apply(lambda x: 0 if x==' ' else x)
df['avg_exp'] = df['avg_exp'].astype('float')
# %%
formula = f'avg_exp ~ C(edu_class) + C(gender) + C(edu_class)*C(gender)'

anova = ols(formula=formula, data=df).fit()
anova_results = anova.summary()
print(anova_results)

multi_coef = pd.DataFrame({
    "参数": anova.params.index, "系数": anova.params.values,
    "标准误": anova.bse.values, "t值": anova.tvalues.values, "p值": anova.pvalues.values,
})
save_table(multi_coef.round(4), f"{PREFIX}_多因素模型系数")
anova_fit = pd.DataFrame({
    "模型": ["单因素", "多因素（含交互项）"],
    "R2": [anova_single.rsquared, anova.rsquared],
    "调整R2": [anova_single.rsquared_adj, anova.rsquared_adj],
    "F值": [anova_single.fvalue, anova.fvalue],
    "F检验p值": [anova_single.f_pvalue, anova.f_pvalue],
})
show(anova_fit.round(4))
save_table(anova_fit.round(4), f"{PREFIX}_模型拟合对比")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
