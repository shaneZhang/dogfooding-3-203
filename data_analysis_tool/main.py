#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
import argparse
from typing import Optional

from modules.data_loader import DataLoader
from modules.data_processor import DataProcessor
from modules.data_analyzer import DataAnalyzer
from modules.visualizer import Visualizer
from modules.report_generator import ReportGenerator


class DataAnalysisTool:
    def __init__(self):
        self.loader = DataLoader()
        self.processor: Optional[DataProcessor] = None
        self.analyzer: Optional[DataAnalyzer] = None
        self.visualizer: Optional[Visualizer] = None
        self.report_generator: Optional[ReportGenerator] = None
        self.config = {}
    
    def print_header(self):
        print("\n" + "=" * 60)
        print("       数据分析与可视化工具 v1.0")
        print("=" * 60 + "\n")
    
    def print_menu(self):
        print("\n主菜单:")
        print("-" * 40)
        print("1.  数据导入")
        print("2.  数据概览")
        print("3.  数据处理")
        print("4.  数据分析")
        print("5.  数据可视化")
        print("6.  生成报告")
        print("7.  导出数据")
        print("8.  加载配置文件")
        print("0.  退出")
        print("-" * 40)
    
    def load_data_interactive(self):
        print("\n--- 数据导入 ---")
        print("支持的格式: CSV, Excel (.xlsx, .xls), JSON")
        
        file_path = input("请输入文件路径: ").strip()
        
        if not os.path.exists(file_path):
            print(f"错误: 文件不存在 - {file_path}")
            return
        
        file_type = self.loader.detect_file_type(file_path)
        
        try:
            if file_type == 'csv':
                encoding = input("请输入编码格式 (默认utf-8): ").strip() or "utf-8"
                self.loader.load_csv(file_path, encoding=encoding)
            elif file_type == 'excel':
                sheet = input("请输入工作表名称 (默认第一个): ").strip() or None
                self.loader.load_excel(file_path, sheet_name=sheet)
            elif file_type == 'json':
                encoding = input("请输入编码格式 (默认utf-8): ").strip() or "utf-8"
                self.loader.load_json(file_path, encoding=encoding)
            else:
                print(f"错误: 不支持的文件格式")
                return
            
            self._update_components()
            print(f"\n成功加载数据!")
            self._show_data_info()
            
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _update_components(self):
        data = self.loader.get_data()
        if data is not None:
            self.processor = DataProcessor(data)
            self.analyzer = DataAnalyzer(data)
            self.visualizer = Visualizer(data)
            self.report_generator = ReportGenerator(data)
    
    def _show_data_info(self):
        info = self.loader.get_data_info()
        print(f"\n数据基本信息:")
        print(f"  文件路径: {info.get('文件路径', 'N/A')}")
        print(f"  行数: {info.get('行数', 0)}")
        print(f"  列数: {info.get('列数', 0)}")
        print(f"  列名: {', '.join(info.get('列名', []))}")
        print(f"  内存使用: {info.get('内存使用', 'N/A')}")
    
    def show_data_overview(self):
        if not self._check_data_loaded():
            return
        
        print("\n--- 数据概览 ---")
        self._show_data_info()
        
        print("\n数据预览 (前10行):")
        preview = self.loader.preview_data(10)
        print(preview.to_string())
        
        print("\n数据类型:")
        for col, dtype in self.loader.get_data().dtypes.items():
            print(f"  {col}: {dtype}")
        
        print("\n缺失值统计:")
        null_counts = self.loader.get_data().isnull().sum()
        for col, count in null_counts.items():
            if count > 0:
                print(f"  {col}: {count} ({count/len(self.loader.get_data())*100:.2f}%)")
    
    def process_data_interactive(self):
        if not self._check_data_loaded():
            return
        
        print("\n--- 数据处理 ---")
        print("1. 处理缺失值")
        print("2. 数据类型转换")
        print("3. 数据筛选")
        print("4. 数据排序")
        print("5. 删除列")
        print("6. 重命名列")
        print("7. 删除重复行")
        
        choice = input("\n请选择操作: ").strip()
        
        if choice == '1':
            self._handle_missing_values()
        elif choice == '2':
            self._convert_data_type()
        elif choice == '3':
            self._filter_data()
        elif choice == '4':
            self._sort_data()
        elif choice == '5':
            self._drop_columns()
        elif choice == '6':
            self._rename_columns()
        elif choice == '7':
            self._remove_duplicates()
    
    def _handle_missing_values(self):
        print("\n缺失值处理策略:")
        print("1. 删除包含缺失值的行")
        print("2. 填充默认值")
        print("3. 填充0")
        print("4. 填充均值")
        print("5. 填充中位数")
        
        strategy_map = {'1': 'drop', '2': 'fill', '3': 'fill_zero', '4': 'fill_mean', '5': 'fill_median'}
        choice = input("请选择策略: ").strip()
        
        if choice not in strategy_map:
            print("无效选择")
            return
        
        cols_input = input("请输入要处理的列名 (用逗号分隔, 留空表示全部): ").strip()
        columns = [c.strip() for c in cols_input.split(',')] if cols_input else None
        
        fill_value = None
        if choice == '2':
            fill_value = input("请输入填充值: ").strip()
        
        try:
            self.processor.handle_missing_values(strategy_map[choice], fill_value, columns)
            self._update_data()
            print("缺失值处理完成!")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _convert_data_type(self):
        col = input("请输入列名: ").strip()
        print("目标类型: numeric, string, datetime, category, int, float")
        target_type = input("请输入目标类型: ").strip()
        
        try:
            self.processor.convert_data_type(col, target_type)
            self._update_data()
            print("数据类型转换完成!")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _filter_data(self):
        print("\n数据筛选 (支持多条件)")
        print("操作符: eq(等于), ne(不等于), gt(大于), gte(大于等于), lt(小于), lte(小于等于), in(包含), contains(包含字符串)")
        
        conditions = []
        while True:
            col = input("请输入列名 (或留空结束): ").strip()
            if not col:
                break
            op = input("请输入操作符: ").strip()
            val = input("请输入值: ").strip()
            conditions.append({'column': col, 'operator': op, 'value': val})
        
        if conditions:
            try:
                self.processor.filter_data(conditions)
                self._update_data()
                print(f"筛选完成，剩余 {len(self.processor.get_data())} 行")
            except Exception as e:
                print(f"错误: {str(e)}")
    
    def _sort_data(self):
        cols = input("请输入排序列名 (用逗号分隔): ").strip()
        asc = input("是否升序 (y/n, 默认y): ").strip().lower() != 'n'
        
        try:
            columns = [c.strip() for c in cols.split(',')]
            self.processor.sort_data(columns, asc)
            self._update_data()
            print("排序完成!")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _drop_columns(self):
        cols = input("请输入要删除的列名 (用逗号分隔): ").strip()
        try:
            columns = [c.strip() for c in cols.split(',')]
            self.processor.drop_columns(columns)
            self._update_data()
            print("列删除完成!")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _rename_columns(self):
        old_name = input("请输入原列名: ").strip()
        new_name = input("请输入新列名: ").strip()
        try:
            self.processor.rename_columns({old_name: new_name})
            self._update_data()
            print("重命名完成!")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _remove_duplicates(self):
        cols = input("请输入用于判断重复的列名 (用逗号分隔, 留空表示全部): ").strip()
        subset = [c.strip() for c in cols.split(',')] if cols else None
        
        try:
            self.processor.remove_duplicates(subset=subset)
            self._update_data()
            print("重复行删除完成!")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _update_data(self):
        data = self.processor.get_data()
        self.loader.set_data(data)
        self._update_components()
    
    def analyze_data_interactive(self):
        if not self._check_data_loaded():
            return
        
        print("\n--- 数据分析 ---")
        print("1. 描述性统计分析")
        print("2. 相关性分析")
        print("3. 分组统计分析")
        print("4. 交叉分析")
        print("5. 异常值检测")
        print("6. 分布分析")
        
        choice = input("\n请选择分析类型: ").strip()
        
        if choice == '1':
            self._descriptive_stats()
        elif choice == '2':
            self._correlation_analysis()
        elif choice == '3':
            self._group_analysis()
        elif choice == '4':
            self._cross_analysis()
        elif choice == '5':
            self._outlier_detection()
        elif choice == '6':
            self._distribution_analysis()
    
    def _descriptive_stats(self):
        print("\n描述性统计分析:")
        stats = self.analyzer.descriptive_statistics()
        print(stats.to_string())
    
    def _correlation_analysis(self):
        print("\n相关性分析 (Pearson):")
        corr = self.analyzer.correlation_analysis()
        print(corr.to_string())
    
    def _group_analysis(self):
        group_col = input("请输入分组列名: ").strip()
        try:
            result = self.analyzer.group_analysis(group_col)
            print(f"\n分组统计结果:")
            print(result.to_string())
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _cross_analysis(self):
        row_col = input("请输入行维度列名: ").strip()
        col_col = input("请输入列维度列名: ").strip()
        val_col = input("请输入值列名 (留空表示计数): ").strip() or None
        
        try:
            result = self.analyzer.cross_analysis(row_col, col_col, val_col)
            print(f"\n交叉分析结果:")
            print(result.to_string())
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _outlier_detection(self):
        print("\n异常值检测方法: iqr, zscore")
        method = input("请选择方法 (默认iqr): ").strip() or "iqr"
        
        try:
            outliers = self.analyzer.outlier_detection(method=method)
            print("\n异常值检测结果:")
            for col, info in outliers.items():
                print(f"  {col}: {info['count']} 个异常值 ({info['percentage']:.2f}%)")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def _distribution_analysis(self):
        col = input("请输入列名: ").strip()
        try:
            dist = self.analyzer.distribution_analysis(col)
            print(f"\n{col} 分布分析:")
            for key, val in dist.items():
                print(f"  {key}: {val}")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def visualize_interactive(self):
        if not self._check_data_loaded():
            return
        
        print("\n--- 数据可视化 ---")
        print("1. 折线图")
        print("2. 柱状图")
        print("3. 饼图")
        print("4. 直方图")
        print("5. 散点图")
        print("6. 热力图")
        print("7. 箱线图")
        
        choice = input("\n请选择图表类型: ").strip()
        
        save_path = input("请输入保存路径 (留空不保存): ").strip() or None
        
        try:
            if choice == '1':
                x_col = input("X轴列名: ").strip()
                y_cols = input("Y轴列名 (用逗号分隔): ").strip().split(',')
                title = input("图表标题: ").strip() or "折线图"
                self.visualizer.line_chart(x_col, [c.strip() for c in y_cols], title=title, save_path=save_path)
            elif choice == '2':
                x_col = input("X轴列名: ").strip()
                y_col = input("Y轴列名: ").strip()
                title = input("图表标题: ").strip() or "柱状图"
                self.visualizer.bar_chart(x_col, y_col, title=title, save_path=save_path)
            elif choice == '3':
                label_col = input("标签列名: ").strip()
                val_col = input("数值列名: ").strip()
                title = input("图表标题: ").strip() or "饼图"
                self.visualizer.pie_chart(label_col, val_col, title=title, save_path=save_path)
            elif choice == '4':
                col = input("列名: ").strip()
                title = input("图表标题: ").strip() or "直方图"
                self.visualizer.histogram(col, title=title, save_path=save_path)
            elif choice == '5':
                x_col = input("X轴列名: ").strip()
                y_col = input("Y轴列名: ").strip()
                title = input("图表标题: ").strip() or "散点图"
                self.visualizer.scatter_plot(x_col, y_col, title=title, save_path=save_path)
            elif choice == '6':
                title = input("图表标题: ").strip() or "热力图"
                self.visualizer.heatmap(title=title, save_path=save_path)
            elif choice == '7':
                y_col = input("Y轴列名: ").strip()
                title = input("图表标题: ").strip() or "箱线图"
                self.visualizer.box_plot(y_column=y_col, title=title, save_path=save_path)
            
            if not save_path:
                self.visualizer.show()
            
            print("图表生成完成!")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def generate_report_interactive(self):
        if not self._check_data_loaded():
            return
        
        print("\n--- 生成报告 ---")
        title = input("请输入报告标题 (默认'数据分析报告'): ").strip() or "数据分析报告"
        
        try:
            report_text = self.report_generator.generate_full_report(title)
            print(report_text)
            
            save = input("\n是否保存报告? (y/n): ").strip().lower() == 'y'
            if save:
                filename = input("请输入文件名: ").strip()
                filepath = self.report_generator.save_report(filename)
                print(f"报告已保存至: {filepath}")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def export_data_interactive(self):
        if not self._check_data_loaded():
            return
        
        print("\n--- 导出数据 ---")
        print("1. 导出为CSV")
        print("2. 导出为Excel")
        print("3. 导出为JSON")
        
        choice = input("\n请选择导出格式: ").strip()
        file_path = input("请输入导出路径: ").strip()
        
        try:
            if choice == '1':
                self.loader.get_data().to_csv(file_path, index=False, encoding='utf-8-sig')
            elif choice == '2':
                self.loader.get_data().to_excel(file_path, index=False)
            elif choice == '3':
                self.loader.get_data().to_json(file_path, orient='records', force_ascii=False)
            
            print(f"数据已导出至: {file_path}")
        except Exception as e:
            print(f"错误: {str(e)}")
    
    def load_config(self, config_path: str):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            print(f"配置文件已加载: {config_path}")
            
            if 'data_file' in self.config:
                self.loader.auto_load(self.config['data_file'])
                self._update_components()
                print(f"数据文件已加载: {self.config['data_file']}")
        except Exception as e:
            print(f"加载配置文件失败: {str(e)}")
    
    def load_config_interactive(self):
        config_path = input("请输入配置文件路径: ").strip()
        self.load_config(config_path)
    
    def _check_data_loaded(self) -> bool:
        if self.loader.get_data() is None:
            print("错误: 请先加载数据!")
            return False
        return True
    
    def run(self):
        self.print_header()
        
        while True:
            self.print_menu()
            choice = input("请输入选项: ").strip()
            
            if choice == '1':
                self.load_data_interactive()
            elif choice == '2':
                self.show_data_overview()
            elif choice == '3':
                self.process_data_interactive()
            elif choice == '4':
                self.analyze_data_interactive()
            elif choice == '5':
                self.visualize_interactive()
            elif choice == '6':
                self.generate_report_interactive()
            elif choice == '7':
                self.export_data_interactive()
            elif choice == '8':
                self.load_config_interactive()
            elif choice == '0':
                print("\n感谢使用，再见!")
                break
            else:
                print("无效选项，请重新输入")


def main():
    parser = argparse.ArgumentParser(description='数据分析与可视化工具')
    parser.add_argument('--config', '-c', help='配置文件路径')
    parser.add_argument('--data', '-d', help='数据文件路径')
    
    args = parser.parse_args()
    
    tool = DataAnalysisTool()
    
    if args.config:
        tool.load_config(args.config)
    elif args.data:
        try:
            tool.loader.auto_load(args.data)
            tool._update_components()
            print(f"数据文件已加载: {args.data}")
        except Exception as e:
            print(f"加载数据失败: {str(e)}")
    
    tool.run()


if __name__ == '__main__':
    main()
