"""2.3.5 K-means 聚类用户细分

银行客户数据清洗、标准化后用 K-means 做用户细分，并输出各客群的画像特征。
源 notebook：2.3.5Kmeans聚类用户细分.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch23_kmeans"
use_data("ch23")
fig_n = 1


# %% [markdown]
# |字段|含义|类型|
# |:--:|:--:|:--:|
# |age |年龄|连续|
# |marital |婚姻状态估计|连续|
# |risk_score |个人风险偏好评分|连续|
# |auto_member |是否参加车友会|连续|
# |computer_owner |是否有电脑|二分类|
# |HH_adults_num |家庭成年人数量|连续|
# |HH_dieting |注重饮食|连续|
# |HH_grandparent|是否有祖父母|连续|
# |HH_has_children |是否有孩子|二分类|
# |HH_head_age|家长年龄|连续|
# |home_value |房屋价值|连续|
# |interested_gambling |博彩兴趣|二分类|
# …（后续说明见原 notebook）
# %% [markdown]
# 1、数据集中的变量较多，如果全部进入模型会导致模型解释困难。因此，一方面我们对于有相关性的变量进行降维，减少变量数目；另一方面，基于业务理解，我们预先将变量进行分组，使得同一组的变量能尽量解释业务的一个方面。比如本例中将变量分成两组，分别是家庭基本情况和用户爱好，通过对每组变量分…
# 2、本例中数据类型复杂，包含了连续变量、无序分类和有序分类变量。由于K-means仅用于连续型变量聚类，因此需要对变量进行预处理。对于有序分类变量，如果分类水平较多可以视作连续变量处理，否则视作无序分类变量一样处理，再进入模型；无序分类变量数目较少时，可以使用其哑变量编码进入模型…
# 3、离散变量如HH_has_children一般不参与聚类，因为其本身就可以视作是簇的标签；如果为了后期解释模型时简化处理，在离散变量不多的情况之下，也可以做哑变量变换后进入模型。
# %% [markdown]
# ## 读取数据
# %%
# [notebook] %matplotlib inline
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
pd.set_option("display.max_columns",7)  # 为方便截图设置最大显示列数为7

customer = pd.read_csv('data_clust.csv',skipinitialspace=True)
show(customer.describe(include='all'))
# %%
show(customer.head())
# %% [markdown]
# ## 数据预处理
# %% [markdown]
# #### 填补缺失值
# 有缺失情况的变量皆为分类变量，且缺失比例并不高，因此用众数进行填补
# %%
for col in customer.columns:
    if customer[col].hasnans:
        print(col)
# %%
fill_cols = ['interested_travel', 'computer_owner', 'HH_adults_num']
fill_values = {col: customer[col].mode()[0] for col in fill_cols}

customer = customer.fillna(fill_values)
# %% [markdown]
# #### 修正错误值
# HH_has_children的分类水平以字符形式表示，需要转换为整型，同时其中的缺失值应当表示没有小孩，因此替换为0
# 阅读爱好interested_reading中包含错误值“.”，将其以0进行替换，代表该用户对阅读没有兴趣。
# %%
show(customer['interested_reading'].value_counts(dropna=False))
# %%
customer['HH_has_children'] = customer['HH_has_children']\
    .replace({'N':0, 'Y':1, np.nan:0})

customer['interested_reading'] = customer['interested_reading']\
    .replace({'.':'0'}).astype('int')
# %% [markdown]
# #### 对离散型变量进行处理
# %% [markdown]
# - 使用k-means聚类，一般不分析离散变量，但可以根据业务理解，将离散型变量进行变换
# %% [markdown]
# 分析离散变量的相关性
# %%
from itertools import combinations
from scipy import stats

_cols = [
    'interested_travel',
    'computer_owner',
    'marital',
    'interested_golf',
    'interested_gambling',
    'HH_has_children',
    'interested_reading'
]

sample = customer[_cols].sample(3000, random_state=12345)

for colA, colB in combinations(_cols, 2):
    crosstab = pd.crosstab(sample[colA], sample[colB])
    pval = stats.chi2_contingency(crosstab)[1]
    if pval > 0.05:
        print('p-value = %0.3f between "%s" and "%s"' %(pval, colA, colB))
# %% [markdown]
# 对于用户爱好，可以将旅行、电脑、高尔夫、博彩、阅读这几个分类型变量综合成一个爱好广度指标，其代表了用户休闲娱乐爱好，而连续型的interested_sport、HH_dieting属于健康类爱好，auto_member属于奢侈型爱好，因此，可以从多个角度来分析用户的爱好。
# %% [markdown]
# - 先对interested_reading进行二值化
# %%
from sklearn.preprocessing import Binarizer

# 二值化
binarizer = Binarizer(threshold=1.5)
customer['interested_reading'] = binarizer.fit_transform(
    customer[['interested_reading']])
# %% [markdown]
# - 生成二分类偏好填充率
# %%
# 生成偏好填充率
interest =[
    'interested_travel',
    'computer_owner',
    'interested_golf',
    'interested_gambling',
    'interested_reading'
]
n_ = len(interest)

customer = customer.drop(interest, axis=1)\
               .assign(interest=customer[interest].sum(axis=1) / n_)

show(customer.head())
# %% [markdown]
# #### 正态化、标准化
# %% [markdown]
# - 对不同类型变量执行不同处理，连续变量、有序分类变量及无序分类变量在处理上均有不同，因此先按类型对变量分组，不同组采用不同的处理策略
# - 如果一个连续变量的可能取值很少，如marital（10个水平）、interest（5个水平）、HH_adults_num（8个水平）等，当将其作为普通连续变量一样进行分布转换，可能生成一些离群值（例如对marital使用scikit-learn进行正态转换，会发现1和10对应…
# %%
# 所有变量划分为连续、有序分类和离散，以便后续处理
continuous_cols = ['age', 'home_value', 'risk_score', 'interested_sport',
                   'HH_dieting', 'auto_member', 'HH_grandparent',
                   'HH_head_age', 'loan_ratio']

categorical_cols = ['marital', 'interest', 'HH_adults_num']

discreate_cols = ['HH_has_children']
# %% [markdown]
# 为了聚类后的簇大小能比较接近，对于偏态严重的连续变量应转换其分布，令其接近正态分布或均匀分布
# %% [markdown]
# - 对连续变量正态化
# %%
customer[continuous_cols].hist(bins=25, figsize=[8, 8])
fig_n = show_all(PREFIX, fig_n)
# %%
from sklearn.preprocessing import QuantileTransformer

qt = QuantileTransformer(n_quantiles=100, output_distribution='normal')
qt_data = qt.fit_transform(customer[continuous_cols])

pd.DataFrame(qt_data, columns=continuous_cols).hist(bins=25, figsize=[8, 8])
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# - 对有多个水平的有序分类变量进行标准化
# 如前所述，尽管HH_adults_num、marital和interest属于连续变量，但都仅有不到10个水平，因此与有序分类变量一样，仅做标准化
# %%
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
scale_data = scaler.fit_transform(customer[categorical_cols])
# %% [markdown]
# 对二分类变量不做处理，合并各类型的变量
# %%
data = np.hstack([qt_data, scale_data,
                  customer[discreate_cols].to_numpy(dtype=float)])
data = pd.DataFrame(
    data, columns=continuous_cols + categorical_cols + discreate_cols)
# %%
show(data.head())
# %% [markdown]
# ### 维度分析
# %% [markdown]
# #### 根据业务需求，将变量从两个大的维度进行考虑
# - 其一为用户家庭属性（包括家庭基本情况及财务情况），其二为用户个人偏好情况（包括对运动、节食等的兴趣程度）
# %%
household = ['age', 'marital', 'HH_adults_num', 'home_value',
             'risk_score', 'HH_grandparent', 'HH_head_age', 'loan_ratio']
hobby = ['HH_dieting', 'auto_member','interest', 'interested_sport']
#  'HH_has_children' 暂不进入模型
# %%
show(data[hobby].corr())
# %%
show(data[household].to_numpy())
# %% [markdown]
# 分别对两个维度进行因子分析，由于scikit-learn中的因子分析并不提供因子旋转，因此我们使用另外的因子分析包，例如fa-kit，这需要事先使用pip install fa-kit进行安装，参考https://github.com/bmcmenamin/fa_kit 。安装完…
# 先使用主成分分析确定保留多少个主成分合适：
# %%
from sklearn.decomposition import PCA

pca_hh = PCA().fit(data[household])
show(pca_hh.explained_variance_ratio_.cumsum())
# %% [markdown]
# 保留4个主成分是适当的
# %%
from fa_kit import FactorAnalysis
from fa_kit import plotting as fa_plotting
fa_hh = FactorAnalysis.load_data_samples(
    data[household].to_numpy(),
    preproc_demean=True,
    preproc_scale=True
)
show(fa_hh.extract_components())
# %% [markdown]
# 设定提取主成分的方式。默认为“broken_stick”方法，建议使用“top_n”法
# %%
show(fa_hh.find_comps_to_retain(method='top_n',num_keep=4))
# %% [markdown]
# 通过最大方差法进行因子旋转
# %%
fa_hh.rotate_components(method='varimax')
fa_plotting.graph_summary(fa_hh)
# %% [markdown]
# 各个因子：
# %%
print(pd.DataFrame(fa_hh.comps['rot'], index=household))
# %% [markdown]
# 可以看到：
# - 第一个因子在age、HH_grandparent、HH_head_age上的权重显著较高，从业务上理解，这三个变量的综合可以认为是用户所处的生命周期；
# - 第二个因子在home_value、loan_ratio上的权重显著较高，这个因子主要表示了用户财务状况；
# - 第三个因子在marital、HH_adults_num上的权重显著较高，该因子代表了家庭的人口规模；
# - 第四个因子仅在risk_score上的权重较高，因此该因子代表的就是用户的风险
# %% [markdown]
# 计算因子得分：
# %%
data_hh = pd.DataFrame(
    np.dot(data[household], fa_hh.comps['rot']),
    columns=['life_circle','finance', 'HH_size', 'risk']
)
# %% [markdown]
# 同理，对用户的偏好属性进行因子分析（保留3个因子）：
# %%
fa_hb = FactorAnalysis.load_data_samples(
    data[hobby].to_numpy(),
    preproc_demean=True,
    preproc_scale=True
)

fa_hb.extract_components()

fa_hb.find_comps_to_retain(method='top_n', num_keep=3)
fa_hb.rotate_components(method='varimax')
print(pd.DataFrame(fa_hb.comps['rot'], index=hobby))
# %% [markdown]
# - 第一个因子在auto_member和interested_sport上的权重较高，是对用户运动偏好的度量
# - 第二个因子在HH_dieting和interested_sport上的权重较高，是对用户健康生活方式的度量
# - 第三个因子仅在interest上的权重较高，是对用户休闲娱乐偏好的度量
# %% [markdown]
# 计算因子得分
# %%
data_hb = pd.DataFrame(
    np.dot(data[hobby], fa_hb.comps['rot']),
    columns=['sports', 'health', 'leisure']
)
# %% [markdown]
# ### 选择K-means聚类中的K值
# %%
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

def cluster_plot(data, k_range=range(2, 12), n_init=5, sample_size=2000,
                 figsize=[9, 2], tag="hh"):
    scores = []  #  用来保存模型效果的评分
    models = {}  #  用字典来保存模型

    #  遍历选择的所有k
    for k in k_range:
        kmeans = KMeans(n_clusters=k, n_init=n_init)
        kmeans.fit(data)  # 训练
        models[k] = kmeans
        sil = silhouette_score(data, kmeans.labels_,
                               sample_size=sample_size)  # 轮廓系数
        scores.append([k, kmeans.inertia_, sil])  # inertia_即SSD

    scores_df = pd.DataFrame(scores, columns=['k','sum_square_dist', 'sil'])
    save_table(scores_df.round(4), f"{PREFIX}_k值评估_{tag}", index=False)
    #  绘制簇内离差平方和
    plt.figure(figsize=figsize)
    plt.subplot(121, ylabel='SSD')
    plt.plot(scores_df.k, scores_df.sum_square_dist)
    #  绘制轮廓系数
    plt.subplot(122, ylabel='silhouette_score')
    plt.plot(scores_df.k, scores_df.sil)
    globals()["fig_n"] = show_all(PREFIX, fig_n)

    return models  # 返回不同k值对应的模型
# %%
# 对因子得分进行标准化
hh_scaler = StandardScaler()
scale_data_hh = hh_scaler.fit_transform(data_hh)
hb_scaler = StandardScaler()
scale_data_hb = hb_scaler.fit_transform(data_hb)

# 绘制ssd、轮廓系数
models_hh = cluster_plot(scale_data_hh, tag="household")
print("-" * 80)
models_hb = cluster_plot(scale_data_hb, tag="hobby")
# %% [markdown]
# #### 选择适当K值分别进行聚类，并将相应标签连接至原始数据集
# %%
hh_labels = pd.DataFrame(models_hh[3].labels_, columns=['hh'])
hb_labels = pd.DataFrame(models_hb[2].labels_, columns=['hb'])
clusters = customer.join(hh_labels).join(hb_labels)
show(clusters.head())
hh_counts = clusters['hh'].value_counts().sort_index().rename('人数').to_frame()
hh_counts['占比'] = hh_counts['人数'] / len(clusters)
show(hh_counts)
save_table(hh_counts.round(4), f"{PREFIX}_家庭维度簇规模", index=True)
hb_counts = clusters['hb'].value_counts().sort_index().rename('人数').to_frame()
hb_counts['占比'] = hb_counts['人数'] / len(clusters)
show(hb_counts)
save_table(hb_counts.round(4), f"{PREFIX}_偏好维度簇规模", index=True)
# %% [markdown]
# #### 对各个簇的特征进行描述——使用原始数据
# %%
from sklearn.tree import DecisionTreeClassifier
import sklearn.tree as tree
from sklearn.tree import plot_tree

# 建立决策树
tree_hh = DecisionTreeClassifier()
tree_hb = DecisionTreeClassifier()
tree_hh.fit(clusters[household], clusters['hh'])
tree_hb.fit(clusters[hobby], clusters['hb'])


# 对household的聚类标签绘制决策树（原 notebook 用 pydotplus 调 GraphViz，这里改用 sklearn.tree.plot_tree）
fig, ax = plt.subplots(figsize=(14, 7))
plot_tree(tree_hh, feature_names=list(household), class_names=True, max_depth=2, filled=True, ax=ax, fontsize=9)
save_fig(fig, f"{PREFIX}_决策树_household")
# %% [markdown]
# 有多个属性可用于分析用户的特征，使用决策树会计算属性对于类别的重要性，因此可用于发现其中较突出的属性（特征）
# - 标签hh=0用户的突出特征是已婚低风险
# - 标签hh=1用户的突出特征是未婚低风险
# - 标签hh=2的用户的突出特征是高风险
# %%
fig, ax = plt.subplots(figsize=(14, 7))
plot_tree(tree_hb, feature_names=list(hobby), class_names=True, max_depth=2, filled=True, ax=ax, fontsize=9)
save_fig(fig, f"{PREFIX}_决策树_hobby")
imp_hh = pd.DataFrame({"特征": list(household), "重要性": tree_hh.feature_importances_}).sort_values("重要性", ascending=False)
imp_hb = pd.DataFrame({"特征": list(hobby), "重要性": tree_hb.feature_importances_}).sort_values("重要性", ascending=False)
show(imp_hh.round(4))
save_table(imp_hh.round(4), f"{PREFIX}_household特征重要性", index=False)
show(imp_hb.round(4))
save_table(imp_hb.round(4), f"{PREFIX}_hobby特征重要性", index=False)
# %% [markdown]
# - 标签hb=0的用户的突出特征是兴趣度低、不好运动
# - 标签hb=1用户的突出特征是喜欢运动及汽车俱乐部活动
# %% [markdown]
# #### 可以进行多维汇总分析
# %%
show(clusters)
# %%
cluster_pt = pd.pivot_table(clusters, index='hh', columns='hb',
                            aggfunc='mean').T
cluster_pt_out = cluster_pt.swaplevel('hb', 0).sort_index(level=0)
show(cluster_pt_out)
save_table(cluster_pt_out.round(4), f"{PREFIX}_分群画像", index=True)
# %% [markdown]
# - 重点用户群例（如果不设定kmean的randomstate 则每次执行结果可能不同，因为簇标签无顺序）:
# | 客户群（簇） | 特征                                                 | 产品侧重           |
# | ------------| ------------------------------------------------------------------------  | ---------------------- |
# | hh=0, hb=0  | 年轻、家庭成员数少，有较高的还贷压力与较低的风险，不喜欢运动、休闲等活动  | 消费金融           |
# | hh=0, hb=1  | 年轻的已婚有子中产阶层，偏爱汽车俱乐部                         | 子女保障、健康保险 |
# | hh=1, hb=0  | 年轻未婚低风险高贷款率，廉价房产，无特别爱好                     | 性价比、分期付款 |
# | hh=1, hb=1  | 中龄未婚，有赡养压力和还贷压力，廉价房产，爱好广                   | 养老保障、个性化 |
# | hh=2, hb=0  | 高房产价值和较低贷款率的年轻已婚有子人群                        | 高端高值           |
# | hh=2, hb=1  | 已婚、高房产价值、低贷款比率，家庭成员多                        | 高端理财、保险、贵金属 |


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
