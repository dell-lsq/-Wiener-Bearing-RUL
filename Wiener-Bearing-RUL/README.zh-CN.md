# 滚动轴承剩余寿命预测入门

这个小工具用一条轴承健康指标（HI）序列比较单阶段与两阶段维纳模型。先做模拟复现，再决定指标和阈值是否适合自己的轴承。示例没有使用真实轴承数据。

![模拟轨迹与寿命分位数](examples/demo.svg)

## 在 Windows 运行

1. 解压整个项目，进入能看到 README.md 和 bearing_rul 文件夹的那一层。
2. 在文件资源管理器地址栏输入 powershell 并回车。
3. 逐行执行以下命令。需要 Python 3.10 或更新版本。如果电脑使用 py 启动器，可以将 python 换成 py -3。

```powershell
python --version
python -m bearing_rul demo
python -m unittest discover -s tests -v
python benchmark.py
```

程序只用 Python 标准库。无需安装 NumPy、SciPy，也无需配置 API 密钥。第一次运行可先看以下字段。

| 字段 | 模拟结果 | 解释 |
|---|---:|---|
| observations / as_of | 97 / 100 | 最后观测时刻为 100，中途有 4 个缺测点 |
| stages / change_time | 2 / 60 | 估计从时刻 60 之后进入第二阶段 |
| drifts | 0.00204、0.01537 | 两段中单位时间的平均 HI 增量 |
| sigma | 0.00267 | 共同扩散系数，单位为 HI 除以时间的平方根 |
| bic_gain | 180.92 | 大于 0 时选两阶段，详见模型说明 |
| rul_mean | 23.58 | 从时刻 100 起预计还剩 23.58 个时间单位 |
| rul_p05 / rul_p50 / rul_p95 | 22.22 / 23.56 / 24.99 | 在估计参数固定、末段趋势延续的条件下，剩余时间的三个分位数 |

## 换成自己的数据

每个轴承单独保存一个 UTF-8 CSV，首行严格写成 time,hi。时间递增，HI 越大代表退化越严重。默认至少 17 个观测点。缺测行可略去，原时间戳必须保留。不要把全部寿命序列按最终最大值归一化再做早期预测。

在 MATLAB 中，假设 t 和 hi 分别为等长的时间、健康指标向量，可导出到一个新文件。

```matlab
T = table(t(:), hi(:), 'VariableNames', {'time','hi'});
writetable(T, 'my_hi.csv');
```

先用项目自带 CSV 测试命令，再替换文件名、阈值和观测截止时刻。

```powershell
python -m bearing_rul predict examples/synthetic.csv --threshold 1.2 --until 100
```

阈值 1.2 只适用于此模拟示例。真实数据必须按指标尺度和独立的失效定义设定阈值。输出时间单位与输入一致。当前漂移为负或零、历史已越过阈值、样本不足时，程序会解释原因并停止预测。

## 从 XJTU-SY 原始振动记录提取 RMS

从[数据集作者主页](https://github.com/WangBiaoXJTU/xjtu-sy-bearing-datasets)自行获取数据。每次只处理一个轴承的文件夹，里面应直接包含 1.csv、2.csv 等。每个文件有两列带表头的数据、32768 个采样点。第一列为水平通道，第二列为垂直通道。

```powershell
python -m bearing_rul extract "D:\data\Bearing1_1" --channel horizontal --interval 1 | Out-File -Encoding utf8 -NoClobber rms.csv
```

第一个文件按时刻 0 计。文件间隔为 1 分钟时，上例输出单位为分钟。文件 2 缺失时，文件 3 仍对应时刻 2。请先核对采集间隔和方向，再检查 RMS 是否具有可解释的上升趋势。数据接口仅用模拟文件测试过，尚未验证真实数据精度。

## 怎样读实验结果

200 组强变点模拟均选出两阶段，另 200 组单阶段模拟有 3 组误判。模拟中的 0.677141 是预测均值与理论条件均值之间的平均绝对误差。该数值不能作为真实失效预测精度。模型无法直接处理负载随时间变化产生的漂移变化，也没有在 100–500 rpm 低速条件下验证。

详见[模型与局限](docs/model.md)和[真实数据验证计划](docs/evaluation.md)。
