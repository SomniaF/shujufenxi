"""4.3 流程挖掘

用 pm4py 读取事件日志，发现流程模型并分析流程瓶颈。
源 notebook：流程挖掘pm4py.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch43_流程挖掘"
use_data("ch43")
fig_n = 1


# %% [markdown]
# # 模板9-流程挖掘
# %% [markdown]
# # 1、导入IEEE XES格式数据
# %%
##导入IEEE XES格式数据
#IEEE XES是一种存储日志数据的标准格式。
from pm4py.objects.log.importer.xes import importer as xes_importer

log = xes_importer.apply('./running-example.xes')
print(log)
# %%
print('The first trace in the log: \n', log[0])
print('-' * 80)
print('The first event of the first trace: \n', log[0][0])
# %%
show(log[0:2:2][:3])
# %%
print(type(log))
print(type(log[0]))
print(type(log[0][0]))
# %%
print('Length of the log is %d' %(len(log)))
print('Length of the first trace is %d' %(len(log[0])))
print('Length of the first event is %d' %(len(log[0][0])))
# %%
# 导出XES文件
from pm4py.objects.log.exporter.xes import exporter as xes_exporter
show(xes_exporter.apply(log, "./exportedLog.xes"))
# %% [markdown]
# # 2、流程发现和流程监控
# %% [markdown]
# # Directly-Follows Graph和流程监控的演示
# %% [markdown]
# 原教材用 pm4py 的 GraphViz 视图展示直接跟随图（需要本机安装 GraphViz `dot`），
# 这里发现逻辑仍用 pm4py，绘图改用 matplotlib 本地绘制。
# %%
from pm4py.algo.discovery.dfg import algorithm as dfg_discovery
import numpy as np
import pandas as pd


def plot_dfg(dfg, title, name, value_fmt="{:.0f}"):
    edges = []
    for (src, tgt), val in dfg.items():
        if hasattr(val, "total_seconds"):
            val = val.total_seconds()
        edges.append((src, tgt, float(val)))
    acts = sorted({a for s, t, _ in edges for a in (s, t)})
    # 按活动关联的总频次排序后环形布局
    total = {a: sum(v for s, t, v in edges if a in (s, t)) for a in acts}
    acts = sorted(acts, key=lambda a: -total[a])
    n = len(acts)
    angles = np.pi / 2 - np.arange(n) * 2 * np.pi / n
    pos = {a: (float(np.cos(ang)), float(np.sin(ang))) for a, ang in zip(acts, angles)}
    vmax = max(v for _, _, v in edges)

    fig, ax = plt.subplots(figsize=(9, 7))
    for s, t, v in edges:
        x1, y1 = pos[s]
        x2, y2 = pos[t]
        rad = 0.15 if (t, s) in dfg else 0.08
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color=GREY, lw=0.8 + 3.5 * v / vmax,
                            shrinkA=24, shrinkB=24,
                            connectionstyle=f"arc3,rad={rad}", alpha=0.9),
        )
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my, value_fmt.format(v), ha="center", va="center",
                fontsize=9, color=ACCENT,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    for a, (x, y) in pos.items():
        ax.scatter([x], [y], s=2800, color=COLORS[0], edgecolor=GREY, linewidth=1.2, zorder=3)
        ax.text(x, y, a.replace(" ", "\n"), ha="center", va="center", fontsize=8, zorder=4)
    ax.set_title(title, fontsize=13)
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.35, 1.35)
    ax.axis("off")
    save_fig(fig, f"{PREFIX}_{name}")
    plt.close(fig)


dfg = dfg_discovery.apply(log)
plot_dfg(dfg, "Directly-Follows Graph（频次）", "直接跟随图_频次")
dfg_freq = pd.DataFrame(
    [{"source": s, "target": t, "frequency": v} for (s, t), v in dfg.items()]
).sort_values("frequency", ascending=False).reset_index(drop=True)
show(dfg_freq)
save_table(dfg_freq, f"{PREFIX}_直接跟随图_频次")
# %%
#添加流程转换耗时信息
dfg = dfg_discovery.apply(log, variant=dfg_discovery.Variants.PERFORMANCE)
plot_dfg(dfg, "Directly-Follows Graph（平均耗时/秒）", "直接跟随图_性能", value_fmt="{:.0f}")
dfg_perf = pd.DataFrame(
    [{"source": s, "target": t, "seconds": v.total_seconds() if hasattr(v, "total_seconds") else float(v)}
     for (s, t), v in dfg.items()]
).sort_values("seconds", ascending=False).reset_index(drop=True)
show(dfg_perf)
save_table(dfg_perf, f"{PREFIX}_直接跟随图_性能")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
