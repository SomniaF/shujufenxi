"""5.1 模型参数优化方法

网格搜索、随机搜索与 Optuna 贝叶斯优化调参对比。
源 notebook：5.1 模型参数优化方法.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch5_参数优化"
use_data("ch5")
fig_n = 1


# %% [markdown]
# # 数据处理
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
x_train, x_test, y_train, y_test= train_test_split(data, labels, test_size= 0.3, stratify= labels, random_state= 42)
# %% [markdown]
# # Tuning the hyper-parameters（调参）
# %% [markdown]
# ## Grid Search（网格搜索）
# %%
from sklearn.model_selection import GridSearchCV
from xgboost import XGBClassifier

param = {"n_estimators": np.arange(100,150,20),    # 启，止，步长
         "max_depth": np.arange(3,6,2),
        "subsample": [0.8, 0.9],
        "colsample_bytree": [0.8, 0.9]}

xgb = XGBClassifier()
grid_search_xgb = GridSearchCV(xgb, param, cv=3, n_jobs=-1)
grid_search_xgb.fit(x_train, y_train)

grid_auc = roc_auc_score(y_test, grid_search_xgb.predict_proba(x_test)[:, 1])
print("AUC: ", grid_auc)
show(grid_search_xgb.best_params_)
opt_rows = [{"方法": "网格搜索 GridSearchCV", "测试集AUC": round(grid_auc, 4),
             "最优参数": str(grid_search_xgb.best_params_)}]
# %% [markdown]
# ## Halving Search
# %%
# Halving 搜索
from sklearn.experimental import enable_halving_search_cv  # noqa
from sklearn.model_selection import HalvingGridSearchCV

# 为控制本地运行时间，较原教材缩小了搜索空间
param = {"n_estimators": np.arange(100,150,10),    # 启，止，步长
         "max_depth": np.arange(3,6,1),
        "subsample": [0.6, 0.8],
        "colsample_bytree": [0.6, 0.8]}

xgb = XGBClassifier()
halving_search_xgb = HalvingGridSearchCV(xgb, param, factor=3, cv=3, verbose=1, n_jobs=-1)
halving_search_xgb.fit(x_train, y_train)

halving_auc = roc_auc_score(y_test, halving_search_xgb.predict_proba(x_test)[:, 1])
print("AUC: ", halving_auc)
show(halving_search_xgb.best_params_)
opt_rows.append({"方法": "减半搜索 HalvingGridSearchCV", "测试集AUC": round(halving_auc, 4),
                 "最优参数": str(halving_search_xgb.best_params_)})
# %% [markdown]
# ## Randomized Search（随机搜索）
# %%
# 随机搜索
from sklearn.model_selection import RandomizedSearchCV
from scipy.stats import uniform

param = dict(n_estimators= np.arange(100,150,1),    # 启，止，步长
         max_depth= np.arange(3,6,1),
         subsample= uniform(loc=0.5, scale=0.5),   # 启，增加量
         colsample_bytree= uniform(loc=0.5, scale=0.5))

xgb = XGBClassifier()
random_search_xgb = RandomizedSearchCV(xgb, param, cv=3, n_iter=20, verbose=1, n_jobs=-1)
random_search_xgb.fit(x_train, y_train)

random_auc = roc_auc_score(y_test, random_search_xgb.predict_proba(x_test)[:, 1])
print("AUC: ", random_auc)
show(random_search_xgb.best_params_)
opt_rows.append({"方法": "随机搜索 RandomizedSearchCV", "测试集AUC": round(random_auc, 4),
                 "最优参数": str(random_search_xgb.best_params_)})
# %%
# 查看最优模型参数
show(random_search_xgb.best_params_)
# %% [markdown]
# ## Bayesian Optimization（贝叶斯搜索）
# %%
# 贝叶斯搜索
import optuna
from optuna.samplers import TPESampler
import lightgbm as lgb

def objective(trial):  # 定义优化函数
    param = {
        'lambda_l2': trial.suggest_float('lambda_l2', 0.01, 10.0),
        'num_leaves': trial.suggest_int('num_leaves', 2, 256),
        'feature_fraction': trial.suggest_float('feature_fraction', 0.4, 1.0),
        'bagging_fraction': trial.suggest_float('bagging_fraction', 0.4, 1.0),
        "verbosity" : -1,   # 静默输出，训练过程不输出冗余信息
    }
    d_train = lgb.Dataset(x_train, label=y_train)
    d_valid = lgb.Dataset(x_test, label=y_test)

    model = lgb.train(params= param, train_set=d_train, valid_sets=d_valid) # 建模
    AUC= roc_auc_score(y_test, model.predict(x_test))   # metric
    return AUC  # AUC作为目标值
sampler = TPESampler()  # 使用基于树结构的贝叶斯优化算法-TPE
lgb_opt = optuna.create_study(sampler=sampler, direction='maximize')  # 最大化目标值
lgb_opt.optimize(
    func=objective,   # 要优化的函数
    n_trials=30,      # 迭代次数（原教材100次，为控制运行时间缩减为30次）
    show_progress_bar=True,   # 显示进度条
    n_jobs=-1         # 使用所有CPU核心并行化
)

# 打印结果
print("Best_params: ", lgb_opt.best_params)
print("Best score: ", lgb_opt.best_value)
opt_rows.append({"方法": "贝叶斯优化 Optuna/TPE", "测试集AUC": round(lgb_opt.best_value, 4),
                 "最优参数": str(lgb_opt.best_params)})
opt_table = pd.DataFrame(opt_rows)
show(opt_table)
save_table(opt_table, f"{PREFIX}_调参方法对比", index=False)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
