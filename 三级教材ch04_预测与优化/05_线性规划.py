"""4.2.1 线性规划

用 PuLP 建模求解教材 productivity.lp 的生产计划线性规划案例（替代原 cplex 写法）。
源 notebook：4.2.1线性规划.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch42_线性规划"
use_data("ch42")
fig_n = 1


# %% [markdown]
# ### 线性规划
# %% [markdown]
# productivity.lp 模型：
#  Maximize $50 x_1 + 100 x_2$
#  r1: $x_1 + x_2 <= 300$
#  r2: $2 x_1 + x_2 <= 400$
#  r3: $x_2 <= 250$
#  Bounds: $x_1, x_2 >= 0$
# %% [markdown]
# 用 PuLP 建模（原教材使用 CPLEX，需商业许可，这里用开源求解器 HiGHS 等价实现）
# %%
import pandas as pd
import pulp

prob = pulp.LpProblem("productivity", pulp.LpMaximize)
x1 = prob.add_variable("x1", lowBound=0)
x2 = prob.add_variable("x2", lowBound=0)

# 目标函数：最大化产量贡献
prob.setObjective(50 * x1 + 100 * x2)

# 约束条件（与 productivity.lp 一一对应）
prob.addConstraint(x1 + x2 <= 300, "r1")
prob.addConstraint(2 * x1 + x2 <= 400, "r2")
prob.addConstraint(x2 <= 250, "r3")

stats = prob.solve(pulp.HiGHS(msg=False))
# %% [markdown]
# 模型求解
# %%
print("Status:", stats.status_str)
print("Max objective value is %s" % stats.objective)
print("Best Productivety is %s" % [x1.varValue, x2.varValue])

result = pd.DataFrame({
    "变量": ["x1", "x2"],
    "最优取值": [x1.varValue, x2.varValue],
})
show(result)
save_table(result, f"{PREFIX}_结果")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
