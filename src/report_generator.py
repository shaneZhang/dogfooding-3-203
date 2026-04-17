import pandas as pd
import numpy as np
from datetime import datetime
import os
from typing import Optional, Dict, Any


class ReportGenerator:
    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.data = df
        self.report_content = []
        self.output_dir = "reports"
        self._ensure_output_dir()

    def set_data(self, df: pd.DataFrame) -> None:
        self.data = df

    def _ensure_output_dir(self) -> None:
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def _add_section(self, title: str, content: str) -> None:
        self.report_content.append(f"\n{'=' * 80}")
        self.report_content.append(f"{title}")
        self.report_content.append(f"{'=' * 80}")
        self.report_content.append(content)
        self.report_content.append("")

    def _add_header(self) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        header = f"""
数据分析报告
生成时间: {timestamp}
数据行数: {len(self.data) if self.data is not None else 0}
数据列数: {len(self.data.columns) if self.data is not None else 0}
        """
        self.report_content.append(header.strip())

    def add_data_overview(self) -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        memory_usage = self.data.memory_usage(deep=True).sum() / 1024 / 1024
        
        overview = f"""
文件基本信息:
  - 总行数: {len(self.data)}
  - 总列数: {len(self.data.columns)}
  - 内存占用: {memory_usage:.2f} MB
  - 重复行数: {self.data.duplicated().sum()}

列名和数据类型:
"""
        for col, dtype in self.data.dtypes.items():
            null_count = self.data[col].isnull().sum()
            null_ratio = null_count / len(self.data) * 100
            overview += f"  - {col}: {dtype}, 缺失值: {null_count} ({null_ratio:.2f}%)\n"
        
        self._add_section("一、数据概览", overview.strip())

    def add_descriptive_stats(self) -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        stats = self.data[numeric_cols].describe().round(4)
        
        self._add_section("二、描述性统计分析", stats.to_string())

    def add_correlation_analysis(self) -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) > 1:
            corr_matrix = self.data[numeric_cols].corr().round(4)
            self._add_section("三、相关性分析 (Pearson相关系数)", corr_matrix.to_string())
            
            high_corr = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i + 1, len(corr_matrix.columns)):
                    corr_value = corr_matrix.iloc[i, j]
                    if abs(corr_value) >= 0.7:
                        col1 = corr_matrix.columns[i]
                        col2 = corr_matrix.columns[j]
                        high_corr.append(f"  - {col1} vs {col2}: {corr_value:.4f}")
            
            if high_corr:
                self._add_section("高相关性变量（|r| ≥ 0.7）", "\n".join(high_corr))

    def add_group_analysis(self, group_column: str) -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        group_stats = self.data.groupby(group_column)[numeric_cols].agg(["mean", "count"]).round(4)
        
        self._add_section(f"四、分组统计分析 (按 {group_column})", group_stats.to_string())

    def generate_full_report(self, group_column: Optional[str] = None) -> str:
        self.report_content = []
        self._add_header()
        self.add_data_overview()
        self.add_descriptive_stats()
        self.add_correlation_analysis()
        
        if group_column and group_column in self.data.columns:
            self.add_group_analysis(group_column)
        
        return "\n".join(self.report_content)

    def save_report(self, filename: Optional[str] = None, 
                    group_column: Optional[str] = None) -> str:
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data_analysis_report_{timestamp}.txt"
        
        filepath = os.path.join(self.output_dir, filename)
        
        report_content = self.generate_full_report(group_column)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report_content)
        
        print(f"报告已保存至: {filepath}")
        return filepath

    def print_report(self, group_column: Optional[str] = None) -> None:
        report_content = self.generate_full_report(group_column)
        print(report_content)
