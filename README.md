# MLPkit

MLPkit (Machine Learning Potential Toolkit) 是一个用于机器学习势（MLP）相关任务的用户友好命令行工具集。

## 简介

MLPkit 旨在提供一个简单易用的界面，用于处理机器学习势相关的各种任务，包括数据处理和结果可视化。该工具包参考了 [VASPKIT](https://vaspkit.com/) 的设计理念，采用交互式分层菜单系统，使得操作更加直观和便捷。

## 功能特性

### 数据处理工具
- **01) XYZ文件拆分工具**: 将多帧XYZ文件按指定比例拆分为训练集和测试集，支持随机打乱
- **02) 原子文件转POSCAR**: 将XYZ/CIF/POSCAR/CONTCAR文件批量转换为POSCAR格式，支持多帧处理和帧范围选择
- **03) VASP OUTCAR转EXYZ格式**: 批量将VASP的OUTCAR文件转换为扩展的XYZ格式，自动检查收敛状态

### 结果可视化工具
- **11) NEP训练结果绘图**: 自动生成NEP（Neural Network Potential）训练和测试结果的可视化图表

### VASP计算工具
- **21) 批量生成VASP计算任务**: 从POSCAR文件批量生成VASP计算所需的INCAR和运行脚本，并自动提交任务（需要qvasp和SLURM环境）
- **22) CIF文件结构缩放**: 对CIF文件进行体积缩放，用于状态方程（EOS）计算，支持批量处理

## 安装

### 依赖要求

- Python 3.6+
- numpy
- matplotlib
- ase (Atomic Simulation Environment)
- rich (用于进度条显示)
- tqdm (用于进度条显示)

**注意**：某些功能可能需要额外依赖：
- qvasp（用于功能21：批量生成VASP计算任务）
- SLURM（用于功能21：批量提交计算任务）

### 安装步骤

