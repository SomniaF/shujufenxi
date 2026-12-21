"""第8章 线性回归

一元与多元线性回归的建模流程：拟合、系数解释、预测与残差诊断。
源 notebook：线性回归.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch08_线性回归"
use_data("ch08_linear")
fig_n = 1


# %%
from IPython.core.interactiveshell import InteractiveShell
InteractiveShell.ast_node_interactivity = "all"
# %% [markdown]
# ## 读取变量
# %%
import numpy as np
import pandas as pd
# %%
#读取数据
data_raw = pd.read_excel('LR_practice.xlsx')
show(data_raw.head())
# %%
show(data_raw.tail())
# %%
show(data_raw.head(2))
# %%
#数据基本信息
show(data_raw.info())
# %% [markdown]
# ## 数据清洗
# %% [markdown]
# ### 删除无用变量
# %%
#变量'id','Acc','edad2'
show(data_raw.drop(['id','Acc','edad2'], axis=1, inplace=True))
# %%
show(data_raw.head(2))
# %% [markdown]
# ### 重复值
# %%
#删除重复值
show(data_raw.drop_duplicates(inplace=True))
# %% [markdown]
# ### 缺失值
# %%
#查看缺失情况
show(data_raw.isnull().mean())
# %%
show(data_raw.isnull().sum())
# %% [markdown]
# #### 填补缺失值
# %%
show(data_raw['avg_exp'].mean())
# %%
#avg_exp
data_raw['avg_exp'] = data_raw['avg_exp'].fillna(data_raw['avg_exp'].mean())
# %%
show(data_raw.isnull().mean())
# %% [markdown]
# #### 数据编码和缺失值
# %%
#方法1：gender
data_raw['gender'] = data_raw['gender'].map({'Male':1, 'Female':0})
# %%
show(data_raw.head(2))
# %%
#方法2：edu_class
show(data_raw['edu_class'].unique())
# %%
label = data_raw['edu_class'].unique().tolist()
show(label)
# %%
show(label.index('中学'))
# %%
#对原数据进行编码
data_raw['edu_class'] = data_raw['edu_class'].apply(lambda x: label.index(x))
# %%
show(data_raw.head())
# %%
show(data_raw['edu_class'].value_counts())
# %% [markdown]
# ### 异常值
# %% [markdown]
# #### 箱线图
# %%
import seaborn as sns
# %%
# dist_avg_income
sns.boxplot(data=data_raw['dist_avg_income'])
# %% [markdown]
# #### 3倍标准差
# %%
from scipy import stats
# %%
#标准化数据(Age)
z = stats.zscore(data_raw['Age'])
show(z)
# %%
show((z>3)|(z<-3))
# %%
#寻找异常数据的索引
show(z[(z>3)|(z<-3)])
# %%
#查看异常数据的值
show(data_raw['Age'].iloc[40])
# %% [markdown]
# 如何填补999这个异常的年龄数据呢？
# %%
show(data_raw['Age'].mean())
# %%
show(data_raw['Age'].drop(index=40).mean())
# %%
#将异常值使用除异常值之外的数据的均值进行填补
data_raw['Age'] = data_raw['Age'].astype(float)  # pandas 3 不允许把小数写进整型列
data_raw['Age'].iloc[40] = data_raw['Age'].drop(index=40).mean()
# %% [markdown]
# ### 哑变量转换
# %%
show(data_raw.head())
# %%
#edu_class
dummy = pd.get_dummies(data=data_raw['edu_class'], prefix='edu', drop_first=True)
show(dummy)
# %%
#合并到原数据
data = pd.concat([data_raw, dummy], axis=1)
show(data.head())
# %% [markdown]
# ## 相关分析
# %% [markdown]
# ### 相关系数
# %%
show(data.corr())
# %%
#分类变量
show(data.corr(method='kendall'))
# %% [markdown]
# ### 散点图
# %%
import matplotlib.pyplot as plt
# %%
# avg_exp和Income
plt.scatter(data['Income'], data['avg_exp'])
# %% [markdown]
# ## 回归分析
# %% [markdown]
# ### 回归模型
# %%
from statsmodels.formula.api import ols
# %%
show(data.columns)
# %%
show(data.head())
# %%
# model_1 = ols(LR1, data)
# model_1 = model_1.fit()
# %%
LR1 = 'avg_exp~gender+Age+ Income+ Ownrent+ Selfempl+dist_home_val+ dist_avg_income+edu_1+ edu_2+edu_3+ edu_4'
model_1 = ols(LR1, data).fit()
# %%
model_1.summary()
# %%
#常用接口
show(dir(model_1))
# %%
show(model_1.resid)
# %% [markdown]
# ### 模型调优
# %% [markdown]
# #### 共线性
# %%
show(data.head())
# %%
def vif(df, y_col):
    x_cols = list(df.columns)
    x_cols.remove(y_col)
    formula = y_col + '~' + '+'.join(x_cols)
    rsquared = ols(formula, df).fit().rsquared
    return 1. / (1. - rsquared)

exog = data[['gender','Age','Income','Ownrent','Selfempl','dist_home_val','dist_avg_income','edu_class']]

vif_rows = []
for y_col in exog.columns:
    v = vif(df=exog, y_col=y_col)
    print(y_col, '\t', v)
    vif_rows.append({"变量": y_col, "VIF": v})
show(pd.DataFrame(vif_rows).round(3))
save_table(pd.DataFrame(vif_rows).round(3), f"{PREFIX}_VIF")
# %%
#重新拟合模型
LR2 = 'avg_exp~gender+Age+ Income+ Ownrent+ Selfempl+dist_home_val+edu_1+ edu_2+edu_3+ edu_4'
model_2 = ols(LR2, data).fit()
model_2.summary()
# %% [markdown]
# #### 同方差
# %% [markdown]
# 残差图：
# - 一元回归：横坐标是X，纵坐标是残差
# - 多元回归：横坐标是Y的拟合值，纵坐标是残差
# %%
#残差图
plt.scatter(model_2.predict(data), model_2.resid)
# %% [markdown]
# #### 正态性
# %%
res = stats.probplot(model_2.resid, plot=plt)
# %%
data['ln_avg_exp'] = np.log(data['avg_exp'])
show(data.head())
# %%
#重新拟合模型
LR3 = 'ln_avg_exp~gender+Age+ Income+ Ownrent+ Selfempl+dist_home_val+edu_1+ edu_2+edu_3+ edu_4'
model_3 = ols(LR3, data).fit()
model_3.summary()
# %% [markdown]
# ![image.png](attachment:image.png)
# %%
res = stats.probplot(model_3.resid, plot=plt)
# %% [markdown]
# #### 高次项
# %%
data['Age_sq'] = data['Age']**2
show(data.head())
# %%
#年龄
LR4 = 'ln_avg_exp~gender+Age+ Income+ Ownrent+ Selfempl+dist_home_val+edu_1+ edu_2+edu_3+ edu_4 + Age_sq'
model_4 = ols(LR4, data).fit()
model_4.summary()
# %% [markdown]
# #### 交互项
# %%
data['Age_gender'] = data['Age']*data['gender']
show(data.head())
# %%
LR5 = 'ln_avg_exp~gender+Age+ Income+ Ownrent+ Selfempl+dist_home_val+edu_1+ edu_2+edu_3+ edu_4 + Age_sq+Age_gender'
model_5 = ols(LR5, data).fit()
model_5.summary()

# %% [markdown]
# 模型对比与最终模型系数
# %%
models = [model_1, model_2, model_3, model_4, model_5]
model_compare = pd.DataFrame({
    "模型": ["模型1 全变量", "模型2 去共线性", "模型3 对数因变量", "模型4 加二次项", "模型5 加交互项"],
    "调整R2": [m.rsquared_adj for m in models],
    "AIC": [m.aic for m in models],
    "F值": [m.fvalue for m in models],
    "F检验p值": [m.f_pvalue for m in models],
})
show(model_compare.round(4))
save_table(model_compare.round(4), f"{PREFIX}_模型对比")

final_coef = pd.DataFrame({
    "变量": model_5.params.index,
    "系数": model_5.params.values,
    "t值": model_5.tvalues.values,
    "p值": model_5.pvalues.values,
})
show(final_coef.round(4))
save_table(final_coef.round(4), f"{PREFIX}_最终模型系数")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
