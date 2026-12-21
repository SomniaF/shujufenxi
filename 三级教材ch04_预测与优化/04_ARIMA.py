"""4.1 ARIMA 时间序列建模

ARIMA 模型的平稳性检验、定阶、拟合与预测。
源 notebook：ARIMA.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch41_ARIMA"
use_data("ch41")
fig_n = 1


# %% [markdown]
# # 1.平稳时间序列分析-ARMA模型
# %% [markdown]
# 步骤：
# 1.数据预处理 => 2.确定适用模型类型、定阶、差分 => 3.建模 => 4.残差检验（ACF、PACF、DW、正态性检验等等） => 5.预测
# %%
import pandas as pd
import numpy as np
from scipy import  stats
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.graphics.api import qqplot
import warnings
import os

# [notebook] %matplotlib inline
show(warnings.filterwarnings("ignore"))
# %%
ts_simu200 = pd.read_csv('ts_simu200.csv',index_col='t')
show(ts_simu200 .head())
# %% [markdown]
# ### 1.1 AR
# %% [markdown]
# 1.预处理
# %%
dates = pd.date_range(start='2017/01/01', periods=200)
ts_simu200.set_index(dates, inplace=True)

dta = ts_simu200['AR1_a']
dta.plot(figsize=(8,5))
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# 2. 确定模型类型及定阶
# %%
# 自相关和偏自相关

sm.graphics.tsa.plot_acf(dta,lags=20)#lags 表示滞后的阶数
sm.graphics.tsa.plot_pacf(dta,lags=20)
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# 3.建模
# %%
ar10 = sm.tsa.ARIMA(dta,order=(1, 0, 0)).fit()
# %% [markdown]
# 4.残差检验
# - a. 残差自相关、偏自相关
# %%
#检验下残差序列：
resid = ar10.resid

sm.graphics.tsa.plot_acf(resid, lags=20)
sm.graphics.tsa.plot_pacf(resid, lags=20)
fig_n = show_all(PREFIX, fig_n)
# 从残差的ACF和PACF图，可以看到序列残差基本为白噪声
# %% [markdown]
# - b. DW检验（一阶自相关)
#   DW = 4 <=> ρ= -1　  即存在负自相关性
#   DW = 2 <=> ρ= 0　　 即不存在（一阶）自相关性
#   DW = 0 <=> ρ= 1     即存在正自相关性。
# %%
print(sm.stats.durbin_watson(ar10.resid.values))
# %% [markdown]
# - c.残差正态检验
#   观察残差是否符合正态分布,使用正态性检验，也可以使用QQ图进行观察
# %%
print(stats.normaltest(resid))

fig, ax = plt.subplots(figsize=(5, 5))
qqplot(resid, line='q', fit=True, ax=ax)
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# 5. 预测
# %%
# 预测: ar.predict 或者 ar.forcast
forcast= ar10.forecast(steps=5)
ar_forcast = pd.DataFrame({'forcast': forcast})
show(ar_forcast)
save_table(ar_forcast.round(4), f"{PREFIX}_AR1预测", index=True)
# %% [markdown]
# ### 1.2 MA
# %% [markdown]
# 1. 预处理（略）
# 2. 模型选择、定阶
# %%
dta = ts_simu200['MA1_a']

# 自相关和偏自相关
sm.graphics.tsa.plot_acf(dta,lags=20) #  lags 表示滞后的阶数
sm.graphics.tsa.plot_pacf(dta,lags=20)
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# 3. 建模
# %%
#  拟合数据
ma01 = sm.tsa.ARIMA(dta,order=(0, 0, 1)).fit()
# %% [markdown]
# 4. 残差检验
# %%
resid = ma01.resid

#  通过自相关检验残差
sm.graphics.tsa.plot_acf(resid.values.squeeze(), lags=20)
sm.graphics.tsa.plot_pacf(resid, lags=20)
fig_n = show_all(PREFIX, fig_n)
# %%
print(sm.stats.durbin_watson(ma01.resid))
print(stats.normaltest(resid).pvalue)
# %% [markdown]
# 5. 预测
# %%
show(ma01.predict(start=pd.to_datetime('2017-07-20'),
             end=pd.to_datetime('2017-07-25'),
             dynamic=False))
# %% [markdown]
# ### 1.3 ARMA
# %% [markdown]
# 1. 预处理（略）
# 2. 模型选择、定阶
# %%
dta=ts_simu200['ARMA_11_b']

sm.graphics.tsa.plot_acf(dta,lags=20)#lags 表示滞后的阶数
sm.graphics.tsa.plot_pacf(dta,lags=20)
fig_n = show_all(PREFIX, fig_n)
# %%
# 暴力搜索最佳的自回归与移动平均的阶数

import warnings
import itertools

warnings.filterwarnings("ignore")  # 忽略ARIMA模型无法估计出结果时的报警信息

# 设置自相关(AR)、差分(I)、移动平均(MA)的三个参数的取值范围
p = d = q = range(0, 2)
pdq = list(itertools.product(p, d, q))

best_aic = np.inf
best_pdq = None
best_seasonal_pdq = None
temp_model = None

for param in pdq:
    try:
        temp_model = sm.tsa.ARIMA(dta, order=param)
        results = temp_model.fit()
        if results.aic < best_aic:
            best_aic = results.aic
            best_pdq = param
    except:
        continue

print("Best ARIMA{} model - AIC:{}".format(best_pdq, best_aic))
arma_best_pdq, arma_best_aic = best_pdq, best_aic
# %% [markdown]
# 3. 建模
# %%
arma11 = sm.tsa.ARIMA(dta,order=(1, 0, 1)).fit()
# %% [markdown]
# 4. 残差检验
# %%
resid = arma11.resid

sm.graphics.tsa.plot_acf(resid.values.squeeze(), lags=20)
sm.graphics.tsa.plot_pacf(resid, lags=20)
fig_n = show_all(PREFIX, fig_n)
# %%
print(sm.stats.durbin_watson(arma11.resid))
print(stats.normaltest(resid).pvalue)
# %% [markdown]
# 5. 预测
# %%
show(arma11.predict(start=200,
               end=205,
               dynamic=False))
# %% [markdown]
# # 2.非平稳时间序列分析-ARIMA模型
# %% [markdown]
# 1. 预处理（略）
# 2. 平稳性检验、差分、定阶
# %%
from statsmodels.tsa.stattools import adfuller

dta = ts_simu200['ARIMA_110']

#平稳性检验
result = adfuller(dta)
print('ADF Statistic: %f' % result[0])
print('p-value: %f' % result[1])
# %%
#原序列的自相关和偏自相关
sm.graphics.tsa.plot_acf(dta,lags=20)
sm.graphics.tsa.plot_pacf(dta,lags=20)
fig_n = show_all(PREFIX, fig_n)
# %%
dta.plot()
# %%
diff1= dta.diff(1)
diff1.plot(figsize=(8, 5))
fig_n = show_all(PREFIX, fig_n)
# %%
print('p-value: %f' % adfuller(diff1[1:])[1])
# %%
p = d = q = range(0, 2)
pdq = list(itertools.product(p, d, q))

best_aic = np.inf
best_pdq = None
best_seasonal_pdq = None
temp_model = None

for param in pdq:
    try:
        temp_model = sm.tsa.ARIMA(dta, order=param)
        results = temp_model.fit()
        if results.aic < best_aic:
            best_aic = results.aic
            best_pdq = param
    except:
        continue

print("Best ARIMA{} model - AIC:{}".format(best_pdq, best_aic))
arima_best_pdq, arima_best_aic = best_pdq, best_aic
# %% [markdown]
# 3. 建模
# %%
arima110 = sm.tsa.ARIMA(dta,order=(1, 1, 0)).fit()
# %% [markdown]
# 4. 残差检验（略）
# 5. 预测（略）




arima_order_table = pd.DataFrame({
    "模型": ["ARMA_11_b", "ARIMA_110"],
    "最优阶数": [str(arma_best_pdq), str(arima_best_pdq)],
    "AIC": [arma_best_aic, arima_best_aic],
})
show(arima_order_table.round(4))
save_table(arima_order_table.round(4), f"{PREFIX}_定阶结果", index=False)

resid_table = pd.DataFrame({
    "模型": ["AR(1)", "MA(1)", "ARMA(1,1)"],
    "DW统计量": [sm.stats.durbin_watson(ar10.resid.values),
                 sm.stats.durbin_watson(ma01.resid),
                 sm.stats.durbin_watson(arma11.resid)],
    "正态检验p值": [stats.normaltest(ar10.resid).pvalue,
                    stats.normaltest(ma01.resid).pvalue,
                    stats.normaltest(arma11.resid).pvalue],
})
show(resid_table.round(4))
save_table(resid_table.round(4), f"{PREFIX}_残差检验", index=False)

adf_table = pd.DataFrame({
    "序列": ["ARIMA_110 原序列", "ARIMA_110 一阶差分"],
    "ADF统计量": [result[0], adfuller(diff1[1:])[0]],
    "p值": [result[1], adfuller(diff1[1:])[1]],
})
show(adf_table.round(4))
save_table(adf_table.round(4), f"{PREFIX}_ADF检验", index=False)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
