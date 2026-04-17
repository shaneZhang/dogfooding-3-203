import pandas as pd
from typing import Optional, Dict, Any, List
from datetime import datetime
import os

from data_analyzer import DataAnalyzer
from visualizer import Visualizer


class ReportGenerator:
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.analyzer = DataAnalyzer(data)
        self.visualizer = Visualizer(data)
        self.report_content = []

    def add_section(self, title: str, content: str):
        self.report_content.append({
            'type': 'section',
            'title': title,
            'content': content
        })

    def add_table(self, title: str, dataframe: pd.DataFrame):
        self.report_content.append({
            'type': 'table',
            'title': title,
            'data': dataframe
        })

    def add_text(self, content: str):
        self.report_content.append({
            'type': 'text',
            'content': content
        })

    def generate_basic_info(self) -> str:
        info = self.analyzer.summary_report()
        
        content = []
        content.append("=" * 60)
        content.append("数据概览")
        content.append("=" * 60)
        content.append(f"报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        content.append("")
        content.append("基本信息:")
        content.append("-" * 40)
        content.append(f"  数据行数: {info['basic_info']['rows']}")
        content.append(f"  数据列数: {info['basic_info']['columns']}")
        content.append(f"  内存占用: {info['basic_info']['memory_usage']:.2f} KB")
        content.append("")
        
        content.append("列信息:")
        content.append("-" * 40)
        for col, dtype in info['column_types'].items():
            missing = info['missing_values'].get(col, 0)
            missing_pct = info['missing_percentage'].get(col, 0)
            content.append(f"  {col}: {dtype} (缺失: {missing}, {missing_pct:.2f}%)")
        content.append("")
        
        return "\n".join(content)

    def generate_statistics_report(self) -> str:
        content = []
        content.append("=" * 60)
        content.append("统计分析结果")
        content.append("=" * 60)
        
        numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
        if numeric_cols:
            content.append("")
            content.append("数值型列统计:")
            content.append("-" * 40)
            stats = self.analyzer.descriptive_statistics(numeric_cols)
            content.append(stats.to_string())
        
        categorical_cols = self.data.select_dtypes(include=['object', 'category']).columns.tolist()
        if categorical_cols:
            content.append("")
            content.append("分类型列统计:")
            content.append("-" * 40)
            for col in categorical_cols:
                freq = self.analyzer.frequency_analysis(col)
                content.append(f"\n  {col}:")
                content.append(f"    唯一值数量: {len(freq)}")
                if len(freq) <= 10:
                    for _, row in freq.head(5).iterrows():
                        content.append(f"    {row['value']}: {row['frequency']} ({row['percentage']:.2f}%)")
        
        return "\n".join(content)

    def generate_correlation_report(self, method: str = 'pearson') -> str:
        content = []
        content.append("=" * 60)
        content.append("相关性分析")
        content.append("=" * 60)
        
        numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
        if len(numeric_cols) >= 2:
            corr = self.analyzer.correlation_analysis(method=method, columns=numeric_cols)
            content.append(f"\n相关性矩阵 ({method}):")
            content.append("-" * 40)
            content.append(corr.round(3).to_string())
            
            content.append("\n\n强相关性 (|r| > 0.7):")
            content.append("-" * 40)
            strong_corr = []
            for i in range(len(corr.columns)):
                for j in range(i + 1, len(corr.columns)):
                    col1, col2 = corr.columns[i], corr.columns[j]
                    r = corr.iloc[i, j]
                    if abs(r) > 0.7:
                        strong_corr.append(f"  {col1} <-> {col2}: r = {r:.3f}")
            
            if strong_corr:
                content.extend(strong_corr)
            else:
                content.append("  未发现强相关性")
        else:
            content.append("  数值列不足，无法进行相关性分析")
        
        return "\n".join(content)

    def generate_full_report(self, include_correlation: bool = True,
                            output_path: str = None) -> str:
        report = []
        
        report.append("=" * 60)
        report.append("数据分析报告")
        report.append("=" * 60)
        report.append("")
        
        report.append(self.generate_basic_info())
        report.append("")
        
        report.append(self.generate_statistics_report())
        report.append("")
        
        if include_correlation:
            report.append(self.generate_correlation_report())
            report.append("")
        
        report.append("=" * 60)
        report.append("报告结束")
        report.append("=" * 60)
        
        full_report = "\n".join(report)
        
        if output_path:
            self.export_report(full_report, output_path)
        
        return full_report

    def export_report(self, content: str, filepath: str):
        directory = os.path.dirname(filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"报告已导出至: {filepath}")

    def generate_visualization_report(self, output_dir: str = 'reports/figures'):
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        generated_files = []
        
        numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
        if len(numeric_cols) >= 2:
            self.visualizer.heatmap(
                columns=numeric_cols,
                title='相关性热力图'
            )
            filepath = os.path.join(output_dir, 'correlation_heatmap.png')
            self.visualizer.save_figure(filepath)
            self.visualizer.close_figure()
            generated_files.append(filepath)
        
        for col in numeric_cols[:5]:
            self.visualizer.histogram(
                column=col,
                title=f'{col} 分布直方图',
                xlabel=col,
                bins=20
            )
            filepath = os.path.join(output_dir, f'{col}_histogram.png')
            self.visualizer.save_figure(filepath)
            self.visualizer.close_figure()
            generated_files.append(filepath)
        
        categorical_cols = self.data.select_dtypes(include=['object', 'category']).columns.tolist()
        for col in categorical_cols[:3]:
            freq_data = self.analyzer.frequency_analysis(col).head(10)
            
            self.visualizer.bar_plot(
                x_column='value',
                y_column='frequency',
                title=f'{col} 频率分布',
                xlabel=col,
                ylabel='频率'
            )
            self.visualizer.fig.clear()
            self.visualizer.ax.bar(freq_data['value'].astype(str), freq_data['frequency'])
            self.visualizer.ax.set_title(f'{col} 频率分布')
            self.visualizer.ax.set_xlabel(col)
            self.visualizer.ax.set_ylabel('频率')
            plt = self.visualizer.fig
            filepath = os.path.join(output_dir, f'{col}_bar.png')
            self.visualizer.save_figure(filepath)
            self.visualizer.close_figure()
            generated_files.append(filepath)
        
        return generated_files

    def create_summary_dataframe(self) -> pd.DataFrame:
        summary_data = []
        
        for col in self.data.columns:
            col_info = {
                '列名': col,
                '数据类型': str(self.data[col].dtype),
                '非空数量': self.data[col].count(),
                '缺失数量': self.data[col].isnull().sum(),
                '缺失率(%)': round(self.data[col].isnull().sum() / len(self.data) * 100, 2),
                '唯一值数量': self.data[col].nunique()
            }
            
            if pd.api.types.is_numeric_dtype(self.data[col]):
                col_info['最小值'] = self.data[col].min()
                col_info['最大值'] = self.data[col].max()
                col_info['均值'] = round(self.data[col].mean(), 4)
                col_info['中位数'] = self.data[col].median()
                col_info['标准差'] = round(self.data[col].std(), 4)
            else:
                col_info['最小值'] = '-'
                col_info['最大值'] = '-'
                col_info['均值'] = '-'
                col_info['中位数'] = '-'
                col_info['标准差'] = '-'
            
            summary_data.append(col_info)
        
        return pd.DataFrame(summary_data)
