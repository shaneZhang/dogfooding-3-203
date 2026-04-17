#!/opt/anaconda3/bin/python
# -*- coding: utf-8 -*-

import sys
import os
import configparser
from src.data_loader import DataLoader
from src.data_processor import DataProcessor
from src.data_analyzer import DataAnalyzer
from src.data_visualizer import DataVisualizer
from src.report_generator import ReportGenerator


class DataAnalysisTool:
    def __init__(self):
        self.loader = DataLoader()
        self.processor = DataProcessor()
        self.analyzer = DataAnalyzer()
        self.visualizer = DataVisualizer()
        self.reporter = ReportGenerator()
        self.config = configparser.ConfigParser()
        self._load_config()

    def _load_config(self) -> None:
        config_path = "config.ini"
        if os.path.exists(config_path):
            self.config.read(config_path, encoding="utf-8")
        else:
            print("警告: 未找到配置文件 config.ini，使用默认设置")

    def _print_header(self) -> None:
        print("\n" + "=" * 70)
        print(" " * 15 + "数据分析与可视化工具")
        print("=" * 70)

    def _print_menu(self) -> None:
        print("\n【主菜单】")
        print("1. 数据导入")
        print("2. 数据处理")
        print("3. 数据分析")
        print("4. 数据可视化")
        print("5. 生成报表")
        print("6. 查看数据样本")
        print("0. 退出程序")
        print("-" * 70)

    def _import_data(self) -> None:
        print("\n【数据导入功能】")
        file_path = input("请输入数据文件路径 (CSV/Excel/JSON): ").strip()
        
        if not file_path:
            print("错误: 文件路径不能为空")
            return
        
        encoding = input("请输入编码格式 (默认utf-8): ").strip() or "utf-8"
        
        try:
            print("正在加载数据...")
            self.loader.load_file(file_path, encoding=encoding)
            
            self.processor.set_data(self.loader.data)
            self.analyzer.set_data(self.loader.data)
            self.visualizer.set_data(self.loader.data)
            self.reporter.set_data(self.loader.data)
            
            print("数据加载成功!")
            self.loader.print_basic_info()
            
        except Exception as e:
            print(f"错误: {str(e)}")

    def _process_data(self) -> None:
        if self.processor.data is None:
            print("错误: 请先导入数据")
            return
        
        while True:
            print("\n【数据处理功能】")
            print("1. 处理缺失值 - 删除")
            print("2. 处理缺失值 - 填充（均值/中位数/众数）")
            print("3. 数据类型转换")
            print("4. 数据筛选（按条件过滤）")
            print("5. 数据排序")
            print("6. 删除重复数据")
            print("7. 查看基本统计量")
            print("0. 返回主菜单")
            
            choice = input("请选择操作: ").strip()
            
            try:
                if choice == "1":
                    print("\n删除含缺失值的行...")
                    original_rows = len(self.processor.data)
                    self.processor.drop_missing()
                    print(f"已删除 {original_rows - len(self.processor.data)} 行数据")
                
                elif choice == "2":
                    print("\n【填充缺失值】")
                    strategy = input("请选择填充策略 (mean/median/mode/value): ").strip() or "mean"
                    fill_value = None
                    if strategy == "value":
                        fill_value = input("请输入填充值: ")
                    self.processor.fill_missing(strategy=strategy, fill_value=fill_value)
                    print("缺失值填充完成")
                
                elif choice == "3":
                    col = input("请输入要转换的列名: ").strip()
                    dtype = input("请输入目标类型 (numeric/string/datetime/category): ").strip()
                    if col and dtype:
                        self.processor.convert_type(col, dtype)
                        print(f"列 {col} 已转换为 {dtype} 类型")
                
                elif choice == "4":
                    condition = input("请输入筛选条件 (例如: age > 30 and score >= 80): ").strip()
                    if condition:
                        original_rows = len(self.processor.data)
                        self.processor.filter_rows(condition)
                        print(f"筛选后剩余 {len(self.processor.data)} 行数据 (删除了 {original_rows - len(self.processor.data)} 行)")
                
                elif choice == "5":
                    cols = input("请输入排序列名（多列用逗号分隔）: ").strip().split(",")
                    ascending = input("是否升序? (y/n): ").strip().lower() == "y"
                    cols = [c.strip() for c in cols]
                    self.processor.sort_data(cols, ascending)
                    print("数据排序完成")
                
                elif choice == "6":
                    original_rows = len(self.processor.data)
                    self.processor.remove_duplicates()
                    print(f"已删除 {original_rows - len(self.processor.data)} 条重复数据")
                
                elif choice == "7":
                    print("\n基本统计量:")
                    stats = self.processor.get_basic_stats()
                    print(stats.round(4).to_string())
                
                elif choice == "0":
                    self.analyzer.set_data(self.processor.data)
                    self.visualizer.set_data(self.processor.data)
                    self.reporter.set_data(self.processor.data)
                    break
                
                else:
                    print("无效的选择，请重新输入")
            
            except Exception as e:
                print(f"处理错误: {str(e)}")

    def _analyze_data(self) -> None:
        if self.analyzer.data is None:
            print("错误: 请先导入数据")
            return
        
        while True:
            print("\n【数据分析功能】")
            print("1. 描述性统计分析")
            print("2. 相关性分析")
            print("3. 分组统计分析")
            print("4. 交叉分析")
            print("5. 频次分析")
            print("6. 异常值检测")
            print("0. 返回主菜单")
            
            choice = input("请选择操作: ").strip()
            
            try:
                if choice == "1":
                    self.analyzer.print_descriptive_stats()
                
                elif choice == "2":
                    self.analyzer.print_correlation_matrix()
                
                elif choice == "3":
                    col = input("请输入分组列名: ").strip()
                    if col:
                        result = self.analyzer.group_statistics(col)
                        print("\n分组统计结果:")
                        print(result.round(4).to_string())
                
                elif choice == "4":
                    row_col = input("请输入行维度列名: ").strip()
                    col_col = input("请输入列维度列名: ").strip()
                    if row_col and col_col:
                        result = self.analyzer.cross_analysis(row_col, col_col)
                        print("\n交叉分析结果:")
                        print(result.to_string())
                
                elif choice == "5":
                    col = input("请输入分析列名: ").strip()
                    if col:
                        result = self.analyzer.frequency_analysis(col)
                        print(f"\n{col} 频次分析:")
                        print(result.to_string())
                
                elif choice == "6":
                    print("\n异常值检测结果:")
                    outliers = self.analyzer.outliers_detection()
                    for col, info in outliers.items():
                        print(f"{col}: {info['异常值数量']} 个异常值 ({info['异常值比例']:.2f}%)")
                
                elif choice == "0":
                    break
                
                else:
                    print("无效的选择，请重新输入")
            
            except Exception as e:
                print(f"分析错误: {str(e)}")

    def _visualize_data(self) -> None:
        if self.visualizer.data is None:
            print("错误: 请先导入数据")
            return
        
        while True:
            print("\n【数据可视化功能】")
            print("1. 折线图")
            print("2. 柱状图")
            print("3. 饼图")
            print("4. 直方图")
            print("5. 散点图")
            print("6. 相关性热力图")
            print("7. 箱线图")
            print("0. 返回主菜单")
            
            choice = input("请选择图表类型: ").strip()
            
            try:
                save = input("是否保存图片? (y/n): ").strip().lower() == "y"
                
                if choice == "1":
                    x_col = input("X轴列名: ").strip()
                    y_cols = input("Y轴列名（多列用逗号分隔）: ").strip().split(",")
                    y_cols = [c.strip() for c in y_cols]
                    title = input("图表标题 (默认:折线图): ").strip() or "折线图"
                    self.visualizer.line_chart(x_col, y_cols, title=title, save=save)
                
                elif choice == "2":
                    x_col = input("X轴列名: ").strip()
                    y_col = input("Y轴列名: ").strip()
                    title = input("图表标题 (默认:柱状图): ").strip() or "柱状图"
                    horizontal = input("是否水平方向? (y/n): ").strip().lower() == "y"
                    self.visualizer.bar_chart(x_col, y_col, title=title, horizontal=horizontal, save=save)
                
                elif choice == "3":
                    value_col = input("数值列名: ").strip()
                    label_col = input("标签列名: ").strip()
                    title = input("图表标题 (默认:饼图): ").strip() or "饼图"
                    self.visualizer.pie_chart(value_col, label_col, title=title, save=save)
                
                elif choice == "4":
                    col = input("分析列名: ").strip()
                    bins = int(input("分箱数量 (默认30): ").strip() or "30")
                    title = input("图表标题 (默认:直方图): ").strip() or "直方图"
                    self.visualizer.histogram(col, bins=bins, title=title, save=save)
                
                elif choice == "5":
                    x_col = input("X轴列名: ").strip()
                    y_col = input("Y轴列名: ").strip()
                    hue_col = input("分组列名 (可选): ").strip() or None
                    title = input("图表标题 (默认:散点图): ").strip() or "散点图"
                    self.visualizer.scatter_plot(x_col, y_col, title=title, hue_column=hue_col, save=save)
                
                elif choice == "6":
                    title = input("图表标题 (默认:相关性热力图): ").strip() or "相关性热力图"
                    self.visualizer.heatmap(title=title, save=save)
                
                elif choice == "7":
                    x_col = input("分组列名: ").strip()
                    y_col = input("数值列名: ").strip()
                    title = input("图表标题 (默认:箱线图): ").strip() or "箱线图"
                    self.visualizer.box_plot(x_col, y_col, title=title, save=save)
                
                elif choice == "0":
                    break
                
                else:
                    print("无效的选择，请重新输入")
            
            except Exception as e:
                print(f"可视化错误: {str(e)}")

    def _generate_report(self) -> None:
        if self.reporter.data is None:
            print("错误: 请先导入数据")
            return
        
        print("\n【生成报表功能】")
        group_col = input("请输入分组列名（可选，直接回车跳过）: ").strip() or None
        
        print("\n正在生成报表...")
        self.reporter.print_report(group_column=group_col)
        
        save = input("\n是否保存报表? (y/n): ").strip().lower() == "y"
        if save:
            filename = input("请输入文件名（可选）: ").strip() or None
            self.reporter.save_report(filename=filename, group_column=group_col)

    def _view_sample(self) -> None:
        if self.processor.data is None:
            print("错误: 请先导入数据")
            return
        
        n = int(input("请输入查看行数 (默认5): ").strip() or "5")
        print(f"\n前 {n} 行数据:")
        print(self.processor.get_sample(n).to_string())

    def run(self) -> None:
        self._print_header()
        
        while True:
            self._print_menu()
            choice = input("请选择操作: ").strip()
            
            if choice == "1":
                self._import_data()
            elif choice == "2":
                self._process_data()
            elif choice == "3":
                self._analyze_data()
            elif choice == "4":
                self._visualize_data()
            elif choice == "5":
                self._generate_report()
            elif choice == "6":
                self._view_sample()
            elif choice == "0":
                print("\n感谢使用数据分析与可视化工具!")
                print("=" * 70)
                sys.exit(0)
            else:
                print("无效的选择，请重新输入")


def main():
    try:
        app = DataAnalysisTool()
        app.run()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n程序发生错误: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
