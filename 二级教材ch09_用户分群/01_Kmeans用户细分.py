"""第9章 K-means 聚类与用户细分

对银行客户画像数据做 K-means 聚类，结合手肘法/轮廓系数选 K 并解读各客群特征。
源 notebook：Kmeans 的应用 - 用户细分.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch09_kmeans"
use_data("ch09_kmeans")
fig_n = 1


# %%
# 该银行交易行为数据有四个特征，分别表示去柜台服务、使用 Atm、刷 pos 机和信用卡的次数。
# 1、导入数据
import pandas as pd
model_data = pd.read_csv("profile_bank.csv")
data = model_data.loc[ :,'CNT_TBM':'CNT_CSC']
show(data.head())
# %%
# - 2、查看相关系数矩阵，判定做变量降维的必要性（非必须）
corr_matrix = data.corr(method='pearson')
#corr_matrix = corr_matrix.abs()
show(corr_matrix)
# %%
# - 3、做主成分之前，进行中心标准化
from sklearn import preprocessing
data = preprocessing.scale(data)
# %%
# - 4、使用 sklearn的主成分分析，用于判断保留主成分的数量
from sklearn.decomposition import PCA
pca=PCA(n_components=3)
newData=pca.fit(data)
print(pca.explained_variance_)
print(pca.explained_variance_ratio_)
# %%
# - 1、导入包，并对输入的数据进行主成分提取。为保险起见，data需要进行中心标准化
from fa_kit import FactorAnalysis
from fa_kit import plotting as fa_plotting
fa = FactorAnalysis.load_data_samples(data,preproc_demean=True,preproc_scale=True)
show(fa.extract_components())
# %%
# - 2、设定提取主成分的方式。默认为“broken_stick”方法，建议使用“top_n”法
show(fa.find_comps_to_retain(method='top_n',num_keep=3))
# %%
# - 3、通过最大方差法进行因子旋转
fa.rotate_components(method='varimax')
fa_plotting.graph_summary(fa)
# %%
# - 4、获取因子得分
show(pd.DataFrame(fa.comps["rot"]))
# %%
score=fa.get_component_scores(data)
score=pd.DataFrame(score)
# %%
fa_scores=score.rename(columns={0: "ATM_POS", 1: "TBM",2: "CSC"})
# %%
show(fa_scores.head())
# %% [markdown]
# - 识别异常
# %%
# - 1、查看变量的偏度
var = ["ATM_POS","TBM","CSC"]
skew_var = {}
for i in var:
    skew_var[i]=abs(fa_scores[i].skew())
skew=pd.Series(skew_var).sort_values(ascending=False)
show(skew)
# %%
# - 2、进行 k-means聚类
from sklearn.cluster import KMeans
kmeans = KMeans(n_clusters=3) #MiniBatchKMeans()分批处理
#kmeans = cluster.KMeans(n_clusters=3, init='random', n_init=1)
result=kmeans.fit(fa_scores)
#print(result)
# %%
# - 3、对分类结果进行解读
model_data_l=model_data.join(pd.DataFrame(result.
labels_))
model_data_l=model_data_l.rename(columns={0: "clustor"})
show(model_data_l.head())
# %%
import matplotlib
model_data_l.clustor.value_counts().plot(kind = "pie")
# %% [markdown]
# - 用户细分
# %%
# - 1、进行变量分布的正态转换
import numpy as np
from sklearn import preprocessing
# %%
quantile_transformer = preprocessing.QuantileTransformer(output_distribution='normal', random_state=0)
fa_scores_trans=quantile_transformer.fit_transform(fa_scores)
fa_scores_trans=pd.DataFrame(fa_scores_trans)
# %%
fa_scores_trans=fa_scores_trans.rename(columns={0: "ATM_POS", 1: "TBM", 2: "CSC"})
# %%
# 查看变量的偏度
var = ["ATM_POS","TBM","CSC"]
skew_var = {}
for i in var:
    skew_var[i]=abs(fa_scores_trans[i].skew())
skew=pd.Series(skew_var).sort_values(ascending=False)
show(skew)
# %%
# - 2、进行 k-means聚类
from sklearn.cluster import KMeans
kmeans = KMeans(n_clusters=3) #MiniBatchKMeans()分批处理
#kmeans = cluster.KMeans(n_clusters=3, init='random', n_init=1)
result=kmeans.fit(fa_scores_trans)
#print(result)
# %%
# - 3、对分类结果进行解读
model_data_l=model_data.join(pd.DataFrame(result.
labels_))
model_data_l=model_data_l.rename(columns={0: "clustor"})
show(model_data_l.head())
# %%
show(model_data_l.clustor.value_counts())
# %%
#聚类事后分析
from sklearn import tree
clf=tree.DecisionTreeClassifier(criterion='gini',max_depth=3, min_samples_split=100, min_samples_leaf=100,random_state=12345)
# 当前支持计算信息增益和 GINI
show(clf.fit(model_data, result.labels_))
# %%
# 用 sklearn 自带的 plot_tree 绘制决策树规则（原 notebook 用 pydotplus 调 GraphViz）
from sklearn.tree import plot_tree
fig, ax = plt.subplots(figsize=(13, 7))
plot_tree(clf, feature_names=list(model_data.columns), class_names=["0", "1", "2"], filled=True, ax=ax, fontsize=9)
save_fig(fig, f"{PREFIX}_决策树规则")

# %% [markdown]
# 客群规模、画像与决策树特征重要性
# %%
cluster_counts = model_data_l.clustor.value_counts().sort_index().rename("样本量").to_frame()
cluster_counts["占比"] = cluster_counts["样本量"] / len(model_data_l)
show(cluster_counts)
save_table(cluster_counts.round(4), f"{PREFIX}_客群规模", index=True)

cluster_profile = model_data_l.groupby("clustor")[list(model_data.columns)].mean()
show(cluster_profile.round(2))
save_table(cluster_profile.round(2), f"{PREFIX}_客群画像", index=True)

importance = pd.DataFrame({"变量": model_data.columns, "重要性": clf.feature_importances_}).sort_values(
    "重要性", ascending=False)
show(importance.round(4))
save_table(importance.round(4), f"{PREFIX}_决策树特征重要性")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
