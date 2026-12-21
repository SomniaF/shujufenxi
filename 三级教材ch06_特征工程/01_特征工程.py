"""第6章 特征工程

电信账单数据的特征构造、编码、筛选与变换。
源 notebook：Feature-engineering.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch6_特征工程"
use_data("ch6")
fig_n = 1


# %% [markdown]
# # Preprocessing
# %%
# [notebook] %matplotlib inline

import pandas as pd

show(pd.set_option('display.max_columns', 10))
# %%
raw = pd.read_csv('telecom_bill.csv')
show(raw.head())
# %% [markdown]
# ### Wrong Value Processing
# %%
show(raw[raw.traffic >= 5000].head())
# %%
data = raw[raw.traffic < 5000].copy()
# %%
statesCount = data['ID'].groupby(data.state).count()
show(statesCount.head(10))
# %%
import matplotlib.pyplot as plt

plt.pie(statesCount.values, labels = statesCount.index,
        colors=('b','g','r','c','m','y','tan','w'), autopct='%1.1f%%')

# Equal aspect ratio ensures that pie is drawn as a circle.
plt.axis('equal')
fig_n = show_all(PREFIX, fig_n)
# %%
import numpy as np

new_state = data['state'].replace([2, 4], np.nan)
# %% [markdown]
# ### Outlier Processing
# %%
plt.boxplot(data.expenditure)
fig_n = show_all(PREFIX, fig_n)
# %%
tmp = data.expenditure.copy()

# Compute boundray.
mu = data.expenditure.mean()
sigma = data.expenditure.std()
lb = mu - 3 * sigma
hb = mu + 3 * sigma

# Outier processing
tmp[tmp < lb] = lb
tmp[tmp > hb] = hb

plt.boxplot(tmp)
fig_n = show_all(PREFIX, fig_n)
# %%
data.expenditure.hist(figsize=(8, 4), bins=40)
fig_n = show_all(PREFIX, fig_n)
# %%
data['log_expd'] = np.log1p(tmp)  # 等同于np.log(tmp + 1)
data.log_expd.hist(figsize=(8, 4), bins=20)
fig_n = show_all(PREFIX, fig_n)
# %%
from sklearn.preprocessing import FunctionTransformer

functionTF = FunctionTransformer(np.log1p)
log_data = functionTF.fit_transform(data[['call', 'traffic']])
data['log_call'] = log_data.iloc[:, 0]
data['log_traffic'] = log_data.iloc[:, 1]
show(data.head())
# %% [markdown]
# ### Missing Data Imputation
# %%
show(data.count())
# %%
show(data.isnull().sum())
# %%
show(data.dropna(thresh=1, subset=['state', 'IMEI']).count())
# %%
# 将所有缺失值补位 0，但不替换。不适用于一般情况
show(data.fillna(value=0, inplace=False).head())
# %%
top_state = data['state'].mode()[0]
data.fillna({"IMEI": 0, "state": top_state}, inplace=True)
show(data.count())
missing_table = pd.DataFrame({
    "字段": data.columns,
    "非空数量": data.count().values,
    "缺失数量": data.isna().sum().values,
})
show(missing_table)
save_table(missing_table, f"{PREFIX}_字段缺失汇总", index=False)
# %%
from sklearn.impute import SimpleImputer

imputer = SimpleImputer(missing_values=np.nan, strategy='most_frequent')
show(imputer.fit_transform(raw[['state', 'IMEI']]))
# %% [markdown]
# ### Binarization
# %%
from sklearn.preprocessing import Binarizer

binarizer = Binarizer(threshold=0, copy=True)
data['has_IMEI'] = binarizer.fit_transform(data[['IMEI',]])
show(data.head())
# %%
show(pd.cut(data['IMEI'], bins=[-float('inf'), 0, float('inf')],
       labels=False).head())
# %% [markdown]
# ### Discretization
# %% [markdown]
# 等宽离散
# %%
from datetime import datetime

dura_col = datetime(2015, 1, 1) - pd.to_datetime(data['join_time'])
data['duration'] = dura_col.map(lambda x: x.days / 30.)
# %%
equal_width = pd.cut(data['duration'], 5)
ew_table = data['churn'].groupby(equal_width).agg(['count', 'mean','sum'])
show(ew_table)
save_table(ew_table.round(4), f"{PREFIX}_等宽离散", index=True)
# %%
sample_labels, retbins = pd.cut(data['duration'], 5, labels=range(5),
                                retbins=True)
print(sample_labels[:5])
print(retbins)
# %% [markdown]
# 等分离散
# - 老版本的pandas的qcut方法有bug，现有修复
# %%
equal_depth = pd.qcut(data['duration'], 14)
discretization_dura = data['churn'].groupby(equal_depth).agg(
    ['count', 'mean','sum'])
show(discretization_dura.head())
save_table(discretization_dura.round(4), f"{PREFIX}_等深离散", index=True)
# %%
discretization_dura['mean'].plot(kind='bar')
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# 人工离散
# %%
bins = [-np.inf, 5, 12, 36, np.inf]

artificial_width = pd.cut(data['duration'], bins)
data['churn'].groupby(artificial_width).agg(['mean']).plot(kind='bar')
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# ### Dummy coding
# %%
dummies = pd.get_dummies(data.state, prefix='s')
show(data.join(dummies).head())
# %%
from sklearn.preprocessing import OneHotEncoder

show(OneHotEncoder().fit_transform(data[['state',]]).toarray())
# %% [markdown]
# ### Standardization
# %%
from sklearn.preprocessing import StandardScaler

consumptions = data.loc[:, 'log_expd':'log_traffic']
std_scaler = StandardScaler()
std_data = std_scaler.fit_transform(consumptions)
# %%
std_df = pd.DataFrame(
    std_data,
    columns=['s_expd','s_call','s_traffic'],
    index=data.index
)

data1 = data.join(std_df)
show(data1.head())
# %%
from sklearn.preprocessing import MinMaxScaler

range_scaler = MinMaxScaler()
show(range_scaler.fit_transform(consumptions)[:5])
# %% [markdown]
# ### Normalization
# %%
from sklearn.preprocessing import Normalizer

show(Normalizer().fit_transform(data1.iloc[:, -3:]))
# %% [markdown]
# # Feature Construction
# %%
# Duration has been constructed before
data1['unit_price'] = data1['expenditure'] / (data1['traffic'] + 1.)
data1['TAC'] = data1['IMEI'].map(lambda x: str(x)[:6])

show(data1.head())
# %% [markdown]
# # Feature Extraction
# %% [markdown]
# ### PCA
# %%
from sklearn.decomposition import PCA

pca = PCA(n_components=2, whiten=True)
show(pca.fit_transform(data1[['s_expd','s_call', 's_traffic']]))
# %%
pca_table = pd.DataFrame({
    "主成分": ["PC1", "PC2"],
    "方差": pca.explained_variance_,
    "方差贡献率": pca.explained_variance_ratio_,
    "累计贡献率": pca.explained_variance_ratio_.cumsum(),
})
show(pca_table.round(4))
save_table(pca_table.round(4), f"{PREFIX}_PCA方差", index=False)
# %%
show(pca.explained_variance_)
# %%
pca_loadings = pd.DataFrame(pca.components_, columns=['s_expd', 's_call', 's_traffic'],
                            index=['PC1', 'PC2'])
show(pca_loadings.round(4))
save_table(pca_loadings.round(4), f"{PREFIX}_PCA载荷", index=True)
# %%
# 手动构造一个伪测试集，并投影到训练集构造的主成分方向上
show(pca.transform(
    pd.DataFrame(
        data=[[-1, 0, 1], [1, 2, 3]],
        columns=['s_expd','s_call', 's_traffic'])
))
# %% [markdown]
# ### LDA
# %%
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

lda = LinearDiscriminantAnalysis()
show(lda.fit_transform(data1[['s_expd', 's_call', 's_traffic']], data1.churn))
# %%
show(lda.coef_)
# %%
# 对人工造的测试集进行特征转换（投影）
show(lda.transform(
    pd.DataFrame(
        [[-1, 0, 1],[1, 2, 3]],
        columns=['s_expd', 's_call', 's_traffic']
    )
))
# %%
# 线性判别分析可以直接作为分类器模型
prediction = lda.predict(data1[['s_expd','s_call','s_traffic']])
result = prediction == data1.churn
show(result.mean())
lda_eval = pd.DataFrame({"指标": ["LDA训练集准确率"], "取值": [round(result.mean(), 4)]})
show(lda_eval)
save_table(lda_eval, f"{PREFIX}_LDA准确率", index=False)
# %% [markdown]
# # Feature Selection
# %% [markdown]
# ### Filter
# %% [markdown]
# 方差过滤
# %%
from sklearn.feature_selection import VarianceThreshold

var_th = VarianceThreshold(threshold=0.09)
show(var_th.fit_transform(data1[['vip', 'has_IMEI']]))
# %%
# 各个变量的方差
show(var_th.variances_)
# %% [markdown]
# 卡方检验
# %%
# 将待选特征与目标变量按照类型进行划分
x_categorical = data1[['vip', 'state', 'has_IMEI']]
x_continuous = data1[['s_expd', 's_call', 's_traffic', 'duration']]
y_categorical = data1['churn']
y_continuous = data1['s_expd']
# %%
from sklearn.feature_selection import chi2

# 两个离散变量的相关性可以使用卡方检验
chi2_stats, chi2_p = chi2(x_categorical, y_categorical)
chi2_table = pd.DataFrame({"特征": x_categorical.columns,
                           "卡方统计量": chi2_stats, "p值": chi2_p})
show(chi2_table.round(4))
save_table(chi2_table.round(4), f"{PREFIX}_卡方检验", index=False)
# %%
from sklearn.feature_selection import SelectKBest

# 通过卡方检验保留与目标变量最相关的两个变量
selector = SelectKBest(chi2, k=2).fit(x_categorical, y_categorical)
show(selector.transform(x_categorical))
# %%
# 查看被筛选掉的变量

show(selector.get_support())
# %% [markdown]
# ANOVA
# %%
from sklearn.feature_selection import f_classif

# ANOVA用于判断连续变量和离散变量的相关程度
f_stats, f_p = f_classif(x_continuous, y_categorical)
f_table = pd.DataFrame({"特征": x_continuous.columns,
                        "F统计量": f_stats, "p值": f_p})
show(f_table.round(4))
save_table(f_table.round(4), f"{PREFIX}_ANOVA检验", index=False)
# %%
# 强行保留与目标变量最相关的两个连续变量
f_classif_selector = SelectKBest(f_classif, k=2)
print(f_classif_selector.fit_transform(x_continuous, y_categorical))
# f_classif_selector.get_support()  # 输出被筛选掉的变量
# %%
show(f_classif_selector.get_support())
# %% [markdown]
# 相关系数
# %%
from sklearn.feature_selection import f_regression

# 相关系数用于分析连续变量之间的相关性
r_stats, r_p = f_regression(x_continuous, y_continuous)
r_table = pd.DataFrame({"特征": x_continuous.columns,
                        "F统计量": r_stats, "p值": r_p})
show(r_table.round(4))
save_table(r_table.round(4), f"{PREFIX}_相关检验", index=False)
# %%
# 保留与消费金额最相关的两个变量
f_regression_selector = SelectKBest(f_regression, k=2)
print(f_regression_selector.fit_transform(x_continuous, y_continuous))
# %%
# 查看被筛选掉的变量
show(f_regression_selector.get_support())
# %% [markdown]
# ### Wrapper
# %%
from sklearn.feature_selection import RFE
from sklearn.linear_model import LogisticRegression

# RFE是Recursive Feature Elimination（递归特征消除）的缩写
rfe = RFE(estimator=LogisticRegression(), n_features_to_select=2) # 保留两个特征
show(rfe.fit_transform(x_continuous, y_categorical))
# %%
show(rfe.get_support())
# %% [markdown]
# ### Embedded
# %%
from sklearn.ensemble import RandomForestClassifier

# 很多模型天然具有生成变量重要性的能力，例如随机森林
rfc = RandomForestClassifier()
rfc.fit(x_continuous, y_categorical)

rf_importance = pd.DataFrame({
    "特征": x_continuous.columns,
    "重要性": rfc.feature_importances_,
}).sort_values("重要性", ascending=False)
show(rf_importance.round(4))
save_table(rf_importance.round(4), f"{PREFIX}_随机森林特征重要性", index=False)
# %%
from sklearn.feature_selection import SelectFromModel
from sklearn.ensemble import GradientBoostingClassifier

# GBDT模型也具有生成变量重要性的能力
gbdt_selector = SelectFromModel(GradientBoostingClassifier(),
                                threshold='mean')
show(gbdt_selector.fit_transform(x_continuous, y_categorical))
# %%
show(gbdt_selector.get_support())


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
