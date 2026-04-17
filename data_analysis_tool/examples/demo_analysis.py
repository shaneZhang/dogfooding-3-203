#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.data_loader import DataLoader
from modules.data_processor import DataProcessor
from modules.data_analyzer import DataAnalyzer
from modules.visualizer import Visualizer
from modules.report_generator import ReportGenerator


def demo_basic_analysis():
    print("=" * 60)
    print("数据分析工具演示")
    print("=" * 60)
    
    data_file = os.path.join(os.path.dirname(__file__), 'sample_sales_data.csv')
    
    print("\n1. 加载数据...")
    loader = DataLoader()
    data = loader.load_csv(data_file)
    print(f"   成功加载 {len(data)} 行数据")
    
    print("\n2. 数据概览...")
    info = loader.get_data_info()
    print(f"   行数: {info['行数']}")
    print(f"   列数: {info['列数']}")
    print(f"   列名: {', '.join(info['列名'])}")
    
    print("\n3. 数据预览 (前5行):")
    print(loader.preview_data().to_string())
    
    print("\n4. 数据处理...")
    processor = DataProcessor(data)
    
    print("   - 处理缺失值 (填充均值)...")
    processor.handle_missing_values(strategy='fill_mean', columns=['客户评分'])
    
    print("   - 添加新列 (销售额/数量)...")
    processor.add_column('平均单价', processor.get_data()['销售金额'] / processor.get_data()['销售数量'])
    
    print("\n5. 数据分析...")
    analyzer = DataAnalyzer(processor.get_data())
    
    print("   - 描述性统计:")
    stats = analyzer.descriptive_statistics(['销售金额', '销售数量', '客户评分'])
    print(stats.to_string())
    
    print("\n   - 按产品类别分组统计:")
    group_stats = analyzer.group_analysis('产品类别')
    print(group_stats.to_string())
    
    print("\n   - 交叉分析 (产品类别 vs 销售地区):")
    cross = analyzer.cross_analysis('产品类别', '销售地区', '销售金额', 'sum')
    print(cross.to_string())
    
    print("\n6. 生成可视化图表...")
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    visualizer = Visualizer(processor.get_data())
    
    print("   - 生成销售金额分布直方图...")
    visualizer.histogram('销售金额', title='销售金额分布', 
                        save_path=os.path.join(output_dir, 'demo_histogram.png'))
    
    print("   - 生成产品类别销售额柱状图...")
    category_data = processor.get_data().groupby('产品类别')['销售金额'].sum().reset_index()
    viz2 = Visualizer(category_data)
    viz2.bar_chart('产品类别', '销售金额', title='各类别销售额对比',
                  save_path=os.path.join(output_dir, 'demo_bar_chart.png'))
    
    print("   - 生成销售金额vs数量散点图...")
    visualizer.scatter_plot('销售金额', '销售数量', title='销售金额 vs 销售数量',
                           save_path=os.path.join(output_dir, 'demo_scatter.png'),
                           add_regression=True)
    
    print("   - 生成相关性热力图...")
    visualizer.heatmap(columns=['销售金额', '销售数量', '客户评分', '平均单价'],
                      title='数值列相关性热力图',
                      save_path=os.path.join(output_dir, 'demo_heatmap.png'))
    
    print("\n7. 生成分析报告...")
    report_gen = ReportGenerator(processor.get_data(), output_dir=output_dir)
    report_path = report_gen.save_report('demo_analysis_report.txt')
    print(f"   报告已保存: {report_path}")
    
    excel_path = report_gen.export_to_excel('demo_analysis_data.xlsx')
    print(f"   Excel已导出: {excel_path}")
    
    print("\n" + "=" * 60)
    print("演示完成!")
    print(f"输出文件保存在: {output_dir}")
    print("=" * 60)


if __name__ == '__main__':
    demo_basic_analysis()
