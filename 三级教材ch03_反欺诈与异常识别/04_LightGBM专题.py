"""3.1 进阶 LightGBM 专题

LightGBM 建模、类别特征处理、早停与特征重要性。
源 notebook：2_LightGBM专题_课堂代码.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch31_LightGBM"
use_data("ch31/进阶")
fig_n = 1


# %%
# !pip install lightgbm
# %%
from IPython.core.interactiveshell import InteractiveShell
InteractiveShell.ast_node_interactivity = "all"
from sklearn.metrics import classification_report
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import OrdinalEncoder
from sklearn.model_selection  import train_test_split
import numpy as np
import pandas as pd
# import warnings
# warnings.filterwarnings("ignore")
# 读入数据
raw_data= pd.read_csv('保险数据_第一期.csv')
# 缺失值(缺失值占比很少，直接删除)
df= raw_data.dropna().reset_index(drop=True)
# 分割标签
labels= df.pop("resp_flag")
# 数据类型拆分
cat_cols= df.select_dtypes(include= ["object"])   # 分类型
num_cols= df.select_dtypes(exclude= ["object"])   # 数值型
# 数据编码
encoder= OrdinalEncoder()
cat_trans= encoder.fit_transform(cat_cols)
df_cat= pd.DataFrame(cat_trans, columns= cat_cols.columns)
# 数据合并
data= pd.concat([df_cat, num_cols], axis=1)
# 分割测试集
Xtrain, Xtest, Ytrain, Ytest= train_test_split(data, labels, test_size= 0.3, stratify= labels, random_state= 42)

auc_rows = []

def record(name, value):
    auc_rows.append({"配置": name, "测试集AUC": round(float(value), 4)})
    print("AUC: ", value)
# %% [markdown]
# # Sklearn部分实现LightGBM
# %%
from sklearn.ensemble import HistGradientBoostingClassifier

HGBC= HistGradientBoostingClassifier()
HGBC.fit(Xtrain, Ytrain)

record("HistGradientBoostingClassifier", roc_auc_score(Ytest, HGBC.predict_proba(Xtest)[:, 1]))
# %% [markdown]
# # LightGBM库
# %% [markdown]
# ## 基础使用
# %%
# sklearn接口（不推荐）
from lightgbm import LGBMClassifier
lgb= LGBMClassifier()
lgb.fit(Xtrain, Ytrain)

record("LGBMClassifier 默认参数", roc_auc_score(Ytest, lgb.predict_proba(Xtest)[:, 1]))
# %%
# lgb接口
import lightgbm

train= lightgbm.Dataset(Xtrain, label= Ytrain)

lgb = lightgbm.train(params={}, train_set= train)

record("lightgbm.train 默认参数", roc_auc_score(Ytest, lgb.predict(Xtest)))
# %%
# 数据集转换为二进制保存，加快加载速度
show(train.save_binary('train.bin'))
# %%
train1= lightgbm.Dataset('train.bin')

lgb1 = lightgbm.train(params={}, train_set= train1)
# %%
# # 附加参数
# metric= ""   评估指标{rmse, quantile, poisson, auc, binary_loglogg, multi_logloss}
# device_type= 'cpu'   {'cpu', 'gpu', 'cuda'}
# max_cat_to_onehot= 4, 自动哑变量转换的类别数
# use_quantized_grad= False,  训练时是否使用梯度量化, 只支持cpu,cuda
# %% [markdown]
# ## 进阶使用
# %% [markdown]
# ### 数据集
# %%
# 数据集
Xtrain1, Xtest1, Ytrain1, Ytest1= train_test_split(Xtrain, Ytrain, test_size= 0.3, stratify= Ytrain, random_state= 42)

train1= lightgbm.Dataset(data= Xtrain1, label= Ytrain1,
                         categorical_feature= ['GEND', 'AART'],
                         params= {'max_bin': 255},   # 附加参数
                         free_raw_data=False)
test1= lightgbm.Dataset(data= Xtest1, label= Ytest1, reference=train1)  # reference参数只能传入训练集
# %%
# # 附加参数（数据集）
# max_bin= 255   最大分箱数
# max_bin_by_feature= None   每个特征的最大箱数
# min_data_in_bin= 3   每个箱子内的最小样本数
# bin_construct_sample_cnt= 200000   构造箱子的最大样本数
# two_round= False   数据集两轮加载，只支持cpu,cuda
# %% [markdown]
# ### 训练
# %%
# 训练
params= {'num_leaves': 31, 'objective': 'binary'}
params['metric'] = 'auc'
params['verbosity'] = 3

lgb = lightgbm.train(params=params, train_set= train1, valid_sets= test1,
                     num_boost_round= 200,
                     callbacks=[lightgbm.early_stopping(stopping_rounds=5, min_delta=0)],   # min_delta至少提升多少数值
                     )

record("early_stopping(200轮上限)", roc_auc_score(Ytest, lgb.predict(Xtest)))
# %%
# 常用接口
lgb.best_iteration
show(lgb.feature_importance())
lgb_importance = pd.DataFrame({"特征": Xtrain1.columns,
                               "重要性": lgb.feature_importance()}) \
    .sort_values("重要性", ascending=False)
show(lgb_importance.head(10))
save_table(lgb_importance, f"{PREFIX}_特征重要性", index=False)
# %%
# 模型保存
show(lgb.save_model('model.txt'))
# %%
# 单调约束
my_list= [1, 0, -1] + [0] * 46

params= {'metric': 'auc', 'objective': 'binary'}
params['monotone_constraints']= my_list   # 必须传入所有特征的约束标识
params['monotone_constraints_method']= 'advanced'   # {basic, intermediate, advanced}


lgb = lightgbm.train(params=params, train_set= train1, valid_sets= test1)

record("单调约束", roc_auc_score(Ytest, lgb.predict(Xtest)))
# %%
# 交互约束
params= {'metric': 'auc', 'objective': 'binary'}
params['interaction_constraints']= [[1, 3, 4], [5, 6]]

lgb = lightgbm.train(params=params, train_set= train1, valid_sets= test1)

record("交互约束", roc_auc_score(Ytest, lgb.predict(Xtest)))
auc_table = pd.DataFrame(auc_rows)
show(auc_table)
save_table(auc_table, f"{PREFIX}_模型AUC对比", index=False)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
