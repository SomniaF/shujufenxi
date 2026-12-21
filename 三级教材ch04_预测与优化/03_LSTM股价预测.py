"""4.1.3 股价预测（LSTM）

用 PyTorch LSTM 对谷歌股价序列做滑动窗口建模与预测。
源 notebook：4.1.3股价预测(LSTM).ipynb
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from 三级教材src.config import COLORS, ACCENT, GREY, save_fig, save_table, show_all, show, plt
from 三级教材src.io_utils import use_data, read_csv, read_excel

PREFIX = "ch41_LSTM"
use_data("ch41")
fig_n = 1


# %% [markdown]
# ## 读取 Google 股价
# %%
import pandas as pd
googl = pd.read_csv('google_stock_prics.csv')
show(googl.head())
# %% [markdown]
# ## 将数据分为训练与测试数据集
# %%
data_length = len(googl)                 # 序列长度
train_size = 0.8                         # 训练集比例
cutoff = round(data_length * train_size) # 序列切分点

# 选择`Open`, `Close` 两列，划分训练集测试集
train = googl.iloc[:cutoff, 3:5]
test = googl.iloc[cutoff:, 3:5]

print("Train shape:", train.shape, "\nTest shape:", test.shape)
# %% [markdown]
# ## 资料标准化
# %%
from sklearn.preprocessing import MinMaxScaler

# 训练集极差标准化
scaler = MinMaxScaler(feature_range=(0, 1))
train_scaled = scaler.fit_transform(train)

# 测试集标准化用训练集的极差
test_scaled = scaler.transform(test)
# %%
import numpy as np

def process_ts(ts, timesteps=4):
    """
    ts: numpy.array 2D
    timesteps: 用于预测的序列步长
    returns: `x` with shape [n_samples, timesteps, features]
             `y` with shape [n_samples, features]
    """
    feature_dims = ts.shape[1]
    x, y = [], []
    for i in range(timesteps, len(ts)):
        x.append(ts[i - timesteps: i,])
        y.append(ts[i:i + 1, ])

    # 堆叠列表中的array
    x, y = np.vstack(x), np.vstack(y)
    # x转换维度为[n_samples, timesteps, features]
    x = x.reshape((-1, timesteps, feature_dims))
    # y转换维度为[samples, features]
    y = y.reshape((-1, feature_dims))
    return x, y
# %%
timesteps = 60

train_data, train_target = process_ts(train_scaled, timesteps=timesteps)
test_data, test_target = process_ts(test_scaled, timesteps=timesteps)
print(train_data[:2])
print("-" * 20)
print(train_target[:2])
# %% [markdown]
# ## 建构LSTM神经网路
# %% [markdown]
# 原教材使用 TensorFlow/Keras，这里用 PyTorch 等价实现：两层 LSTM(32) + Dropout(0.2) + 全连接输出
# %%
import torch
import torch.nn as nn

print(torch.__version__)
# %%
torch.manual_seed(42)

feature_dims = train.shape[1]


class LSTMRegressor(nn.Module):
    def __init__(self, input_size, hidden_size=32, num_layers=2, dropout=0.2):
        super().__init__()
        self.lstm = nn.LSTM(input_size=input_size, hidden_size=hidden_size,
                            num_layers=num_layers, batch_first=True, dropout=dropout)
        self.fc = nn.Linear(hidden_size, input_size)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])


regressor = LSTMRegressor(feature_dims)
print(regressor)
# %% [markdown]
# ## 训练LSTM
# %%
# 选用MSE损失，adam优化器，编译模型
criterion = nn.MSELoss()
optimizer = torch.optim.Adam(regressor.parameters())

x_train_t = torch.tensor(train_data, dtype=torch.float32)
y_train_t = torch.tensor(train_target, dtype=torch.float32)
x_val_t = torch.tensor(test_data, dtype=torch.float32)
y_val_t = torch.tensor(test_target, dtype=torch.float32)

# 训练
history = {"loss": [], "val_loss": []}
epochs = 100              # 全量数据训练一次为一个epoch
batch_size = 16           # 批量梯度下降中的批大小
n_samples = len(x_train_t)

for epoch in range(epochs):
    regressor.train()
    total_loss = 0.0
    for start in range(0, n_samples, batch_size):
        xb = x_train_t[start:start + batch_size]
        yb = y_train_t[start:start + batch_size]
        optimizer.zero_grad()
        loss = criterion(regressor(xb), yb)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * len(xb)
    train_loss = total_loss / n_samples

    regressor.eval()
    with torch.no_grad():
        val_loss = criterion(regressor(x_val_t), y_val_t).item()

    history["loss"].append(train_loss)
    history["val_loss"].append(val_loss)
# %% [markdown]
# ## 评估模型在测试数据集的表现
# %%
import matplotlib.pyplot as plt

fig = plt.figure(figsize=[10, 5])
ax = plt.subplot()
ax.plot(history['loss'], 'b-', label='train')
ax.plot(history['val_loss'], 'r--', label='test')
# ax.set_yscale('log')   # 纵轴使用对数坐标
plt.title('Change in Loss ', fontsize=15)
plt.ylabel('loss', fontsize=15)
plt.xlabel('epoch', fontsize=15)
plt.legend(fontsize=15)
fig_n = show_all(PREFIX, fig_n)
# %%
from sklearn.metrics import mean_absolute_error

# 预测 -> "反标准化"
regressor.eval()
with torch.no_grad():
    test_predict = regressor(x_val_t).numpy()
test_predict = scaler.inverse_transform(test_predict)
# 评估平均绝对误差
test_mae = mean_absolute_error(test_predict[:, 0], test.iloc[timesteps:, -1])

# 选定基线模型：使用前一天的收盘价作为第二天收盘价的预测，评估MSE
dummy_mae = mean_absolute_error(test.iloc[timesteps:-1, -1], test.iloc[timesteps + 1:, -1])
print("Mean absolute error : %.2f" %(test_mae))
print("Dummy MSE: %.2f" %(dummy_mae))
# %%
plt.figure(figsize=(10, 5))
plt.plot(test.values[timesteps:, 1], "b-", label='Google Stock Price')
plt.plot(test_predict[:, 0],"r--", label='Predict Price')
plt.title('Google Stock Price Prediction', fontsize=15)
plt.xlabel('Time', fontsize=15)
plt.ylabel('Google Stock Price', fontsize=15)
plt.legend(fontsize=15)
fig_n = show_all(PREFIX, fig_n)


# 保存结尾仍未展示的图
fig_n = show_all(PREFIX, fig_n)
