"""第4章 数据整合和数据清洗

pandas 读写、选取、清洗、合并与透视的入门操作，对应教材第 4 章的数据处理练习。
源 notebook：第4章  数据整合和数据清洗.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch04_数据清洗"
use_data("ch04")
fig_n = 1


# %% [markdown]
# 1.1.1读取数据
# %%
import pandas as pd
csv = pd.read_csv('sample.csv')
show(csv)
# %%
csv = pd.read_csv('sample.csv',\
                   usecols=['id','name'],\
                   nrows=2) #读取'id'和'name'两列，仅读取前两行
show(csv)
# %%
csvs = pd.read_csv('data/big.csv',chunksize=900)
for i in csvs:
    print (i.shape)
# %%
csvs = pd.read_csv('data/big.csv',chunksize=900)
dat = pd.concat(csvs,ignore_index=True)
show(dat.shape)
# %%
csv = pd.read_csv('sample.csv',
                  na_values='99999')
show(csv)
# %%
csv = pd.read_csv('sample.csv',
                  encoding='utf-8')
show(csv)
# %%
show(csv.to_csv('write.csv',encoding='utf-8',index=False))
# %% [markdown]
# 1.2.1 行列操作
# %%
import numpy as np
import pandas as pd
np.random.seed(0) #为保证代码每次运行都能得到相同的一组数据，设置随机数种子
sample = pd.DataFrame(np.random.randn(4,5)
                     ,columns=list("abcde")
                     )
show(sample)
# %%
show(sample['a'])
# %%
show(sample.iloc[:,0])
# %%
show(sample.loc[:,"a"])
# %%
show(sample[['a']])
# %%
show(sample.loc[:1,:"b"])
# %%
show(sample.iloc[0:2,0:2])
# %%
sample['new_col'] = sample['a'] - sample['b']
show(sample)
# %%
show(sample.assign(new_col2 = sample['a'] - sample['b'],
                  new_col3 = sample['a'] + sample['b']))
# %%
show(sample.drop(columns='a'))
# %%
show(sample.drop(columns=['a','b']))
# %% [markdown]
# 1.2.2 条件查询
# %%
sample =pd.DataFrame({'group':[1,1,1,2,1,2]
                      ,'name':['Bob','Lindy','Mark','Miki','Sully','Rose']
                      ,'score':[98,78,87,77,65,67]
                      ,})
show(sample)
# %%
show(sample.score > 70)
# %%
show(sample[sample.score > 70])
# %%
show(sample[(sample.score > 70) & (sample.group ==1)])
# %%
show(sample[~(sample.group ==1)])
# %%
show(sample[(sample.group ==2) | (sample.group ==1)])
# %%
show(sample.query('score > 90'))
# %%
show(sample.query('(group ==2) |(group == 1)'))
# %%
# sample[sample['score'].between(70,80),inclusive=True]
show(sample[sample['score'].between(70, 80, inclusive='both')])
# %%
show(sample[sample['name'].isin(['Bob','Lindy'])])
# %%
show(sample[sample['name'].str.contains('[M]+')])
# %% [markdown]
# 1.2.3 横向连接
# %%
df1 = pd.DataFrame({ 'col1':['a','b','c'],
                     'id':[1,2,3],
                   })
df2 = pd.DataFrame({ 'col2':['d','e'],
                    'id':[4,3],
                   })
# %%
show(df1)
# %%
show(df2)
# %%
show(df1.merge(df2,how='inner',on='id'))
# %%
show(df1.merge(df2,how='inner',left_on='id',right_on='id'))
# %%
show(df1.merge(df2,how='left',on='id'))
# %%
show(df1.merge(df2,how='right',on='id'))
# %%
show(df1.merge(df2,how='outer',on='id'))
# %%
df1 = pd.DataFrame({'id1':[1,2,3],
                    'col1':['a','b','c']},
                  index = [1,2,3])
df2 = pd.DataFrame({'id2':[1,2,3],
                    'col2':['aa','bb','cc']},
                  index = [1,3,2])
# %%
show(df1)
# %%
show(df2)
# %%
show(pd.concat([df1,df2],axis=1))
# %%
show(df1.join(df2))
# %% [markdown]
# 1.2.4 纵向合并
# %%
df1 = pd.DataFrame({'id':[1,1,1,2,3,4,6],
                    'col':['a','a','b','c','v','e','q']})
df2 = pd.DataFrame({'id':[1,2,3,3,5],
                    'col':['x','y','z','v','w']})
# %%
show(df1)
# %%
show(df2)
# %%
show(pd.concat([df1,df2],ignore_index=True,axis=0))
# %%
show(pd.concat([df1,df2],ignore_index=True).drop_duplicates())
# %%
df3 = df1.rename(columns = {'col':'new_col'})
show(df3)
# %%
show(pd.concat([df1,df3],ignore_index=True).drop_duplicates())
# %% [markdown]
# 1.2.5 排序
# %%
sample=pd.DataFrame({'group':[1,1,1,2,1,2],
                    'name':['Bob','Lindy','Mark','Miki','Sully','Rose'],
                    'score':[98,78,87,77,77,np.nan],
                    })
show(sample)
# %%
show(sample.sort_values('score',ascending=False,na_position='last'))
# %%
show(sample.sort_values(['group','score']))
# %% [markdown]
# 1.2.6 分组汇总
# %%
sample = pd.DataFrame({"name":['Bob','Lindy','Mark','Miki','Sully','Rose']
                        ,"class":[1,1,1,2,1,2]
                        ,"grade":[1,1,1,2,2,2]
                        ,"chinese":[88,78,86,56,77,54]
                        ,"math":[98,78,87,77,77,np.nan]
                        })
show(sample)
# %%
show(sample.groupby('grade')[['math']].max())
# %%
show(sample.groupby(['grade','class'])[['math']].mean())
# %%
show(sample.groupby(['grade']) [['math','chinese']].mean())
# %%
show(sample.groupby('class')['math'].agg(['mean','min','max']))
# %%
df = sample.groupby(['grade','class']) [['math','chinese']].agg(['min','max'])
show(df)
# %%
show(df['math']['min'])
# %%
show(df.loc[:,('math','min')])
# %%
show(df.loc[(2,2),('math','min')])
# %% [markdown]
# 1.2.7 拆分列
# %%
table = pd.DataFrame({ 'Monetary':[3608,420,1894,3503,4567],
                        'cust_id':[10001,10001,10002,10002,10003],
                        'type':['Normal','Special_offer',\
                        'Normal','Special_offer','Special_offer']
                     })
show(table)
# %%
show(pd.pivot_table(table,index='cust_id',columns='type',values='Monetary'))
# %%
show(pd.pivot_table(table,index='cust_id',columns='type',values='Monetary',
        fill_value=0,aggfunc='sum'))
# %% [markdown]
# 1.2.8 赋值与条件赋值
# %%
sample = pd.DataFrame({'name':['Bob','Lindy','Mark',
        'Miki','Sully','Rose'],
        'score':[99,78,999,77,77,np.nan],
        'group':[1,1,1,2,1,2],})
show(sample)
# %%
show(sample.score.replace(999,np.nan))
# %%
show(sample.replace({'score':{999:np.nan},
                'name':{'Bob':np.nan}}))
# %%
show(sample)
# %%
def transform(row):
    if row['group'] == 1:
        return ('class1')
    elif row['group'] == 2:
        return ('class2')

show(sample.apply(transform,axis=1))
# %%
show(sample.assign(class_n = sample.apply(transform,axis=1)))
# %%
sample = sample.copy()
sample.loc[sample.group==1,'class_n']='class1'
sample.loc[sample.group==2,'class_n']='class2'
show(sample)
# %% [markdown]
# 1.3.1 重复值处理
# %%
sample = pd.DataFrame({'group':[1,1,1,2,1,2],
                        'id':[1,1,1,3,4,5],
                       'name':['Bob','Bob','Mark','Miki','Sully','Rose'],
                       'score':[99,99,87,77,77,np.nan],
                       })
show(sample)
# %%
show(sample[sample.duplicated()])
# %%
show(sample.drop_duplicates())
# %%
show(sample.drop_duplicates('id'))
# %% [markdown]
# 1.3.2 缺失值处理
# %%
sample = pd.DataFrame({'group':[1,1,np.nan,2,1,np.nan],
                        'id':[1,1,1,3,4,np.nan],
                       'name':['Bob','Bob','Mark','Miki','Sully',np.nan],
                       'score':[99,np.nan,87,77,77,np.nan],
                       })
show(sample)
# %%
show(sample.apply(lambda col:sum(col.isnull())/col.size))
# %%
show(sample.score.fillna(sample.score.mean()))
# %%
show(sample.score.fillna(sample.score.median()))
# %%
show(sample.score.isnull())
# %%
show(sample.score.isnull().apply(int))
# %% [markdown]
# 1.3.3 噪声值处理
# %%
def cap(x,quantile=[0.01,0.99]):
    """盖帽法处理异常值
    Args：
        x：pd.Series列，连续变量
        quantile：指定盖帽法的上下分位数范围
    """

# 生成分位数
    Q01,Q99=x.quantile(quantile).values.tolist()

# 替换异常值为指定的分位数
    if Q01 > x.min():
        x = x.copy()
        x.loc[x<Q01] = Q01

    if Q99 < x.max():
        x = x.copy()
        x.loc[x>Q99] = Q99

    return(x)
# %%
sample = pd.DataFrame({'normal':np.random.randn(1000)})
show(sample.hist(bins=50))
# %%
new = sample.apply(cap,quantile=[0.01,0.99])
show(new.hist(bins=50))
# %%
np.random.seed(0)
sample =pd.DataFrame({'normal':np.random.randn(10)})
show(sample)
# %%
show(pd.cut(sample.normal,5))
# %%
show(pd.cut(sample.normal,bins=5,labels=[1,2,3,4,5]))
# %%
show(pd.cut(sample.normal,bins=2,labels=['bad','good']))
# %%
show(sample.normal.quantile([0,0.5,1]))
# %%
show(pd.cut(sample.normal,bins=sample.normal.quantile([0,0.5,1]),
 include_lowest=True))
# %%
show(pd.cut(sample.normal,bins=sample.normal.quantile([0,0.5,1]),labels=['bad','good'],include_lowest=True))


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
