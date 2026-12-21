"""第8章 逻辑回归

客户流失预测：逻辑回归建模、优势比解释、混淆矩阵与 ROC/AUC 评估。
源 notebook：逻辑回归.ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 二级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 二级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch08_逻辑回归"
use_data("ch08_logistic")
fig_n = 1


# %% [markdown]
# 变量说明：
# - subscriberID="个人客户的ID"
# - churn="是否流失：1=流失";
# - gender="性别"
# - Age="年龄"
# - edu_class="教育水平"
# - incomeCode="用户居住区域平均收入的代码"
# - duration="在网时长"
# - feton="是否注册飞信"
# - peakMinAv="统计期间内最高单月通话时长"
# - peakMinDiff="统计期间结束月份与开始月份相比通话时长增加数量"
# - posTrend="该用户通话时长是否呈现出上升态势：是=1"
# - negTrend="该用户通话时长是否呈现出下降态势：是=1"
# - nrProm="电话公司营销的数量"
# …（后续说明见原 notebook）
# %%
import os
import numpy as np
from scipy import stats
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt


def coef_table(res, name):
    tab = pd.DataFrame({
        "变量": res.params.index, "系数": res.params.values,
        "标准误": res.bse.values, "z值": res.tvalues.values,
        "p值": res.pvalues.values, "优势比": np.exp(res.params.values),
    })
    show(tab.round(4))
    save_table(tab.round(4), f"{PREFIX}_{name}")
# %% [markdown]
# # 导入数据
# %%
churn = pd.read_csv('telecom_churn.csv')
show(churn.head())
# %%
show(churn.info())
# %% [markdown]
# # 分类变量的相关关系
# %% [markdown]
# ## 交叉表
# %%
# normalize=False默认计算频数
cross_table = pd.crosstab(churn.posTrend, churn.churn, margins=True)
show(cross_table)
# %%
def percConvert(ser):
    return ser/float(ser.iloc[-1])

show(cross_table.apply(percConvert, axis = 1))
# %%
show(544/1644)
# %% [markdown]
# ## 卡方检验
# %%
#列联表的卡方独立性检验：显著，说明二者存在相关关系
print('''chisq = %6.4f
p-value = %6.4f
dof = %i
expected_freq = %s'''  %stats.chi2_contingency(cross_table.iloc[:2, :2]))
# %% [markdown]
# # 一元逻辑回归
# %% [markdown]
# ## 划分训练集与测试集
# %%
#在网时长与是否流失
churn.plot(x='duration', y='churn', kind='scatter');
# %%
# 随机抽样，建立训练集与测试集
train = churn.sample(frac=0.7, random_state=666)
test = churn[~ churn.index.isin(train.index)]
print(' 训练集样本量: %i \n 测试集样本量: %i' %(len(train), len(test)))
# %% [markdown]
# ## 建立模型
# %%
#建模
lg = smf.logit('churn ~ duration', train).fit()
lg.summary()
coef_table(lg, "一元模型系数")
# %% [markdown]
# ## 模型预测
# %%
#预测（概率）
train['proba'] = lg.predict(train)
test['proba'] = lg.predict(test)
# %%
show(test[['churn','proba']].head())
# %% [markdown]
# ## 模型评估
# %%
import sklearn.metrics as metrics
# %%
#设置阈值
test['prediction'] = (test['proba'] > 0.3).astype('int')
# %%
show(test[['churn','prediction']].head(10))
# %%
#混淆矩阵
show(pd.crosstab(test.churn, test.prediction, margins=True))
# %%
#计算准确率
acc = sum(test['prediction'] == test['churn']) /len(test)
print('The accurancy is %.2f' %acc)
# %%
#ROC曲线
for i in np.arange(0.1, 0.9, 0.1):
    prediction = (test['proba'] > i).astype('int')
    confusion_matrix = pd.crosstab(prediction,test.churn,
                                   margins = True)
    precision = confusion_matrix.loc[0, 0] /confusion_matrix.loc['All', 0]
    recall = confusion_matrix.loc[0, 0] / confusion_matrix.loc[0, 'All']
    Specificity = confusion_matrix.loc[1, 1] /confusion_matrix.loc[1,'All']
    f1_score = 2 * (precision * recall) / (precision + recall)
    print('threshold: %s, precision: %.2f, recall:%.2f ,Specificity:%.2f , f1_score:%.2f'%(i, precision, recall, Specificity,f1_score))
# %%
fpr_test, tpr_test, th_test = metrics.roc_curve(test.churn, test.proba)
fpr_train, tpr_train, th_train = metrics.roc_curve(train.churn, train.proba)

plt.figure(figsize=[3, 3])
plt.plot(fpr_test, tpr_test, 'b--')
plt.plot(fpr_train, tpr_train, 'r-')
plt.title('ROC curve')
fig_n = show_all(PREFIX, fig_n)
# %%
auc_uni = metrics.auc(fpr_test, tpr_test)
print('AUC = %.4f' % auc_uni)
# %%
#最优阈值（约登指数）
show(th_test[(tpr_test - fpr_test).argmax()])
# %% [markdown]
# # 多元逻辑回归
# %% [markdown]
# ## 特征选择
# %% [markdown]
# ### 连续变量选择
# %% [markdown]
# 前向回归、后向回归、逐步回归：
# - 前向回归：Y和每个X做回归，选择解释力度最高的（R方、p_value、AIC、BIC），第一个变量进入回归方程，进行F检验和t检验，同时计算残差平方和s1，通过检验则保留；引入第二个变量，重新构建方程与检验，计算残差平方和s2，比较s1与s2，s1-s2（偏回归平方和）
# - 后向回归：与前向回归相反，所有变量一次进入，进行检验，根据偏回归平方和逐个剔除
# - 逐步回归：结合两者，变量一个个进入，引入新变量要进行检验，通过才加入，引入新变量后要对原变量重新进行检验，一旦不显著则剔除
# %%
# model = smf.glm(
#         formula=formula, data=data,
#         family=sm.families.Binomial(sm.families.links.logit)
#     ).fit()
# %%
#向前法
def forward_select(data, response):
    remaining = set(data.columns)
    remaining.remove(response)
    selected = []
    current_score, best_new_score = float('inf'), float('inf')
    while remaining:
        aic_with_candidates=[]
        for candidate in remaining:
            formula = "{} ~ {}".format(
                response,' + '.join(selected + [candidate]))
            aic = smf.logit(
                formula=formula, data=data).fit().aic
            aic_with_candidates.append((aic, candidate))
        aic_with_candidates.sort(reverse=True)
        best_new_score, best_candidate=aic_with_candidates.pop()
        if current_score > best_new_score:
            remaining.remove(best_candidate)
            selected.append(best_candidate)
            current_score = best_new_score
            print ('aic is {},continuing!'.format(current_score))
        else:
            print ('forward selection over!')
            break

    formula = "{} ~ {} ".format(response,' + '.join(selected))
    print('final formula is {}'.format(formula))
    model = smf.logit(formula=formula, data=data).fit()
    return(model)
# %%
#只有连续变量可以通过逐步回归进行筛选
candidates = ['churn','duration','AGE','incomeCode','nrProm','peakMinAv','peakMinDiff','call_10086']
data_for_select = train[candidates]
# %%
lg_m1 = forward_select(data=data_for_select, response='churn')
lg_m1.summary()
coef_table(lg_m1, "前向选择模型系数")
# %%
print(f'原来有 {len(candidates)-1} 个变量')
print(f'筛选剩下 {len(lg_m1.params.index.tolist())} 个(包含 intercept 截距项)。')
# %% [markdown]
# ### 分类变量选择
# %% [markdown]
# 解决方案：
# - 逐一根据显著性测试
# - 使用sklearn中的决策树等方法筛选变量，但是多分类变量需要事先进行变量概化
# - 使用WOE转换，多分类变量也需要事先进行概化，使用scorecardpy包中的woe算法可以自动进行概化
# %%
class_col = ['posTrend','prom','edu_class','feton','curPlan','avgplan','gender','negTrend','planChange','posPlanChange','negPlanChange']
for i in class_col:
    tab = pd.crosstab(churn[i], churn.churn)
    print(i,''' p-value = %6.4f'''  %stats.chi2_contingency(tab)[1])
# %% [markdown]
# ## 模型建立
# %%
formula = '''churn ~ duration + AGE +  incomeCode + peakMinDiff + call_10086 +C(edu_class) +C(feton)+ C(posTrend) + C(negTrend) + C(curPlan) + C(avgplan) + C(gender)'''
lg_m = smf.logit(formula=formula, data=train).fit()
lg_m.summary()
coef_table(lg_m, "多元模型系数")
# %% [markdown]
# ## 模型预测
# %%
train['proba'] = lg_m.predict(train)
test['proba'] = lg_m.predict(test)
# %%
show(test[['churn','proba']].head(10))
# %% [markdown]
# ## 模型评估
# %%
#混淆矩阵（阈值）
test['prediction'] = (test['proba'] > 0.5).astype('int')
show(pd.crosstab(test.churn, test.prediction, margins=True))
# %%
#准确率
acc_m = sum(test['prediction'] == test['churn']) /len(test)
print('The accurancy is %.2f' %acc_m)
# %%
#ROC曲线
for i in np.arange(0.1, 0.9, 0.1):
    prediction = (test['proba'] > i).astype('int')
    confusion_matrix = pd.crosstab(prediction,test.churn,
                                   margins = True)
    precision = confusion_matrix.loc[0, 0] /confusion_matrix.loc['All', 0]
    recall = confusion_matrix.loc[0, 0] / confusion_matrix.loc[0, 'All']
    Specificity = confusion_matrix.loc[1, 1] /confusion_matrix.loc[1,'All']
    f1_score = 2 * (precision * recall) / (precision + recall)
    print('threshold: %s, precision: %.2f, recall:%.2f ,Specificity:%.2f , f1_score:%.2f'%(i, precision, recall, Specificity,f1_score))
# %%
fpr_test, tpr_test, th_test = metrics.roc_curve(test.churn, test.proba)
fpr_train, tpr_train, th_train = metrics.roc_curve(train.churn, train.proba)

plt.figure(figsize=[3, 3])
plt.plot(fpr_test, tpr_test, 'b--')
plt.plot(fpr_train, tpr_train, 'r-')
plt.title('ROC curve')
fig_n = show_all(PREFIX, fig_n)
# %%
auc_multi = metrics.auc(fpr_test, tpr_test)
print('AUC = %.4f' % auc_multi)
# %%
#最优阈值
show(th_test[(tpr_test - fpr_test).argmax()])
# %%
test['prediction'] = (test['proba'] > 0.456).astype('int')
final_cm = pd.crosstab(test.churn, test.prediction, margins=True)
show(final_cm)
save_table(final_cm, f"{PREFIX}_最终混淆矩阵", index=True)
# %% [markdown]
# ## 模型优化
# %%
# 方差膨胀因子检测
def vif(df, col_i):
    from statsmodels.formula.api import ols

    cols = list(df.columns)
    cols.remove(col_i)
    cols_noti = cols
    formula = col_i + '~' + '+'.join(cols_noti)
    r2 = ols(formula, df).fit().rsquared
    return 1. / (1. - r2)
# %%
exog = train[candidates].drop(['churn'], axis=1)
for i in exog.columns:
    print(i, '\t', vif(df=exog, col_i=i))
# %%
#分类变量的相关性检验
#最终模型的显著性检验

eval_table = pd.DataFrame({
    "模型": ["一元逻辑回归(duration)", "多元逻辑回归"],
    "判别阈值": [0.3, 0.5],
    "测试集准确率": [acc, acc_m],
    "测试集AUC": [auc_uni, auc_multi],
})
show(eval_table.round(4))
save_table(eval_table.round(4), f"{PREFIX}_模型评估对比")


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
