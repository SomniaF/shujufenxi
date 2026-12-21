"""4.2.3 二次规划

用 SciPy 求解教材 qp1.lp 的二次规划案例（替代原 cplex 写法）。
源 notebook：4.2.3二次规划.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch42_二次规划"
use_data("ch42")
fig_n = 1


# %% [markdown]
# ### 二次规划
# %% [markdown]
# qp1.lp：Minimize $[2a^2 + b^2 + a \cdot b] / 2 + a + b$，约束 $a + b = 1,\ a \ge 0,\ b \ge 0$
# %% [markdown]
# 用 scipy.optimize 求解（原教材使用 CPLEX，这里用 SLSQP 等价实现）
# %%
import numpy as np
import pandas as pd
from scipy.optimize import minimize


def objective(v):
    a, b = v
    return 0.5 * (2 * a ** 2 + b ** 2 + a * b) + a + b


res = minimize(
    objective,
    x0=[0.5, 0.5],
    method="SLSQP",
    bounds=[(0, None), (0, None)],
    constraints=[{"type": "eq", "fun": lambda v: v[0] + v[1] - 1}],
)

# 输出结果
print("Status:", res.message)
print("Objective value:", np.round(res.fun, 6))
print("a, b =", np.round(res.x, 6))

result = pd.DataFrame({
    "变量": ["a", "b"],
    "最优取值": np.round(res.x, 6),
})
show(result)
save_table(result, f"{PREFIX}_结果")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
