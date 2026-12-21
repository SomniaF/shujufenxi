"""统一读取 二级教材data/ 下的数据。

教材原始 CSV 有 GBK 编码，项目内已统一转成 UTF-8-SIG；
脚本只依赖 二级教材data/ 中的规范化副本，换机器也能直接运行。
"""
import os
import sys

import pandas as pd

from .config import DATA


def read_csv(rel: str, **kwargs) -> pd.DataFrame:
    return pd.read_csv(DATA / rel, encoding="utf-8-sig", **kwargs)


def read_excel(rel: str, sheet_name=0, **kwargs) -> pd.DataFrame:
    return pd.read_excel(DATA / rel, sheet_name=sheet_name, **kwargs)


def use_data(rel: str):
    """切到指定数据子目录并加入 sys.path，沿用教材 notebook 里的相对路径写法。"""
    d = DATA / rel
    os.chdir(d)
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))
    return d
