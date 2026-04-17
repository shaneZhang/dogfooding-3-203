import sys
import os
import yaml
from typing import Optional, Dict, Any

from data_loader import DataLoader
from data_processor import DataProcessor
from data_analyzer import DataAnalyzer
from visualizer import Visualizer
from report_generator import ReportGenerator


class DataAnalysisApp:
    def __init__(self):
        self.loader = DataLoader()
        self.processor: Optional[DataProcessor] = None
        self.analyzer: Optional[DataAnalyzer] = None
        self.visualizer: Optional[Visualizer] = None
        self.reporter: Optional[ReportGenerator] = None
        self.config: Dict[str, Any] = {}
        self.output_dir = 'output'
        
    def print_banner(self):
        banner = """
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║           数据分析与可视化工具 v1.0                        ║
║           Data Analysis & Visualization Tool               ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
        """
        print(banner)

    def print_menu(self):
        menu = """
┌─────────────────────────────────────────────────────────────┐
│                        主菜单                               │
├─────────────────────────────────────────────────────────────┤
│  1. 数据导入                                                │
│  2. 数据处理                                                │
│  3. 数据分析                                                │
│  4. 数据可视化                                              │
│  5. 生成报告                                                │
│  6. 加载配置文件                                            │
│  7. 查看当前数据                                            │
│  0. 退出程序                                                │
└─────────────────────────────────────────────────────────────┘
        """
        print(menu)

    def load_config(self, config_path: str) -> bool:
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
            print(f"✓ 配置文件加载成功: {config_path}")
            return True
        except FileNotFoundError:
            print(f"✗ 配置文件不存在: {config_path}")
            return False
        except yaml.YAMLError as e:
            print(f"✗ 配置文件解析错误: {str(e)}")
            return False

    def run_with_config(self):
        if not self.config:
            print("✗ 请先加载配置文件")
            return
        
        if 'data' in self.config:
            data_config = self.config['data']
            file_path = data_config.get('file_path')
            if file_path:
                self.load_data(file_path, 
                              encoding=data_config.get('encoding', 'utf-8'))
        
        if 'processing' in self.config and self.processor:
            self.apply_processing_config(self.config['processing'])
        
        if 'analysis' in self.config and self.analyzer:
            self.run_analysis_config(self.config['analysis'])
        
        if 'visualization' in self.config and self.visualizer:
            self.run_visualization_config(self.config['visualization'])
        
        if 'report' in self.config and self.reporter:
            self.generate_report_config(self.config['report'])

    def apply_processing_config(self, config: Dict):
        if 'missing_values' in config:
            mv_config = config['missing_values']
            self.processor.handle_missing_values(
                columns=mv_config.get('columns'),
                method=mv_config.get('method', 'drop'),
                fill_value=mv_config.get('fill_value')
            )
            print("✓ 缺失值处理完成")
        
        if 'type_conversion' in config:
            for col, type_info in config['type_conversion'].items():
                self.processor.convert_type(
                    column=col,
                    target_type=type_info.get('type'),
                    date_format=type_info.get('format')
                )
            print("✓ 类型转换完成")
        
        if 'filter' in config:
            filter_config = config['filter']
            self.processor.filter_data(
                conditions=filter_config.get('conditions', {}),
                operator=filter_config.get('operator', 'and')
            )
            print("✓ 数据筛选完成")
        
        if 'sort' in config:
            sort_config = config['sort']
            self.processor.sort_data(
                columns=sort_config.get('columns'),
                ascending=sort_config.get('ascending', True)
            )
            print("✓ 数据排序完成")

    def run_analysis_config(self, config: Dict):
        if config.get('descriptive', False):
            stats = self.analyzer.descriptive_statistics()
            print("\n描述性统计结果:")
            print(stats.to_string())
        
        if config.get('correlation', False):
            corr = self.analyzer.correlation_analysis()
            print("\n相关性分析结果:")
            print(corr.to_string())

    def run_visualization_config(self, config: Dict):
        output_dir = config.get('output_dir', self.output_dir)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        for viz_config in config.get('plots', []):
            plot_type = viz_config.get('type')
            
            try:
                if plot_type == 'histogram':
                    self.visualizer.histogram(
                        column=viz_config.get('column'),
                        bins=viz_config.get('bins', 10),
                        title=viz_config.get('title')
                    )
                elif plot_type == 'scatter':
                    self.visualizer.scatter_plot(
                        x_column=viz_config.get('x'),
                        y_column=viz_config.get('y'),
                        title=viz_config.get('title')
                    )
                elif plot_type == 'bar':
                    self.visualizer.bar_plot(
                        x_column=viz_config.get('x'),
                        y_column=viz_config.get('y'),
                        title=viz_config.get('title')
                    )
                elif plot_type == 'line':
                    self.visualizer.line_plot(
                        x_column=viz_config.get('x'),
                        y_columns=viz_config.get('y', []),
                        title=viz_config.get('title')
                    )
                elif plot_type == 'heatmap':
                    self.visualizer.heatmap(
                        columns=viz_config.get('columns'),
                        title=viz_config.get('title')
                    )
                elif plot_type == 'pie':
                    self.visualizer.pie_chart(
                        column=viz_config.get('column'),
                        title=viz_config.get('title')
                    )
                
                filename = viz_config.get('filename', f'{plot_type}.png')
                filepath = os.path.join(output_dir, filename)
                self.visualizer.save_figure(filepath)
                self.visualizer.close_figure()
                
            except Exception as e:
                print(f"✗ 生成图表失败: {str(e)}")

    def generate_report_config(self, config: Dict):
        output_path = config.get('output_path', 'output/report.txt')
        include_correlation = config.get('include_correlation', True)
        
        report = self.reporter.generate_full_report(
            include_correlation=include_correlation,
            output_path=output_path
        )
        print(f"✓ 报告已生成: {output_path}")

    def load_data(self, file_path: str = None, encoding: str = 'utf-8'):
        if file_path is None:
            file_path = input("请输入文件路径: ").strip()
        
        if not file_path:
            print("✗ 文件路径不能为空")
            return False
        
        try:
            self.loader.load_file(file_path, encoding=encoding)
            
            print("\n" + self.loader.display_info())
            
            data = self.loader.get_data()
            self.processor = DataProcessor(data)
            self.analyzer = DataAnalyzer(data)
            self.visualizer = Visualizer(data)
            self.reporter = ReportGenerator(data)
            
            print("✓ 数据加载成功!")
            return True
            
        except FileNotFoundError as e:
            print(f"✗ 文件未找到: {str(e)}")
            return False
        except ValueError as e:
            print(f"✗ 数据加载错误: {str(e)}")
            return False
        except Exception as e:
            print(f"✗ 未知错误: {str(e)}")
            return False

    def data_import_menu(self):
        print("\n┌─────────────────────────────────────────┐")
        print("│            数据导入菜单                  │")
        print("├─────────────────────────────────────────┤")
        print("│  1. 导入CSV文件                          │")
        print("│  2. 导入Excel文件                        │")
        print("│  3. 导入JSON文件                         │")
        print("│  4. 自动识别文件类型                     │")
        print("│  0. 返回主菜单                           │")
        print("└─────────────────────────────────────────┘")
        
        choice = input("请选择操作: ").strip()
        
        if choice == '0':
            return
        
        file_path = input("请输入文件路径: ").strip()
        encoding = input("请输入编码格式 (默认utf-8): ").strip() or 'utf-8'
        
        try:
            if choice == '1':
                self.loader.load_csv(file_path, encoding=encoding)
            elif choice == '2':
                sheet = input("请输入工作表名称/索引 (默认0): ").strip()
                sheet_name = sheet if sheet else 0
                self.loader.load_excel(file_path, sheet_name=sheet_name)
            elif choice == '3':
                self.loader.load_json(file_path, encoding=encoding)
            elif choice == '4':
                self.loader.load_file(file_path, encoding=encoding)
            else:
                print("✗ 无效选择")
                return
            
            print("\n" + self.loader.display_info())
            
            data = self.loader.get_data()
            self.processor = DataProcessor(data)
            self.analyzer = DataAnalyzer(data)
            self.visualizer = Visualizer(data)
            self.reporter = ReportGenerator(data)
            
            print("✓ 数据加载成功!")
            
        except Exception as e:
            print(f"✗ 错误: {str(e)}")

    def data_processing_menu(self):
        if self.processor is None:
            print("✗ 请先导入数据")
            return
        
        while True:
            print("\n┌─────────────────────────────────────────┐")
            print("│            数据处理菜单                  │")
            print("├─────────────────────────────────────────┤")
            print("│  1. 处理缺失值                           │")
            print("│  2. 数据类型转换                         │")
            print("│  3. 数据筛选                             │")
            print("│  4. 数据排序                             │")
            print("│  5. 查看基本统计                         │")
            print("│  6. 删除重复值                           │")
            print("│  7. 重置数据                             │")
            print("│  0. 返回主菜单                           │")
            print("└─────────────────────────────────────────┘")
            
            choice = input("请选择操作: ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                self._handle_missing_values()
            elif choice == '2':
                self._convert_data_type()
            elif choice == '3':
                self._filter_data()
            elif choice == '4':
                self._sort_data()
            elif choice == '5':
                self._show_statistics()
            elif choice == '6':
                self._drop_duplicates()
            elif choice == '7':
                self.processor.reset_data()
                print("✓ 数据已重置为原始状态")
            else:
                print("✗ 无效选择")

    def _handle_missing_values(self):
        print("\n可用列:", self.processor.get_columns())
        cols = input("输入要处理的列 (逗号分隔，留空处理所有): ").strip()
        columns = [c.strip() for c in cols.split(',')] if cols else None
        
        print("\n处理方法:")
        print("  1. 删除缺失值")
        print("  2. 填充指定值")
        print("  3. 填充均值")
        print("  4. 填充中位数")
        print("  5. 填充众数")
        print("  6. 前向填充")
        print("  7. 后向填充")
        
        method_choice = input("选择处理方法: ").strip()
        methods = {'1': 'drop', '2': 'fill', '3': 'mean', 
                   '4': 'median', '5': 'mode', '6': 'forward', '7': 'backward'}
        method = methods.get(method_choice, 'drop')
        
        fill_value = None
        if method == 'fill':
            fill_value = input("输入填充值: ").strip()
            try:
                fill_value = float(fill_value)
            except ValueError:
                pass
        
        try:
            self.processor.handle_missing_values(columns, method, fill_value)
            print(f"✓ 缺失值处理完成，当前数据量: {self.processor.get_shape()}")
        except Exception as e:
            print(f"✗ 处理失败: {str(e)}")

    def _convert_data_type(self):
        print("\n可用列:", self.processor.get_columns())
        col = input("输入要转换的列: ").strip()
        
        print("\n目标类型:")
        print("  1. 数值型 (numeric)")
        print("  2. 字符串型 (string)")
        print("  3. 日期时间型 (datetime)")
        print("  4. 整数型 (int)")
        print("  5. 浮点型 (float)")
        print("  6. 布尔型 (bool)")
        print("  7. 分类类型 (category)")
        
        type_choice = input("选择目标类型: ").strip()
        types = {'1': 'numeric', '2': 'string', '3': 'datetime',
                 '4': 'int', '5': 'float', '6': 'bool', '7': 'category'}
        target_type = types.get(type_choice, 'string')
        
        date_format = None
        if target_type == 'datetime':
            date_format = input("输入日期格式 (如 %Y-%m-%d，留空自动识别): ").strip() or None
        
        try:
            self.processor.convert_type(col, target_type, date_format)
            print(f"✓ 列 '{col}' 已转换为 {target_type} 类型")
        except Exception as e:
            print(f"✗ 转换失败: {str(e)}")

    def _filter_data(self):
        print("\n可用列:", self.processor.get_columns())
        col = input("输入要筛选的列: ").strip()
        
        print("\n比较操作符:")
        print("  1. 等于 (==)")
        print("  2. 不等于 (!=)")
        print("  3. 大于 (>)")
        print("  4. 大于等于 (>=)")
        print("  5. 小于 (<)")
        print("  6. 小于等于 (<=)")
        print("  7. 包含于 (in)")
        print("  8. 包含字符串 (contains)")
        print("  9. 区间 (between)")
        
        op_choice = input("选择操作符: ").strip()
        ops = {'1': '==', '2': '!=', '3': '>', '4': '>=', 
               '5': '<', '6': '<=', '7': 'in', '8': 'contains', '9': 'between'}
        operator = ops.get(op_choice, '==')
        
        value = input("输入比较值: ").strip()
        
        try:
            if operator == 'between':
                values = [float(v.strip()) for v in value.split(',')]
                condition = {'operator': operator, 'value': values}
            elif operator == 'in':
                values = [v.strip() for v in value.split(',')]
                condition = {'operator': operator, 'value': values}
            else:
                try:
                    value = float(value)
                except ValueError:
                    pass
                condition = {'operator': operator, 'value': value}
            
            self.processor.filter_data({col: condition})
            print(f"✓ 筛选完成，当前数据量: {self.processor.get_shape()}")
        except Exception as e:
            print(f"✗ 筛选失败: {str(e)}")

    def _sort_data(self):
        print("\n可用列:", self.processor.get_columns())
        cols = input("输入排序列 (逗号分隔): ").strip()
        columns = [c.strip() for c in cols.split(',')]
        
        order = input("升序? (y/n，默认y): ").strip().lower()
        ascending = order != 'n'
        
        try:
            self.processor.sort_data(columns, ascending)
            print("✓ 排序完成")
        except Exception as e:
            print(f"✗ 排序失败: {str(e)}")

    def _show_statistics(self):
        stats = self.processor.calculate_statistics()
        print("\n基本统计信息:")
        print(stats.to_string())

    def _drop_duplicates(self):
        cols = input("输入去重列 (逗号分隔，留空全部列): ").strip()
        subset = [c.strip() for c in cols.split(',')] if cols else None
        
        keep = input("保留哪个重复值? (first/last，默认first): ").strip() or 'first'
        
        old_shape = self.processor.get_shape()
        self.processor.drop_duplicates(subset=subset, keep=keep)
        new_shape = self.processor.get_shape()
        
        print(f"✓ 去重完成，删除了 {old_shape[0] - new_shape[0]} 行")

    def data_analysis_menu(self):
        if self.analyzer is None:
            print("✗ 请先导入数据")
            return
        
        while True:
            print("\n┌─────────────────────────────────────────┐")
            print("│            数据分析菜单                  │")
            print("├─────────────────────────────────────────┤")
            print("│  1. 描述性统计分析                       │")
            print("│  2. 相关性分析                           │")
            print("│  3. 分组统计分析                         │")
            print("│  4. 交叉分析                             │")
            print("│  5. 频率分析                             │")
            print("│  6. 异常值检测                           │")
            print("│  7. 分布分析                             │")
            print("│  8. 数据摘要报告                         │")
            print("│  0. 返回主菜单                           │")
            print("└─────────────────────────────────────────┘")
            
            choice = input("请选择操作: ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                stats = self.analyzer.descriptive_statistics()
                print("\n描述性统计结果:")
                print(stats.to_string())
            elif choice == '2':
                method = input("相关系数方法 (pearson/kendall/spearman，默认pearson): ").strip() or 'pearson'
                corr = self.analyzer.correlation_analysis(method=method)
                print(f"\n相关性矩阵 ({method}):")
                print(corr.round(3).to_string())
            elif choice == '3':
                self._group_statistics()
            elif choice == '4':
                self._cross_analysis()
            elif choice == '5':
                col = input("输入要分析的列: ").strip()
                freq = self.analyzer.frequency_analysis(col)
                print(f"\n'{col}' 频率分析:")
                print(freq.to_string())
            elif choice == '6':
                self._outlier_detection()
            elif choice == '7':
                col = input("输入要分析的列: ").strip()
                bins = int(input("直方图分组数 (默认10): ").strip() or '10')
                dist = self.analyzer.distribution_analysis(col, bins=bins)
                print(f"\n'{col}' 分布分析:")
                print(f"直方图: {dist['histogram']}")
                if dist['statistics']:
                    print(f"统计量: {dist['statistics']}")
            elif choice == '8':
                summary = self.analyzer.summary_report()
                print("\n数据摘要:")
                print(f"行数: {summary['basic_info']['rows']}")
                print(f"列数: {summary['basic_info']['columns']}")
                print(f"内存占用: {summary['basic_info']['memory_usage']:.2f} KB")
            else:
                print("✗ 无效选择")

    def _group_statistics(self):
        print("\n可用列:", list(self.analyzer.data.columns))
        group_col = input("输入分组列: ").strip()
        
        numeric_cols = self.analyzer.data.select_dtypes(include=['number']).columns.tolist()
        print("数值列:", numeric_cols)
        value_cols = input("输入统计列 (逗号分隔，留空使用所有数值列): ").strip()
        value_columns = [c.strip() for c in value_cols.split(',')] if value_cols else None
        
        result = self.analyzer.group_statistics(group_col, value_columns)
        print("\n分组统计结果:")
        print(result.to_string())

    def _cross_analysis(self):
        print("\n可用列:", list(self.analyzer.data.columns))
        row_col = input("输入行维度列: ").strip()
        col_col = input("输入列维度列: ").strip()
        
        crosstab = self.analyzer.cross_tabulation(row_col, col_col)
        print("\n交叉分析结果:")
        print(crosstab.to_string())

    def _outlier_detection(self):
        numeric_cols = self.analyzer.data.select_dtypes(include=['number']).columns.tolist()
        print("数值列:", numeric_cols)
        col = input("输入要检测的列: ").strip()
        
        print("检测方法:")
        print("  1. IQR方法")
        print("  2. Z-Score方法")
        method_choice = input("选择方法 (默认1): ").strip() or '1'
        method = 'iqr' if method_choice == '1' else 'zscore'
        
        threshold = float(input("阈值 (IQR默认1.5，Z-Score默认3): ").strip() or ('1.5' if method == 'iqr' else '3'))
        
        outliers = self.analyzer.outlier_detection(col, method, threshold)
        print(f"\n检测到 {len(outliers)} 个异常值:")
        if len(outliers) > 0:
            print(outliers.head(10).to_string())

    def visualization_menu(self):
        if self.visualizer is None:
            print("✗ 请先导入数据")
            return
        
        while True:
            print("\n┌─────────────────────────────────────────┐")
            print("│            数据可视化菜单                │")
            print("├─────────────────────────────────────────┤")
            print("│  1. 折线图                               │")
            print("│  2. 柱状图                               │")
            print("│  3. 饼图                                 │")
            print("│  4. 直方图                               │")
            print("│  5. 散点图                               │")
            print("│  6. 热力图                               │")
            print("│  7. 箱线图                               │")
            print("│  8. 仪表盘 (多图组合)                    │")
            print("│  0. 返回主菜单                           │")
            print("└─────────────────────────────────────────┘")
            
            choice = input("请选择操作: ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                self._create_line_plot()
            elif choice == '2':
                self._create_bar_plot()
            elif choice == '3':
                self._create_pie_chart()
            elif choice == '4':
                self._create_histogram()
            elif choice == '5':
                self._create_scatter_plot()
            elif choice == '6':
                self._create_heatmap()
            elif choice == '7':
                self._create_box_plot()
            elif choice == '8':
                self._create_dashboard()
            else:
                print("✗ 无效选择")

    def _save_current_plot(self):
        save = input("是否保存图表? (y/n): ").strip().lower()
        if save == 'y':
            filename = input("输入文件名 (默认plot.png): ").strip() or 'plot.png'
            if not os.path.exists(self.output_dir):
                os.makedirs(self.output_dir)
            filepath = os.path.join(self.output_dir, filename)
            self.visualizer.save_figure(filepath)
        self.visualizer.close_figure()

    def _create_line_plot(self):
        print("\n可用列:", list(self.visualizer.data.columns))
        x_col = input("输入X轴列: ").strip()
        y_cols = input("输入Y轴列 (逗号分隔): ").strip()
        y_columns = [c.strip() for c in y_cols.split(',')]
        
        title = input("图表标题: ").strip()
        xlabel = input("X轴标签: ").strip()
        ylabel = input("Y轴标签: ").strip()
        
        try:
            self.visualizer.line_plot(x_col, y_columns, title=title, xlabel=xlabel, ylabel=ylabel)
            self._save_current_plot()
        except Exception as e:
            print(f"✗ 创建图表失败: {str(e)}")

    def _create_bar_plot(self):
        print("\n可用列:", list(self.visualizer.data.columns))
        x_col = input("输入X轴列: ").strip()
        y_col = input("输入Y轴列 (留空则统计频数): ").strip() or None
        
        title = input("图表标题: ").strip()
        xlabel = input("X轴标签: ").strip()
        ylabel = input("Y轴标签: ").strip()
        
        try:
            self.visualizer.bar_plot(x_col, y_col, title=title, xlabel=xlabel, ylabel=ylabel)
            self._save_current_plot()
        except Exception as e:
            print(f"✗ 创建图表失败: {str(e)}")

    def _create_pie_chart(self):
        print("\n可用列:", list(self.visualizer.data.columns))
        col = input("输入列名: ").strip()
        title = input("图表标题: ").strip()
        
        try:
            self.visualizer.pie_chart(col, title=title)
            self._save_current_plot()
        except Exception as e:
            print(f"✗ 创建图表失败: {str(e)}")

    def _create_histogram(self):
        numeric_cols = self.visualizer.data.select_dtypes(include=['number']).columns.tolist()
        print("数值列:", numeric_cols)
        col = input("输入列名: ").strip()
        bins = int(input("分组数 (默认10): ").strip() or '10')
        title = input("图表标题: ").strip()
        
        try:
            self.visualizer.histogram(col, bins=bins, title=title, xlabel=col)
            self._save_current_plot()
        except Exception as e:
            print(f"✗ 创建图表失败: {str(e)}")

    def _create_scatter_plot(self):
        print("\n可用列:", list(self.visualizer.data.columns))
        x_col = input("输入X轴列: ").strip()
        y_col = input("输入Y轴列: ").strip()
        hue_col = input("输入颜色分组列 (可选): ").strip() or None
        
        title = input("图表标题: ").strip()
        xlabel = input("X轴标签: ").strip()
        ylabel = input("Y轴标签: ").strip()
        
        try:
            self.visualizer.scatter_plot(x_col, y_col, title=title, 
                                         xlabel=xlabel, ylabel=ylabel, hue_column=hue_col)
            self._save_current_plot()
        except Exception as e:
            print(f"✗ 创建图表失败: {str(e)}")

    def _create_heatmap(self):
        numeric_cols = self.visualizer.data.select_dtypes(include=['number']).columns.tolist()
        print("数值列:", numeric_cols)
        cols = input("输入列名 (逗号分隔，留空使用所有数值列): ").strip()
        columns = [c.strip() for c in cols.split(',')] if cols else None
        
        title = input("图表标题: ").strip()
        
        try:
            self.visualizer.heatmap(columns=columns, title=title)
            self._save_current_plot()
        except Exception as e:
            print(f"✗ 创建图表失败: {str(e)}")

    def _create_box_plot(self):
        numeric_cols = self.visualizer.data.select_dtypes(include=['number']).columns.tolist()
        print("数值列:", numeric_cols)
        cols = input("输入列名 (逗号分隔，留空使用所有数值列): ").strip()
        columns = [c.strip() for c in cols.split(',')] if cols else None
        
        title = input("图表标题: ").strip()
        
        try:
            self.visualizer.box_plot(columns=columns, title=title)
            self._save_current_plot()
        except Exception as e:
            print(f"✗ 创建图表失败: {str(e)}")

    def _create_dashboard(self):
        print("\n创建仪表盘 (最多4个图表)")
        n_plots = int(input("输入图表数量 (1-4): ").strip())
        
        plots_config = []
        for i in range(n_plots):
            print(f"\n图表 {i+1}:")
            print("类型: line/bar/scatter/hist/pie")
            plot_type = input("  类型: ").strip()
            
            config = {'type': plot_type}
            config['title'] = input("  标题: ").strip()
            
            if plot_type in ['line', 'scatter', 'bar']:
                config['x'] = input("  X轴列: ").strip()
                if plot_type == 'line':
                    config['y'] = input("  Y轴列 (逗号分隔): ").strip().split(',')
                elif plot_type == 'bar':
                    config['y'] = input("  Y轴列 (可选): ").strip() or None
                else:
                    config['y'] = input("  Y轴列: ").strip()
            elif plot_type in ['hist', 'pie']:
                config['column'] = input("  列名: ").strip()
                if plot_type == 'hist':
                    config['bins'] = int(input("  分组数 (默认10): ").strip() or '10')
            
            plots_config.append(config)
        
        title = input("\n仪表盘标题: ").strip()
        
        try:
            self.visualizer.create_dashboard(plots_config, title=title)
            self._save_current_plot()
        except Exception as e:
            print(f"✗ 创建仪表盘失败: {str(e)}")

    def report_menu(self):
        if self.reporter is None:
            print("✗ 请先导入数据")
            return
        
        print("\n┌─────────────────────────────────────────┐")
        print("│            报告生成菜单                  │")
        print("├─────────────────────────────────────────┤")
        print("│  1. 生成完整分析报告                     │")
        print("│  2. 生成数据摘要表                       │")
        print("│  3. 生成可视化报告                       │")
        print("│  0. 返回主菜单                           │")
        print("└─────────────────────────────────────────┘")
        
        choice = input("请选择操作: ").strip()
        
        if choice == '1':
            output_path = input("输出文件路径 (默认output/report.txt): ").strip() or 'output/report.txt'
            include_corr = input("包含相关性分析? (y/n，默认y): ").strip().lower() != 'n'
            
            report = self.reporter.generate_full_report(
                include_correlation=include_corr,
                output_path=output_path
            )
            print("\n报告内容预览:")
            print(report[:500] + "..." if len(report) > 500 else report)
            
        elif choice == '2':
            summary = self.reporter.create_summary_dataframe()
            print("\n数据摘要表:")
            print(summary.to_string())
            
            save = input("\n保存摘要表? (y/n): ").strip().lower()
            if save == 'y':
                output_path = input("输出文件路径 (默认output/summary.csv): ").strip() or 'output/summary.csv'
                if not os.path.exists(os.path.dirname(output_path)):
                    os.makedirs(os.path.dirname(output_path))
                summary.to_csv(output_path, index=False, encoding='utf-8-sig')
                print(f"✓ 摘要表已保存: {output_path}")
                
        elif choice == '3':
            output_dir = input("输出目录 (默认output/figures): ").strip() or 'output/figures'
            files = self.reporter.generate_visualization_report(output_dir)
            print(f"\n✓ 已生成 {len(files)} 个图表:")
            for f in files:
                print(f"  - {f}")

    def view_current_data(self):
        if self.loader.data is None:
            print("✗ 尚未加载数据")
            return
        
        print("\n当前数据信息:")
        print(self.loader.display_info())
        
        print("\n数据预览 (前5行):")
        print(self.loader.get_head().to_string())
        
        print(f"\n当前数据形状: {self.loader.data.shape}")

    def run(self):
        self.print_banner()
        
        while True:
            self.print_menu()
            choice = input("请选择操作: ").strip()
            
            if choice == '0':
                print("\n感谢使用数据分析工具，再见!")
                break
            elif choice == '1':
                self.data_import_menu()
            elif choice == '2':
                self.data_processing_menu()
            elif choice == '3':
                self.data_analysis_menu()
            elif choice == '4':
                self.visualization_menu()
            elif choice == '5':
                self.report_menu()
            elif choice == '6':
                config_path = input("请输入配置文件路径: ").strip()
                if self.load_config(config_path):
                    run_now = input("立即执行配置? (y/n): ").strip().lower()
                    if run_now == 'y':
                        self.run_with_config()
            elif choice == '7':
                self.view_current_data()
            else:
                print("✗ 无效选择，请重新输入")


def main():
    app = DataAnalysisApp()
    app.run()


if __name__ == '__main__':
    main()
