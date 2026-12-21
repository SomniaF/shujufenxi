"""4.2.2 整数规划

用 PuLP 建模求解教材 campaign.lp 的广告投放 0-1 整数规划案例（替代原 cplex 写法）。
源 notebook：4.2.2整数规划.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch42_整数规划"
use_data("ch42")
fig_n = 1


# %% [markdown]
# ### 整数规划
# %% [markdown]
# campaign.lp：9 个项目 × 3 种投放方案，每个项目最多选一种方案，每种方案最多覆盖 3 个项目，
# 目标为收益最大化。收益矩阵（行=项目，列=方案）：
# ```
# [[100 120 90],
#  [50  70  75],
#  [60  75  65],
#  [55  80  75],
#  [75  60  50],
#  [75  65  60],
#  [80  70  75],
#  [65  60  60],
#  [80  110 75]]
# ```
# %% [markdown]
# 用 PuLP 建模（原教材使用 CPLEX，这里用开源求解器 HiGHS 等价实现）
# %%
import numpy as np
import pandas as pd
import pulp

profit = np.array([
    [100, 120, 90],
    [50, 70, 75],
    [60, 75, 65],
    [55, 80, 75],
    [75, 60, 50],
    [75, 65, 60],
    [80, 70, 75],
    [65, 60, 60],
    [80, 110, 75],
])

# x[r, c] 对应 x1..x27：第 r 个项目选择第 c 种方案
prob = pulp.LpProblem("campaign", pulp.LpMaximize)
x = {(r, c): prob.add_variable(f"x{c * 9 + r + 1}", cat="Binary")
     for r in range(9) for c in range(3)}

# 目标函数
prob.setObjective(pulp.lpSum(profit[r, c] * x[r, c] for r in range(9) for c in range(3)))

# r1~r9：每个项目最多选一种方案
for r in range(9):
    prob.addConstraint(pulp.lpSum(x[r, c] for c in range(3)) <= 1, f"r{r + 1}")

# r10~r12：每种方案最多投放 3 个项目
for c in range(3):
    prob.addConstraint(pulp.lpSum(x[r, c] for r in range(9)) <= 3, f"r{10 + c}")

stats = prob.solve(pulp.HiGHS(msg=False))
# %% [markdown]
# 模型求解
# %%
print("Status:", stats.status_str)
print("Max objective value is %s" % stats.objective)
print("Best allocation :")
allocation = np.array([[int(round(x[r, c].varValue)) for c in range(3)] for r in range(9)])
print(allocation)

allocation_df = pd.DataFrame(allocation, columns=["方案1", "方案2", "方案3"],
                             index=[f"项目{i + 1}" for i in range(9)])
show(allocation_df)
save_table(allocation_df, f"{PREFIX}_分配结果", index=True)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
