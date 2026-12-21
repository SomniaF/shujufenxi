"""3.1 进阶 XGBoost 专题

XGBoost 在保险/信贷数据上的建模、参数设置、早停与重要度分析。
源 notebook：1_XGBoost专题_课堂代码.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch31_XGBoost"
use_data("ch31/进阶")
fig_n = 1


# %% [markdown]
# ## 数据读取与处理
# %%
from IPython.core.interactiveshell import InteractiveShell
InteractiveShell.ast_node_interactivity = "all"
from sklearn.metrics import classification_report
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import OrdinalEncoder
from sklearn.model_selection  import train_test_split
import xgboost as xgb
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")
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
# ## 基础用法
# %%
# sklearn接口
from xgboost.sklearn import XGBClassifier
XGB= XGBClassifier()
XGB.fit(Xtrain, Ytrain)

record("XGBClassifier 默认参数", roc_auc_score(Ytest, XGB.predict_proba(Xtest)[:, 1]))
# %%
# xgb接口，必须传入专属格式的数据
import xgboost as xgb

train= xgb.DMatrix(data= Xtrain, label= Ytrain)
XGB= xgb.train(params= {}, dtrain= train)

test= xgb.DMatrix(data= Xtest)
print(classification_report(Ytest, XGB.predict(test)>0.5))
record("xgb.train 默认参数", roc_auc_score(Ytest, XGB.predict(test)))
# %%
# 参数设置
param= {'max_depth': 5, 'eta': 0.4}
param['eval_metric'] = 'auc'

XGB= xgb.train(params= param, dtrain= train, evals= [(train, 'train')], num_boost_round= 15)
record("max_depth=5, eta=0.4, 15轮", roc_auc_score(Ytest, XGB.predict(test)))
# %%
# evals=None   计算评估指标的数据集
# early_stopping_rounds=None   提前停止。int。连续多少次指标没有改进，则返回上次迭代的模型
# %%
# 提前停止
Xtrain1, Xtest1, Ytrain1, Ytest1= train_test_split(Xtrain, Ytrain, test_size= 0.3, stratify= Ytrain, random_state= 42)

train_e= xgb.DMatrix(data= Xtrain1, label= Ytrain1)
test_e= xgb.DMatrix(data= Xtest1, label= Ytest1)

# 参数设置
param= {'max_depth': 5, 'eta': 0.4}
param['eval_metric'] = 'auc'

eval_list= [(train_e, 'train_e'), (test_e, 'test_e')]   # 只有最后一个数据集用来计算early stop

XGB= xgb.train(params= param, dtrain= train_e, evals= eval_list,
               num_boost_round= 15, early_stopping_rounds= 3)
# %% [markdown]
# ## 进阶用法
# %% [markdown]
# ### 单调约束
# %% [markdown]
# ![image.png](attachment:image.png)
# %% [markdown]
# ![image.png](attachment:image.png)
# %% [markdown]
# 如果tree_method设置为hist或approx，启用单调约束可能会产生不必要的浅树。这是因为该hist方法减少了每次分割时要考虑的候选分割数量。单调约束可能会消除所有可用的分割候选，在这种情况下不会进行分割。为了减少这种影响，您可能需要增加max_bin参数或使用exac…
# %%
show(param)
# %%
# 单调约束
params_monotonic= param.copy()
params_monotonic['tree_method']= 'exact'
params_monotonic['monotone_constraints']= (0, 1, -1)   # 前三个特征分别：不设约束，单调增，单调减

XGB= xgb.train(params= params_monotonic, dtrain= train, evals= [(train, 'train')])
record("单调约束", roc_auc_score(Ytest, XGB.predict(test)))
# %% [markdown]
# ### 交互约束
# %% [markdown]
# ![image.png](attachment:image.png)
# %% [markdown]
# 特征交互约束以允许交互的特征list来表示。例如，约束[0, 1]表示特征0和1允许相互作用，但不允许其他特征相互作用。同理，[2, 3, 4]表示特征2,3,4允许彼此交互，但不能与其他特征交互。
# %%
# 交互约束
params_interaction= param.copy()
params_interaction['interaction_constraints']= '[[0, 2], [1, 3, 4], [5, 6]]'

XGB= xgb.train(params= params_interaction, dtrain= train, evals= [(train, 'train')])
record("交互约束", roc_auc_score(Ytest, XGB.predict(test)))
# %% [markdown]
# ### 基于XGBoost的随机森林（类似）
# %%
# 随机森林
params_rf= {
          "colsample_bynode": 0.8,   # colsample类型的参数设置任何一个即可，必须小于1
          "learning_rate": 1,   # 必须设为1
          "num_parallel_tree": 100,   # 森林中树的数量
          "subsample": 0.8,   # 必须小于1
            }

XGB= xgb.train(params= params_rf, dtrain= train, evals= [(train, 'train')], num_boost_round= 1)   # 迭代次数必须设为1，否则会生成多个森林
record("基于XGBoost的随机森林", roc_auc_score(Ytest, XGB.predict(test)))
auc_table = pd.DataFrame(auc_rows)
show(auc_table)
save_table(auc_table, f"{PREFIX}_模型AUC对比", index=False)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
