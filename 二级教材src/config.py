"""项目公共配置：路径、中文字体、配色与图表/表格输出。

教材为《CDA 二级认证教材：量化策略分析》，原案例以 Jupyter Notebook 呈现；
迁移后的脚本统一把图落到 二级教材outputs/figures、表落到 二级教材outputs/tables。
"""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "二级教材data"
FIG = ROOT / "二级教材outputs" / "figures"
TAB = ROOT / "二级教材outputs" / "tables"

for _d in (FIG, TAB):
    _d.mkdir(parents=True, exist_ok=True)

COLORS = [
    "#2E5E8C", "#E08A3C", "#4E9A7A", "#B5525A",
    "#7A6FA8", "#8C7A5E", "#5C8FA8", "#A8A05C",
]
ACCENT = "#C0392B"
GREY = "#8A8F98"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"],
    "axes.unicode_minus": False,
    "figure.dpi": 110,
    "savefig.dpi": 160,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#C9CDD3",
    "axes.linewidth": 0.9,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.color": "#E3E6EA",
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "legend.frameon": False,
    "legend.fontsize": 9.5,
})


def save_fig(fig: plt.Figure, name: str, tight: bool = True) -> Path:
    if tight:
        fig.tight_layout()
    path = FIG / f"{name}.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  图 -> 二级教材outputs/figures/{name}.png")
    return path


def save_table(df: pd.DataFrame, name: str, index: bool = False) -> Path:
    path = TAB / f"{name}.csv"
    df.to_csv(path, index=index, encoding="utf-8-sig")
    print(f"  表 -> 二级教材outputs/tables/{name}.csv")
    return path


def show_all(prefix: str, start: int = 1) -> int:
    """保存当前所有打开的图（替代 notebook 里的 plt.show()），返回下一个编号。"""
    n = start
    for num in list(plt.get_fignums()):
        save_fig(plt.figure(num), f"{prefix}_fig{n:02d}")
        n += 1
    plt.close("all")
    return n


def show(x):
    """在脚本模式下呈现 notebook 单元格末尾的表达式结果。"""
    if isinstance(x, pd.DataFrame):
        with pd.option_context("display.max_rows", 30, "display.max_columns", 20, "display.width", 160):
            print(x)
    elif isinstance(x, pd.Series):
        with pd.option_context("display.max_rows", 30, "display.width", 160):
            print(x)
    elif x is None or hasattr(x, "savefig") or hasattr(x, "figure"):
        return x
    else:
        print(x)
    return x
