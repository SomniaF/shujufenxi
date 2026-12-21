"""4.1.1 销售数据预测（趋势分解法）

时间序列趋势+季节分解后外推预测销量。
源 notebook：4.1.1销售数据预测(趋势分解法-不建议学习).ipynb

教材用 fbprophet 拟合加法/乘法模型并叠加节假日效应；本项目环境未安装 Prophet，
改用经典分解法复现同一思路：
  1. 12 期中心移动平均得到趋势 T（首尾两项各半权重）；
  2. 加法模型：按月平均 (y - T) 得季节项 S（ΣS=0）；乘法模型：按月平均 (y / T) 得季节指数 S（均值=1）；
  3. 对 T 做线性外推，与 S 合成预测，区间取残差 ±1.96 倍标准差。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data

import numpy as np
import pandas as pd

PREFIX = "ch41_趋势分解"
use_data("ch41")
fig_n = 1

# %% [markdown]
# ### 1、导入数据，预处理
# %%
df = pd.read_csv("air.csv")
df["DATE"] = pd.to_datetime(df["DATE"])
show(df.head())
show(df.dtypes)
df["DATE"] = pd.DatetimeIndex(df["DATE"])
show(df.dtypes)
df = df.rename(columns={"DATE": "ds", "AIR": "y"}).sort_values("ds").reset_index(drop=True)
show(df.head(2))

# %%
ax = df.set_index("ds").plot(figsize=(8, 5), color=COLORS[0], legend=False)
ax.set_title("Monthly Number of Airline Passengers", fontsize=15)
ax.set_xlabel("Date", fontsize=15)
ax.set_ylabel("AIR", fontsize=15)
fig_n = show_all(PREFIX, fig_n)

HORIZON = 36


def fit_predict(y, dates, model="additive", period=12, horizon=HORIZON):
    """12 期中心移动平均分解 + 线性趋势外推。返回预测表、分解成分与季节指数。"""
    y = pd.Series(np.asarray(y, dtype=float))
    n = len(y)
    w = np.r_[0.5, np.ones(period - 1), 0.5] / period
    trend = pd.Series(np.convolve(y.values, w, mode="valid"), index=range(period // 2, n - period // 2))
    trend_full = trend.reindex(range(n))
    ratio = (y - trend_full) if model == "additive" else (y / trend_full)
    month = pd.DatetimeIndex(dates).month
    seas = ratio.groupby(month.values).mean()
    seas = (seas - seas.mean()) if model == "additive" else (seas / seas.mean())
    s_all = pd.Series(month.values).map(seas).values
    resid = (y - trend_full - s_all) if model == "additive" else (y / (trend_full * s_all) - 1)

    t_valid = np.arange(period // 2, n - period // 2)
    slope, intercept = np.polyfit(t_valid, trend.values, 1)

    future_dates = pd.date_range(pd.Timestamp(dates.iloc[-1]) + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
    all_dates = pd.DatetimeIndex(list(dates) + list(future_dates))
    trend_fc = slope * np.arange(n + horizon) + intercept
    s_fc = pd.Series(all_dates.month).map(seas).values
    yhat = trend_fc + s_fc if model == "additive" else trend_fc * s_fc

    sd = float(resid.std())
    fc = pd.DataFrame({"ds": all_dates, "yhat": yhat})
    if model == "additive":
        fc["yhat_lower"], fc["yhat_upper"] = yhat - 1.96 * sd, yhat + 1.96 * sd
    else:
        fc["yhat_lower"], fc["yhat_upper"] = yhat * (1 - 1.96 * sd), yhat * (1 + 1.96 * sd)
    parts = pd.DataFrame({"ds": all_dates[:n], "y": y.values, "trend": trend_fc[:n], "seasonal": s_fc[:n],
                          "resid": resid.values})
    return {"fc": fc, "parts": parts, "seas": seas, "slope": slope, "resid_std": sd, "future_dates": future_dates}


def plot_forecast(fit, title, name):
    fc, hist = fit["fc"], df
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(hist["ds"], hist["y"], color=COLORS[0], marker="o", markersize=3, label="实际值")
    ax.plot(fc["ds"], fc["yhat"], color=ACCENT, lw=1.8, label="预测值")
    ax.fill_between(fc["ds"], fc["yhat_lower"], fc["yhat_upper"], color=ACCENT, alpha=0.15, label="95% 区间")
    ax.axvline(hist["ds"].iloc[-1], color=GREY, ls="--", lw=1)
    ax.set_title(title, fontsize=14)
    ax.set_xlabel("Date")
    ax.set_ylabel("Airline Passengers")
    ax.legend()
    save_fig(fig, name)


# %% [markdown]
# ### 使用加法模型
# %%
# 加法模型：y = T + S + I，预测 36 个月
additive = fit_predict(df["y"], df["ds"], model="additive")
forecast = additive["fc"]
show(forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(5))
save_table(forecast, f"{PREFIX}_加法模型预测")
print(f"加法模型：趋势斜率 {additive['slope']:.3f}/月，残差标准差 {additive['resid_std']:.3f}")
plot_forecast(additive, "Forecast of Airline Passengers (Additive)", f"{PREFIX}_加法模型预测图")

# %% [markdown]
# 图形上看，残差异方差比较明显！因此：
# ### 使用乘法模型
# %%
# 乘法模型：y = T × S × I，预测 36 个月
multiplicative = fit_predict(df["y"], df["ds"], model="multiplicative")
forecast_mul = multiplicative["fc"]
show(forecast_mul[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(5))
save_table(forecast_mul, f"{PREFIX}_乘法模型预测")
print(f"乘法模型：趋势斜率 {multiplicative['slope']:.3f}/月，相对残差标准差 {multiplicative['resid_std']:.3%}")
plot_forecast(multiplicative, "Forecast of Airline Passengers (Multiplicative)", f"{PREFIX}_乘法模型预测图")

# %% [markdown]
# 教材中 Prophet 的 `plot_components` 把趋势、季节与残差分开呈现；这里同样输出分解成分。
# %%
parts = multiplicative["parts"]
fig, axes = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
axes[0].plot(parts["ds"], parts["trend"], color=COLORS[0])
axes[0].set_title("Trend")
axes[1].plot(parts["ds"], parts["seasonal"], color=COLORS[2])
axes[1].set_title("Yearly Seasonality")
axes[2].plot(parts["ds"], parts["resid"], color=GREY)
axes[2].axhline(0, color=ACCENT, lw=1, ls="--")
axes[2].set_title("Residuals (y / (T×S) - 1)")
save_fig(fig, f"{PREFIX}_乘法模型成分分解")

# %% [markdown]
# ### 季节指数对照
# %%
seas_table = pd.DataFrame({
    "month": range(1, 13),
    "加法季节项": additive["seas"].values,
    "乘法季节指数": multiplicative["seas"].values,
})
show(seas_table)
save_table(seas_table, f"{PREFIX}_季节指数", index=False)

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(seas_table["month"], seas_table["乘法季节指数"], marker="o", color=COLORS[1])
ax.axhline(1, color=GREY, ls="--", lw=1)
ax.set_title("Monthly Seasonal Index (Multiplicative)")
ax.set_xlabel("Month")
ax.set_xticks(range(1, 13))
save_fig(fig, f"{PREFIX}_乘法季节指数")

# %% [markdown]
# ### 结论
# %%
last_year = df.tail(12)["y"].sum()
next_year = forecast_mul.set_index("ds").loc[str(df["ds"].max().year + 1), "yhat"].sum()
print(f"最后 12 个月实际合计 {last_year:,.0f}，未来 12 个月乘法模型预测合计 {next_year:,.0f}；"
      f"旺季出现在 7-8 月（季节指数 {seas_table.loc[6, '乘法季节指数']:.3f}、{seas_table.loc[7, '乘法季节指数']:.3f}）。")

# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
