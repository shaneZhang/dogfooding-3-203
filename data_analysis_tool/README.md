# 数据分析与可视化工具

一个基于Python的数据分析和可视化工具，支持CSV、Excel、JSON等多种数据格式，提供数据处理、统计分析、可视化图表和报表生成等功能。

## 技术栈

- **编程语言**: Python 3.8+
- **数据处理**: pandas, numpy
- **可视化图表**: Matplotlib, Seaborn
- **统计分析**: scipy

## 功能特性

### 1. 数据导入功能
- 支持读取CSV格式文件
- 支持读取Excel格式文件（.xlsx、.xls）
- 支持读取JSON格式文件
- 提供文件路径选择和编码格式设置选项
- 导入前显示数据基本信息（行数、列数、数据类型）

### 2. 数据处理功能
- **数据清洗**: 处理缺失值（删除、填充默认值、均值、中位数）
- **数据类型转换**: 支持数值型、字符串型、日期时间型转换
- **数据筛选**: 按条件过滤数据行（支持多条件组合）
- **数据排序**: 按单列或多列升序/降序排列
- **数据统计**: 计算基本统计量（均值、中位数、最大值、最小值、标准差）
- **数据分组**: 支持GROUP BY分组聚合操作

### 3. 数据分析功能
- **描述性统计分析**: 均值、中位数、标准差、方差、偏度、峰度等
- **相关性分析**: 计算各数值列之间的相关系数（Pearson）
- **分组统计分析**: 按类别分组计算各项指标
- **交叉分析**: 支持两个维度交叉统计
- **异常值检测**: 支持IQR和Z-Score方法
- **分布分析**: 正态性检验等

### 4. 可视化功能
- **折线图**: 展示数据趋势变化
- **柱状图**: 展示分类数据对比
- **饼图**: 展示数据占比分布
- **直方图**: 展示数据分布情况
- **散点图**: 展示两个变量之间的相关性
- **热力图**: 展示相关性矩阵
- **箱线图**: 展示数据分布和异常值
- 支持图表保存为PNG图片文件
- 支持图表标题、坐标轴标签、图例设置

### 5. 报表生成功能
- 自动生成数据分析报告
- 报告包含数据概览、统计分析结果、可视化图表
- 支持将报告导出为文本文件
- 支持导出为Excel文件（多工作表）

### 6. 用户交互
- 提供命令行交互界面
- 支持配置文件方式设置分析参数
- 操作过程有明确的提示信息
- 错误信息清晰易懂

## 安装依赖

```bash
cd data_analysis_tool
pip install -r requirements.txt
```

## 使用方法

### 方式一：交互式命令行界面

```bash
python main.py
```

启动后将显示主菜单，根据提示选择相应功能。

### 方式二：命令行参数

```bash
# 直接加载数据文件
python main.py --data examples/sample_sales_data.csv

# 加载配置文件
python main.py --config config/my_config.json
```

### 方式三：编程接口

```python
from modules.data_loader import DataLoader
from modules.data_processor import DataProcessor
from modules.data_analyzer import DataAnalyzer
from modules.visualizer import Visualizer
from modules.report_generator import ReportGenerator

# 加载数据
loader = DataLoader()
data = loader.load_csv('data.csv')

# 数据处理
processor = DataProcessor(data)
processor.handle_missing_values(strategy='fill_mean')

# 数据分析
analyzer = DataAnalyzer(processor.get_data())
stats = analyzer.descriptive_statistics()
corr = analyzer.correlation_analysis()

# 可视化
visualizer = Visualizer(processor.get_data())
visualizer.histogram('column_name', save_path='output.png')

# 生成报告
report = ReportGenerator(processor.get_data())
report.save_report('analysis_report.txt')
```

## 项目结构

```
data_analysis_tool/
├── config/                 # 配置文件目录
│   └── default_config.json # 默认配置
├── examples/               # 示例文件
│   ├── generate_sample_data.py  # 生成示例数据
│   ├── demo_analysis.py    # 演示脚本
│   ├── sample_sales_data.csv
│   ├── sample_sales_data.xlsx
│   ├── sample_sales_data.json
│   └── sample_employee_data.csv
├── modules/                # 核心模块
│   ├── __init__.py
│   ├── data_loader.py      # 数据导入模块
│   ├── data_processor.py   # 数据处理模块
│   ├── data_analyzer.py    # 数据分析模块
│   ├── visualizer.py       # 可视化模块
│   └── report_generator.py # 报表生成模块
├── output/                 # 输出目录
├── main.py                 # 主程序入口
├── requirements.txt        # 依赖包列表
└── README.md              # 项目说明
```

## 示例数据

项目包含示例数据用于测试和演示：

- `sample_sales_data.csv` - 销售数据（1000行）
- `sample_employee_data.csv` - 员工数据（200行）

运行演示脚本：

```bash
python examples/demo_analysis.py
```

## 配置文件

配置文件示例 (`config/default_config.json`):

```json
{
  "app_name": "数据分析与可视化工具",
  "version": "1.0",
  "default_encoding": "utf-8",
  "output_dir": "reports",
  "chart_settings": {
    "default_figsize": [10, 6],
    "default_dpi": 100,
    "style": "seaborn-v0_8"
  }
}
```

## 兼容性

- 支持Python 3.8及以上版本
- 支持Windows、Mac、Linux三大平台

## 性能

- 单次处理10万行数据响应时间不超过30秒

## 许可证

MIT License
