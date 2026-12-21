"""4.1.2 销售数据预测（SARIMA）

SARIMA 季节时间序列模型的定阶、拟合、诊断与预测。
源 notebook：4.1.2销售数据预测(SARIMA).ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch41_SARIMA"
use_data("ch41")
fig_n = 1


# %% [markdown]
# ## 拖拉机销售数据预测
# %% [markdown]
# 1. 数据整理
# %%
import pandas as pd

sales_data = pd.read_csv('tractor_sales.csv')
show(sales_data.head(5))
# %%
import matplotlib.pyplot as plt
# [notebook] %matplotlib inline

# 将字符串转为日期
dates = pd.to_datetime(sales_data["Year_Month"], format="%Y-%b")

# 设置日期索引
sales_data.set_index(dates, inplace=True)
sales_data.rename(columns={'Number_of_Sold':'Tractor-Sales'}, inplace=True)
sales_ts = sales_data['Tractor-Sales']

# 绘制序列图形
plt.figure(figsize=(8, 5))
plt.plot(sales_ts)
plt.xlabel('Years', fontsize=12)
plt.ylabel('Tractor Sales', fontsize=12)
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# 2.数据探索
# %%
import statsmodels.api as sm
import statsmodels.formula.api as smf

# 趋势分解
decomposition = sm.tsa.seasonal_decompose(sales_ts, model='multiplicative')

# 绘制序列分解后的图形
fig = decomposition.plot()
fig.set_figwidth(8)
fig.set_figheight(5)

globals()["fig_n"] = show_all(PREFIX, fig_n)
# %%
# import numpy as np

# #  进行数值转换
# plt.figure(figsize=(10, 5))
# plt.plot(np.log(sales_ts))
# plt.xlabel('Years')
# plt.ylabel('Log (Tractor Sales)')
# %%
# #  选择合适的差分阶数

# plt.figure(figsize=(10, 5))
# plt.plot(np.log(sales_ts).diff(periods=1))
# plt.xlabel('Years')
# plt.ylabel('Differenced Log (Tractor Sales)')
# plt.show()
# %%
import numpy as np

# 取对数
sales_ts_log = np.log(sales_ts)
sales_ts_log.dropna(inplace=True)

# 一阶差分
sales_ts_log_diff = sales_ts_log.diff(periods=1)
sales_ts_log_diff.dropna(inplace=True)

# 绘制自相关与偏自相关系数的图形
plt.figure(figsize=(10, 3))
ax1 = plt.subplot(121)
ax2 = plt.subplot(122)
sm.graphics.tsa.plot_acf(sales_ts_log_diff, lags=30, ax=ax1)
sm.graphics.tsa.plot_pacf(sales_ts_log_diff, lags=30, ax=ax2)
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# 3. 确定模型参数
# %%
import itertools
import warnings
warnings.filterwarnings("ignore")   # 过滤告警信息

p = d = q = range(0, 2)

# 设置自相关(AR)、差分(I)、移动平均(MA)的三个参数的取值范围
pdq = list(itertools.product(p, d, q))

# 设置季节效应的自相关(AR)、差分(I)、移动平均(MA)的三个参数的取值范围
seasonal_pdq = [(x[0], x[1], x[2], 12)
                for x in list(itertools.product(p, d, q))]

# 设置初始值
best_aic = np.inf
best_pdq = None
best_seasonal_pdq = None
temp_model = None

# 迭代获得最优参数
for param in pdq:
    for param_seasonal in seasonal_pdq:
        try:
            temp_model = sm.tsa.statespace.SARIMAX(
                endog=sales_ts_log,
                order=param,
                seasonal_order=param_seasonal,
                enforce_stationarity=True,
                enforce_invertibility=True
            )
            results = temp_model.fit()
            if results.aic < best_aic:
                best_aic = results.aic
                best_pdq = param
                best_seasonal_pdq = param_seasonal
        except:
            continue

# 打印最优参数
print("Best: SARIMAX{}x{}".format(best_pdq, best_seasonal_pdq))
print("AIC: {}".format(best_aic))
best_order_table = pd.DataFrame({
    "项目": ["最优 order", "最优 seasonal_order", "AIC"],
    "取值": [str(best_pdq), str(best_seasonal_pdq), round(best_aic, 4)],
})
show(best_order_table)
save_table(best_order_table, f"{PREFIX}_最优参数", index=False)
# %%
# 用最优参数建模
best_model = sm.tsa.statespace.SARIMAX(
    sales_ts_log,
    order=best_pdq,
    seasonal_order=best_seasonal_pdq,
    enforce_stationarity=True,
    enforce_invertibility=True
)
best_results = best_model.fit()
print(best_results.summary().tables[0])
print(best_results.summary().tables[1])
# %% [markdown]
# 4. 残差诊断
# %%
best_results.plot_diagnostics(lags=30, figsize=(8, 8))
fig_n = show_all(PREFIX, fig_n)
# %% [markdown]
# 5. 预测
# %%
n_steps = 36   # 向前预测36期
forecast = best_results.get_forecast(steps=n_steps)
pred_pr_95 = forecast.predicted_mean # 预测的均值
pred_ci_95 = forecast.conf_int(alpha=0.05)     # 预测的置信区间
idx = pd.date_range(sales_ts.index[-1], periods=n_steps, freq='MS')

fc_95 = pd.DataFrame(
    data=np.column_stack([np.exp(pred_pr_95), np.exp(pred_ci_95)]),
    index=idx,
    columns=['forecast', 'lower_ci_95', 'upper_ci_95']
)

show(fc_95.head(5))
save_table(fc_95.round(2), f"{PREFIX}_预测结果", index=True)
# %%
# 绘制观察值
ax = sales_ts.plot(label='Observed', figsize=(8, 5))

# 在同样的轴上绘制预测值
fc_95['forecast'].plot(ax=ax, linestyle='--', label='Forecast', alpha=0.7)

# 绘制置信区间
ax.fill_between(fc_95.index, fc_95['lower_ci_95'], fc_95['upper_ci_95'],
                  color='k', alpha=.25)

ax.set_xlabel('Years', fontsize=15)
ax.set_ylabel('Tractor Sales', fontsize=15)
plt.legend(loc='best', fontsize=15)
fig_n = show_all(PREFIX, fig_n)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
