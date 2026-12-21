"""2.3.1 主成分分析（Loan_aply 打分）

用主成分分析对贷款申请数据降维并构造综合得分。
源 notebook：2.3.1主成分分析(Loan_aplya打分).ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch23_主成分"
use_data("ch23")
fig_n = 1


# %% [markdown]
# |变量名|变量含义|
# |:--:|:--:|
# |X1|品格：指客户的名誉|
# |X2|能力：指客户的偿还能力|
# |X3|资本：指客户的财务实力和财务状况|
# |X4|担保：指对申请贷款项担保的覆盖程度|
# |X5|环境：指外部经济、政策环境对客户的影响|
# %%
import pandas as pd
import numpy as np

raw_data = pd.read_csv("Loan_aply.csv",encoding='utf-8-sig')
show(raw_data.head())
# %%
data = raw_data.loc[ :,'X1':]
show(data.corr(method='pearson'))
# %%
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

scaler = StandardScaler()
scaled_data = scaler.fit_transform(data)
pca = PCA(n_components=5)
pca.fit(scaled_data)

# 输出主成分可解释变异
print('Explained variance: \n', pca.explained_variance_)
# 输出可解释变异的比例
print('Explained variance ratio:\n', pca.explained_variance_ratio_)
# %%
# 打印主成分向量
print('Principal Components: \n', pca.components_)
# %% [markdown]
# - 说明：1、第一次的n_components参数应该设的大一点
# - 说明：2、观察explained_variance_ratio_和explained_variance_的取值变化，建议explained_variance_ratio_累积大于0.85，explained_variance_需要保留的最后一个主成分大于0.8
# %%
show(scaled_data[0])
# %%
show(raw_data[['ID']].join(pd.DataFrame(pca.transform(scaled_data))))
# %%
print('PCA_score of "ID=1":  %.4f'
      %np.dot(scaled_data[0], pca.components_[0]))
# %%
# %% [markdown]
# 汇总方差贡献、载荷与本例综合得分（n_components=1）
# %%
pca_var = pd.DataFrame({
    "主成分": [f"PC{i + 1}" for i in range(len(pca.explained_variance_))],
    "方差": pca.explained_variance_,
    "方差占比": pca.explained_variance_ratio_,
    "累计占比": pca.explained_variance_ratio_.cumsum(),
})
show(pca_var.round(4))
save_table(pca_var.round(4), f"{PREFIX}_方差贡献率")

loadings = pd.DataFrame(pca.components_, columns=data.columns,
                        index=[f"PC{i + 1}" for i in range(len(pca.components_))])
show(loadings.round(3))
save_table(loadings.round(3), f"{PREFIX}_载荷矩阵", index=True)

score_table = pd.DataFrame(pca.transform(scaled_data), columns=[f"PC{i + 1}" for i in range(pca.n_components_)])
score_table.insert(0, "ID", raw_data["ID"].values)
show(score_table.head())
save_table(score_table.round(4), f"{PREFIX}_主成分得分")
# %%
pca.set_params(n_components=1)
pca.fit(scaled_data)
data_pca = raw_data.join(
    pd.DataFrame(pca.transform(scaled_data), columns=['PCAScore']))

show(data_pca.head())
save_table(data_pca.round(4), f"{PREFIX}_综合得分")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
