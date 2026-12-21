"""第8章 列联表分析

分类变量之间的独立性检验：列联表、卡方统计量、p 值与效应量。
源 notebook：列联表分析.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch08_列联表"
use_data("ch08_contingency")
fig_n = 1


# %%
import pandas as pd
accepts =pd.read_csv ( 'accepts.csv' )
cross_table=pd.crosstab(accepts.bankruptcy_ind,accepts.bad_ind, margins=True)
show(cross_table)
save_table(cross_table, f"{PREFIX}_列联表", index=True)
# %%
cross_table_rowpct = cross_table.div(cross_table ["All"] ,axis = 0)
show(cross_table_rowpct)
save_table(cross_table_rowpct.round(4), f"{PREFIX}_行百分比", index=True)
# %%
# 打印结果
from scipy import stats
chi2, p, dof, expected = stats.chi2_contingency(cross_table)
print(
    "chisq = %6.4f\np-value = %6.4f\ndof = %d\nexpected_freq = %s"
    % (chi2, p, dof, expected))

chi_test = pd.DataFrame({
    "统计量": ["卡方值", "p值", "自由度"],
    "取值": [chi2, p, dof],
})
show(chi_test)
save_table(chi_test, f"{PREFIX}_卡方检验")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