1. 克隆仓库：
```bash
git clone https://github.com/yourusername/MLPkit.git
cd MLPkit
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. （可选）使脚本可执行：
```bash
chmod +x mlpkit.py
```

## 使用方法

### 交互式模式

运行主程序进入交互式菜单：

```bash
python mlpkit.py
```

程序会显示一个分层菜单，输入对应的数字即可选择相应功能：

```
===================== 数据处理工具 ======================
01) XYZ文件拆分工具
02) 原子文件转POSCAR（XYZ/CIF/POSCAR）
03) VASP OUTCAR转EXYZ格式
===================== 结果可视化工具 ======================
11) NEP训练结果绘图
===================== VASP计算工具 ======================
21) 批量生成VASP计算任务（POSCAR）
22) CIF文件结构缩放（EOS计算）
======================== Misc Utilities =========================
0)  退出
------------>> 
```

### 功能使用示例

#### 01) XYZ文件拆分工具

1. 运行 `python mlpkit.py`
2. 选择 `01`
3. 按提示输入：
   - XYZ文件路径
   - 输出文件前缀（默认：output）
   - 训练集比例（默认：0.9）

生成的文件：
- `{prefix}_train.xyz`: 训练集
- `{prefix}_test.xyz`: 测试集

#### 02) 原子文件转POSCAR（XYZ/CIF/POSCAR）

1. 运行 `python mlpkit.py`
2. 选择 `02`
3. 按提示输入：
   - 包含原子文件的根目录
   - 输出目录（默认：output）
   - 是否跳过单帧文件（y/n）
   - 帧范围（如 20-50,70-80，留空表示全部）
   - 帧频率（每隔n帧取一帧，默认：1）

功能说明：
- 支持XYZ、CIF、POSCAR、CONTCAR格式
- 自动查找目录下的所有原子文件
- 多帧XYZ文件会为每帧创建独立的POSCAR文件夹
- 支持按帧范围和频率选择

#### 03) VASP OUTCAR转EXYZ格式

1. 运行 `python mlpkit.py`
2. 选择 `03`
3. 按提示输入：
   - OUTCAR文件所在目录（默认：alloutcar）
   - 输出XYZ文件名（默认：train.xyz）
   - NELM值用于收敛检查（默认：60）

功能说明：
- 自动检查OUTCAR文件的收敛状态
- 只转换已收敛的计算结果
- 支持多进程并行处理
- 输出统计信息（收敛/未收敛/错误文件列表）

#### 11) NEP训练结果绘图

1. 确保当前目录包含以下NEP输出文件：
   - `loss.out`
   - `energy_test.out`
   - `energy_train.out`
   - `force_test.out`
   - `force_train.out`
   - `virial_test.out`
   - `virial_train.out`
   - `nep.restart`

2. 运行 `python mlpkit.py`
3. 选择 `11`
4. 程序会自动生成以下图表：
  - `test_result.jpg`: 测试集结果对比图
  - `train_result.jpg`: 训练集结果对比图
  - `Histogram.jpg`: 参数分布直方图

#### 21) 批量生成VASP计算任务（POSCAR）

1. 运行 `python mlpkit.py`
2. 选择 `21`
3. 按提示输入包含POSCAR文件的目录

功能说明：
- 自动为每个POSCAR目录生成INCAR和运行脚本
- 使用qvasp命令生成POTCAR文件
- 自动提交SLURM任务
- 支持多进程并行处理

**注意**：此功能需要qvasp命令和SLURM环境。

#### 22) CIF文件结构缩放（EOS计算）

1. 运行 `python mlpkit.py`
2. 选择 `22`
3. 按提示输入：
   - CIF文件目录（默认：cifs）
   - 输出目录（默认：cifs_scaled_structure）

功能说明：
- 对CIF文件进行体积缩放（0.90-1.10，步长0.02）
- 每个缩放比例生成独立的POSCAR文件
- 输出处理日志和摘要CSV文件
- 支持多进程并行处理

## 项目结构

```
MLPkit/
├── mlpkit.py          # 主程序入口
├── src/
│   ├── __init__.py              # 包初始化文件
│   ├── split_xyz.py             # XYZ文件拆分工具
│   ├── nep_plot.py              # NEP结果绘图工具
│   ├── xyz2poscars4.py          # 原子文件转POSCAR工具
│   ├── vasp2exyz_conv_multi.py  # VASP OUTCAR转EXYZ工具
│   ├── start_poscars_multi.py   # 批量生成VASP计算任务
│   └── cifs_for_scaled_structure.py  # CIF文件结构缩放工具
├── README.md          # 项目说明文档
├── requirements.txt   # Python依赖
└── .gitignore        # Git忽略文件
```

## 直接使用模块

您也可以直接调用 `src` 目录中的模块：

### split_xyz.py

```bash
python src/split_xyz.py -i input.xyz -p output -r 0.9
```

参数说明：
- `-i, --input`: 输入的XYZ文件路径（必需）
- `-p, --prefix`: 输出文件前缀（默认：output）
- `-r, --ratio`: 训练集比例（默认：0.9）

### nep_plot.py

```bash
python src/nep_plot.py
```

确保当前目录包含所需的NEP输出文件。

## 开发

欢迎贡献代码！如果您想要添加新功能或报告问题，请：

1. Fork 本项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目采用 [MIT License](LICENSE) 许可证。

## 致谢

本项目设计参考了 [VASPKIT](https://vaspkit.com/) 的用户界面设计理念。

## 联系方式

如有问题或建议，请通过以下方式联系：
- 提交 Issue: https://github.com/yourusername/MLPkit/issues
- 邮箱: your.email@example.com

## 更新日志

### v1.0.0 (2024)
- 初始版本发布
- 实现XYZ文件拆分功能
- 实现NEP训练结果绘图功能
- 添加交互式菜单界面

### v1.1.0 (2024)
- 新增原子文件转POSCAR功能（XYZ/CIF/POSCAR）
- 新增VASP OUTCAR转EXYZ格式功能
- 新增批量生成VASP计算任务功能
- 新增CIF文件结构缩放功能（EOS计算）
- 优化菜单结构，增加更多功能分类
