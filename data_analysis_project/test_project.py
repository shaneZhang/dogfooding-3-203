import sys
sys.path.insert(0, '/Users/zhangyuqing/Desktop/dogfooding-3-203/data_analysis_project')

from data_loader import DataLoader
from data_processor import DataProcessor
from data_analyzer import DataAnalyzer
from visualizer import Visualizer
from report_generator import ReportGenerator

def test_all_modules():
    print("=" * 60)
    print("数据分析工具测试")
    print("=" * 60)
    
    print("\n1. 测试数据加载模块...")
    loader = DataLoader()
    loader.load_csv('/Users/zhangyuqing/Desktop/dogfooding-3-203/data_analysis_project/data/sample.csv')
    print(loader.display_info())
    
    print("\n2. 测试数据处理模块...")
    processor = DataProcessor(loader.get_data())
    stats = processor.calculate_statistics(['price', 'quantity', 'score'])
    print("基本统计信息:")
    print(stats.to_string())
    
    print("\n3. 测试数据分析模块...")
    analyzer = DataAnalyzer(loader.get_data())
    desc_stats = analyzer.descriptive_statistics()
    print("描述性统计:")
    print(desc_stats.to_string())
    
    print("\n相关性分析:")
    corr = analyzer.correlation_analysis()
    print(corr.round(3).to_string())
    
    print("\n分组统计 (按类别):")
    group_stats = analyzer.group_statistics('category', ['price', 'quantity'])
    print(group_stats.to_string())
    
    print("\n4. 测试可视化模块...")
    visualizer = Visualizer(loader.get_data())
    
    visualizer.histogram('price', bins=10, title='价格分布直方图')
    visualizer.save_figure('/Users/zhangyuqing/Desktop/dogfooding-3-203/data_analysis_project/output/test_histogram.png')
    visualizer.close_figure()
    print("直方图已保存")
    
    visualizer.heatmap(title='相关性热力图')
    visualizer.save_figure('/Users/zhangyuqing/Desktop/dogfooding-3-203/data_analysis_project/output/test_heatmap.png')
    visualizer.close_figure()
    print("热力图已保存")
    
    visualizer.bar_plot('category', title='类别分布')
    visualizer.save_figure('/Users/zhangyuqing/Desktop/dogfooding-3-203/data_analysis_project/output/test_bar.png')
    visualizer.close_figure()
    print("柱状图已保存")
    
    print("\n5. 测试报表生成模块...")
    reporter = ReportGenerator(loader.get_data())
    report = reporter.generate_full_report(
        output_path='/Users/zhangyuqing/Desktop/dogfooding-3-203/data_analysis_project/output/test_report.txt'
    )
    print("报告已生成")
    
    print("\n" + "=" * 60)
    print("所有模块测试完成!")
    print("=" * 60)

if __name__ == '__main__':
    test_all_modules()
