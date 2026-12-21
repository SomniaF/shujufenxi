"""3.2 违规识别（孤立森林、局部异常因子）

无监督异常检测：Isolation Forest 与 LOF 在信用卡交易数据上识别异常交易。
源 notebook：3.2违规识别(IsolationForrest_LOF无监督).ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch32_异常识别"
use_data("ch32")
fig_n = 1


# %%
import pandas as pd
import numpy as np
pd.set_option("display.max_column", 8) # 设置最大显示列数

data = pd.read_csv(r'creditcard.csv')
show(data.head())
# %%
import matplotlib.pyplot as plt
# [notebook] %matplotlib inline

# 查看目标变量的分布
data['Class'].value_counts().plot(kind="bar", colormap="cool")
plt.title("Fraud class histogram", fontsize=12)
plt.xlabel("Class", fontsize=12)
plt.ylabel("Frequency", fontsize=12)
fig_n = show_all(PREFIX, fig_n)
# %%
show(data['Class'].value_counts())
# %%
# 计算自变量峰度并按峰度排序
train = data.loc[:, 'V1':'V28'].copy()
ax = train.kurtosis().sort_values().plot()
ax.set_xlabel("Features", fontsize=12)
ax.set_ylabel("Kurtosis", fontsize=12)
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# ### 孤立森林
# %% [markdown]
# 孤立森林会自动根据峰度对变量进行采样。
# 用ARI做评估标准
# %%
"""
1使用孤立森林识别异常值
"""
"""
主要的参数是contamination,一般情况下为坏样本比例的5-20倍
比如坏样本492,而我们要求的精确度不低于5%，则该参数为(425+67)*20/284807=0.0345
"""
from sklearn.ensemble import IsolationForest
from sklearn.metrics import adjusted_rand_score

rng = np.random.RandomState(42)

iso = IsolationForest(
    contamination=0.02,  # 异常点占比
    n_estimators=100,    # 子树数量
    max_samples=0.6,     # 每棵子树用到的样本量
    max_features=0.6,    # 建立子树时用到的属性数量
    random_state=rng,    # 便于复现结果而设置的随机种子
    n_jobs=-1
)
# 训练、预测
iso_outlier = iso.fit_predict(train)

def outlier_summary(name, labels):
    return {"方法": name,
            "ARI": adjusted_rand_score(data['Class'], labels),
            "识别为异常总数": int((labels == -1).sum()),
            "命中真实欺诈": int(((labels == -1) & (data['Class'].values == 1)).sum())}

# 评估
print("CrossTable: \n", pd.crosstab(data['Class'], iso_outlier))
print("ARI: ", adjusted_rand_score(data['Class'], iso_outlier))
outlier_results = [outlier_summary("孤立森林(默认参数)", iso_outlier)]
# %% [markdown]
# 交叉验证随机搜索参数
# %%
from sklearn.model_selection import RandomizedSearchCV
from scipy.stats import randint, uniform

n_iter = 10
param_distributions = {
    "contamination": uniform(0.015, 0.01),# 异常点占比
    "n_estimators": randint(80, 121),     # 子树数量
    "max_samples": uniform(0.5, 0.2),     # 建立子树的样本量
    "max_features": uniform(0.5, 0.2),    # 建立子树的属性数量
}
iso = IsolationForest(random_state=rng)
iso_cv = RandomizedSearchCV(
    estimator=iso,
    param_distributions=param_distributions,
    scoring='adjusted_rand_score',
    cv=3,
    n_iter=n_iter,
    n_jobs=-1
)

iso_cv.fit(train, data['Class'])  # 交叉验证需要输入`y_true`
print("Best_params: ", iso_cv.best_params_)
print("Best_score: ", iso_cv.best_score_)
# %%
best_iso = iso_cv.best_estimator_
best_iso_outlier = best_iso.predict(train)
print("CrossTable: \n", pd.crosstab(data['Class'], best_iso_outlier))
print("-" * 50)
print("ARI: ", adjusted_rand_score(data['Class'], best_iso_outlier))
outlier_results.append(outlier_summary("孤立森林(随机搜索调参)", best_iso_outlier))
# %% [markdown]
# 保存与读取
# %%
# import pickle as pickle

# #保存模型
# with open(r'M_IsolationForest.model', 'wb') as f:
#     pickle.dump(best_iso, f)


# #加载模型
# with open(r'M_IsolationForest.model', 'rb') as f:
#     clf_load = pickle.load(f)
# %% [markdown]
# ### Local Outlier Factor
# %%
from sklearn.neighbors import LocalOutlierFactor
from sklearn.metrics import adjusted_rand_score
import time

lof = LocalOutlierFactor(
    n_neighbors=500,     # k-距离中的k值
    contamination=0.02,  # 异常点占比
    novelty=True,       # 模型是否可用于predict
    n_jobs=-1           # 计算并行度
)
start = time.time()
lof.fit(train)
lof_outlier = lof.predict(train)
print(time.time() - start)
print("CrossTable: \n", pd.crosstab(data['Class'], lof_outlier))
print("ARI: ", adjusted_rand_score(data['Class'], lof_outlier))
outlier_results.append(outlier_summary("LOF(k=500)", lof_outlier))
# %% [markdown]
# 交叉验证随机参数搜索 （计算量大！！）
# %%
# from sklearn.neighbors import LocalOutlierFactor
# from sklearn.model_selection import RandomizedSearchCV
# from scipy.stats import randint, uniform
# from sklearn.metrics import adjusted_rand_score
# import time


# n_iter = 2
# param_distributions = {
#     "n_neighbors": randint(100, 500),
#     "contamination": uniform(0.02, 0.04),
# }
# lof = LocalOutlierFactor(algorithm="kd_tree", novelty=True)
# lof_cv = RandomizedSearchCV(
#     estimator=lof,
#     param_distributions=param_distributions,
#     scoring='adjusted_rand_score',
#     cv=3,
#     n_iter=n_iter,
#     n_jobs=-1,
# )

# start = time.time()
# lof_cv.fit(train, data['Class'])  # 交叉验证需要输入ground true

# print(time.time() - start)
# print("Best_params: ", lof_cv.best_params_)
# print("Best_score: ", lof_cv.best_score_)
# %%
# best_lof = lof_cv.best_estimator_
# best_lof_outlier = best_lof.predict(train)

# print("CrossTable: \n", pd.crosstab(data['Class'], best_lof_outlier))
# print("ARI: ", adjusted_rand_score(data['Class'], best_lof_outlier))




outlier_table = pd.DataFrame(outlier_results)
show(outlier_table)
save_table(outlier_table.round(4), f"{PREFIX}_异常识别对比", index=False)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
