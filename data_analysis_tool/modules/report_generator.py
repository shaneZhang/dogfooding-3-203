import pandas as pd
import os
from datetime import datetime
from typing import Optional, Dict, Any, List
from .data_analyzer import DataAnalyzer
from .visualizer import Visualizer


class ReportGenerator:
    def __init__(self, data: pd.DataFrame, output_dir: str = "reports"):
        self.data = data.copy()
        self.analyzer = DataAnalyzer(data)
        self.visualizer = Visualizer(data)
        self.output_dir = output_dir
        self.report_content = []
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def generate_full_report(self, title: str = "数据分析报告") -> str:
        self.report_content = []
        
        self._add_header(title)
        self._add_data_overview()
        self._add_statistical_analysis()
        self._add_correlation_analysis()
        self._generate_visualizations()
        self._add_footer()
        
        report_text = '\n'.join(self.report_content)
        return report_text
    
    def _add_header(self, title: str):
        self.report_content.append("=" * 80)
        self.report_content.append(f"{title:^80}")
        self.report_content.append("=" * 80)
        self.report_content.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.report_content.append(f"数据行数: {len(self.data)}")
        self.report_content.append(f"数据列数: {len(self.data.columns)}")
        self.report_content.append("")
    
    def _add_data_overview(self):
        self.report_content.append("-" * 80)
        self.report_content.append("一、数据概览")
        self.report_content.append("-" * 80)
        
        self.report_content.append("\n1.1 列信息:")
        for i, col in enumerate(self.data.columns, 1):
            dtype = self.data[col].dtype
            null_count = self.data[col].isnull().sum()
            unique_count = self.data[col].nunique()
            self.report_content.append(f"  {i}. {col:20s} | 类型: {str(dtype):12s} | "
                                     f"缺失值: {null_count:4d} | 唯一值: {unique_count:4d}")
        
        self.report_content.append("\n1.2 数据预览 (前5行):")
        preview = self.data.head().to_string()
        for line in preview.split('\n'):
            self.report_content.append(f"  {line}")
        
        self.report_content.append("")
    
    def _add_statistical_analysis(self):
        self.report_content.append("-" * 80)
        self.report_content.append("二、描述性统计分析")
        self.report_content.append("-" * 80)
        
        numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
        
        if numeric_cols:
            self.report_content.append("\n2.1 数值型列统计:")
            stats = self.analyzer.descriptive_statistics(numeric_cols)
            stats_str = stats.to_string()
            for line in stats_str.split('\n'):
                self.report_content.append(f"  {line}")
        else:
            self.report_content.append("\n2.1 无数值型列")
        
        categorical_cols = self.data.select_dtypes(include=['object', 'category']).columns.tolist()
        
        if categorical_cols:
            self.report_content.append("\n2.2 分类型列统计:")
            for col in categorical_cols:
                self.report_content.append(f"\n  列: {col}")
                value_counts = self.data[col].value_counts().head(10)
                for value, count in value_counts.items():
                    percentage = (count / len(self.data)) * 100
                    self.report_content.append(f"    {str(value):20s}: {count:4d} ({percentage:5.2f}%)")
        
        self.report_content.append("")
    
    def _add_correlation_analysis(self):
        numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
        
        if len(numeric_cols) >= 2:
            self.report_content.append("-" * 80)
            self.report_content.append("三、相关性分析")
            self.report_content.append("-" * 80)
            
            corr_matrix = self.analyzer.correlation_analysis(numeric_cols)
            self.report_content.append("\n3.1 相关系数矩阵 (Pearson):")
            corr_str = corr_matrix.to_string()
            for line in corr_str.split('\n'):
                self.report_content.append(f"  {line}")
            
            self.report_content.append("\n3.2 强相关性列对 (|r| > 0.7):")
            strong_corr = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i + 1, len(corr_matrix.columns)):
                    corr_val = corr_matrix.iloc[i, j]
                    if abs(corr_val) > 0.7:
                        strong_corr.append((corr_matrix.columns[i], corr_matrix.columns[j], corr_val))
            
            if strong_corr:
                for col1, col2, corr in strong_corr:
                    self.report_content.append(f"  {col1} - {col2}: {corr:.4f}")
            else:
                self.report_content.append("  未发现强相关性列对")
            
            self.report_content.append("")
    
    def _generate_visualizations(self):
        self.report_content.append("-" * 80)
        self.report_content.append("四、可视化图表")
        self.report_content.append("-" * 80)
        
        numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
        charts_generated = []
        
        if len(numeric_cols) >= 2:
            try:
                corr_matrix = self.analyzer.correlation_analysis(numeric_cols)
                save_path = os.path.join(self.output_dir, "correlation_heatmap.png")
                self.visualizer.heatmap(corr_matrix, title="相关性热力图", 
                                       save_path=save_path, figsize=(10, 8))
                charts_generated.append("correlation_heatmap.png")
            except Exception as e:
                self.report_content.append(f"  热力图生成失败: {str(e)}")
        
        if numeric_cols:
            try:
                save_path = os.path.join(self.output_dir, "distribution_histogram.png")
                self.visualizer.histogram(numeric_cols[0], title=f"{numeric_cols[0]}分布直方图",
                                         save_path=save_path)
                charts_generated.append("distribution_histogram.png")
            except Exception as e:
                self.report_content.append(f"  直方图生成失败: {str(e)}")
        
        if len(numeric_cols) >= 2:
            try:
                save_path = os.path.join(self.output_dir, "scatter_plot.png")
                self.visualizer.scatter_plot(numeric_cols[0], numeric_cols[1],
                                            title=f"{numeric_cols[0]} vs {numeric_cols[1]}散点图",
                                            save_path=save_path, add_regression=True)
                charts_generated.append("scatter_plot.png")
            except Exception as e:
                self.report_content.append(f"  散点图生成失败: {str(e)}")
        
        if charts_generated:
            self.report_content.append("\n已生成以下图表:")
            for chart in charts_generated:
                self.report_content.append(f"  - {chart}")
        else:
            self.report_content.append("\n未生成图表")
        
        self.report_content.append("")
        self.visualizer.close_all()
    
    def _add_footer(self):
        self.report_content.append("-" * 80)
        self.report_content.append("报告生成完成")
        self.report_content.append("-" * 80)
    
    def save_report(self, filename: Optional[str] = None) -> str:
        if filename is None:
            filename = f"analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        if not filename.endswith('.txt'):
            filename += '.txt'
        
        filepath = os.path.join(self.output_dir, filename)
        
        report_text = self.generate_full_report()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        print(f"报告已保存至: {filepath}")
        return filepath
    
    def export_to_excel(self, filename: Optional[str] = None, 
                       sheets: Optional[Dict[str, pd.DataFrame]] = None) -> str:
        if filename is None:
            filename = f"analysis_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        if not filename.endswith('.xlsx'):
            filename += '.xlsx'
        
        filepath = os.path.join(self.output_dir, filename)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            if sheets:
                for sheet_name, df in sheets.items():
                    df.to_excel(writer, sheet_name=sheet_name, index=True)
            else:
                self.data.to_excel(writer, sheet_name='原始数据', index=False)
                
                numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
                if numeric_cols:
                    stats = self.analyzer.descriptive_statistics(numeric_cols)
                    stats.to_excel(writer, sheet_name='描述性统计')
                    
                    if len(numeric_cols) >= 2:
                        corr = self.analyzer.correlation_analysis(numeric_cols)
                        corr.to_excel(writer, sheet_name='相关性分析')
        
        print(f"Excel文件已保存至: {filepath}")
        return filepath
