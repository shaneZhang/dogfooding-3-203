import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional


class DataAnalyzer:
    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.data = df

    def set_data(self, df: pd.DataFrame) -> None:
        self.data = df

    def descriptive_statistics(self, columns: Optional[List[str]] = None) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        desc_stats = self.data[columns].describe(include="all").T
        desc_stats["偏度"] = self.data[columns].skew()
        desc_stats["峰度"] = self.data[columns].kurt()
        desc_stats["缺失值"] = self.data[columns].isnull().sum()
        desc_stats["缺失值比例"] = self.data[columns].isnull().sum() / len(self.data) * 100
        
        return desc_stats

    def correlation_analysis(self, columns: Optional[List[str]] = None, 
                             method: str = "pearson") -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        corr_matrix = self.data[columns].corr(method=method)
        return corr_matrix

    def group_statistics(self, group_column: str, 
                         value_columns: Optional[List[str]] = None) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if value_columns is None:
            value_columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        group_stats = self.data.groupby(group_column)[value_columns].agg([
            ("计数", "count"),
            ("均值", "mean"),
            ("中位数", "median"),
            ("标准差", "std"),
            ("最小值", "min"),
            ("最大值", "max"),
            ("总和", "sum")
        ])
        
        return group_stats

    def cross_analysis(self, row_column: str, col_column: str, 
                       values: Optional[str] = None, 
                       aggfunc: str = "count") -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if values is None:
            pivot_table = pd.crosstab(
                index=self.data[row_column],
                columns=self.data[col_column],
                margins=True,
                margins_name="合计"
            )
        else:
            pivot_table = pd.pivot_table(
                self.data,
                values=values,
                index=row_column,
                columns=col_column,
                aggfunc=aggfunc,
                margins=True,
                margins_name="合计"
            )
        
        return pivot_table

    def frequency_analysis(self, column: str, normalize: bool = False) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        
        freq = self.data[column].value_counts(normalize=normalize).reset_index()
        freq.columns = [column, "频次" if not normalize else "频率"]
        freq["累计频次"] = freq["频次"].cumsum() if not normalize else freq["频率"].cumsum()
        freq["累计占比"] = freq["累计频次"] / len(self.data) * 100 if not normalize else freq["累计频次"] * 100
        
        return freq

    def outliers_detection(self, columns: Optional[List[str]] = None, 
                           method: str = "iqr") -> Dict[str, Any]:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        outliers_info = {}
        
        for col in columns:
            if method == "iqr":
                Q1 = self.data[col].quantile(0.25)
                Q3 = self.data[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                outliers = self.data[(self.data[col] < lower_bound) | (self.data[col] > upper_bound)][col]
            elif method == "zscore":
                z_scores = np.abs((self.data[col] - self.data[col].mean()) / self.data[col].std())
                outliers = self.data[z_scores > 3][col]
            else:
                raise ValueError(f"不支持的异常值检测方法: {method}")
            
            outliers_info[col] = {
                "异常值数量": len(outliers),
                "异常值比例": len(outliers) / len(self.data) * 100,
                "异常值索引": outliers.index.tolist(),
                "异常值": outliers.tolist()
            }
        
        return outliers_info

    def print_descriptive_stats(self) -> None:
        stats = self.descriptive_statistics()
        print("=" * 80)
        print("描述性统计分析")
        print("=" * 80)
        print(stats.round(4).to_string())
        print("=" * 80)

    def print_correlation_matrix(self) -> None:
        corr = self.correlation_analysis()
        print("=" * 80)
        print("相关性矩阵 (Pearson)")
        print("=" * 80)
        print(corr.round(4).to_string())
        print("=" * 80)
