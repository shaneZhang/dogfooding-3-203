import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any, Union


class DataAnalyzer:
    def __init__(self, data: pd.DataFrame):
        self.data = data

    def descriptive_statistics(self, columns: List[str] = None) -> pd.DataFrame:
        if columns is None:
            columns = self.data.select_dtypes(include=['number']).columns.tolist()
        else:
            for col in columns:
                if col not in self.data.columns:
                    raise ValueError(f"列 '{col}' 不存在")
        
        if not columns:
            raise ValueError("没有可分析的数值列")
        
        stats_df = self.data[columns].describe()
        
        additional_stats = pd.DataFrame({
            col: {
                'variance': self.data[col].var(),
                'skewness': self.data[col].skew(),
                'kurtosis': self.data[col].kurtosis(),
                'missing_count': self.data[col].isnull().sum(),
                'missing_percent': (self.data[col].isnull().sum() / len(self.data)) * 100
            }
            for col in columns
        }).T
        
        result = pd.concat([stats_df.T, additional_stats], axis=1)
        return result

    def correlation_analysis(self, method: str = 'pearson',
                            columns: List[str] = None) -> pd.DataFrame:
        if method not in ('pearson', 'kendall', 'spearman'):
            raise ValueError("method必须是'pearson', 'kendall'或'spearman'")
        
        if columns is None:
            columns = self.data.select_dtypes(include=['number']).columns.tolist()
        else:
            for col in columns:
                if col not in self.data.columns:
                    raise ValueError(f"列 '{col}' 不存在")
        
        if len(columns) < 2:
            raise ValueError("至少需要两列进行相关性分析")
        
        corr_matrix = self.data[columns].corr(method=method)
        return corr_matrix

    def group_statistics(self, group_column: str, 
                        value_columns: List[str] = None,
                        agg_funcs: List[str] = None) -> pd.DataFrame:
        if group_column not in self.data.columns:
            raise ValueError(f"分组列 '{group_column}' 不存在")
        
        if value_columns is None:
            value_columns = self.data.select_dtypes(include=['number']).columns.tolist()
            if group_column in value_columns:
                value_columns.remove(group_column)
        else:
            for col in value_columns:
                if col not in self.data.columns:
                    raise ValueError(f"值列 '{col}' 不存在")
        
        if agg_funcs is None:
            agg_funcs = ['mean', 'std', 'min', 'max', 'count']
        
        agg_dict = {col: agg_funcs for col in value_columns}
        result = self.data.groupby(group_column).agg(agg_dict)
        result.columns = ['_'.join(col) if isinstance(col, tuple) else col 
                         for col in result.columns]
        result = result.reset_index()
        return result

    def cross_tabulation(self, row_column: str, 
                        col_column: str,
                        values: str = None,
                        aggfunc: str = 'count') -> pd.DataFrame:
        if row_column not in self.data.columns:
            raise ValueError(f"行列 '{row_column}' 不存在")
        if col_column not in self.data.columns:
            raise ValueError(f"列 '{col_column}' 不存在")
        
        if values:
            crosstab = pd.crosstab(
                self.data[row_column],
                self.data[col_column],
                values=self.data[values],
                aggfunc=aggfunc
            )
        else:
            crosstab = pd.crosstab(
                self.data[row_column],
                self.data[col_column]
            )
        
        return crosstab

    def frequency_analysis(self, column: str, 
                          normalize: bool = False) -> pd.DataFrame:
        if column not in self.data.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        freq = self.data[column].value_counts(normalize=normalize)
        freq_df = pd.DataFrame({
            'value': freq.index,
            'frequency': freq.values
        })
        
        if not normalize:
            freq_df['percentage'] = (freq_df['frequency'] / freq_df['frequency'].sum()) * 100
        
        return freq_df

    def outlier_detection(self, column: str, 
                         method: str = 'iqr',
                         threshold: float = 1.5) -> pd.DataFrame:
        if column not in self.data.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        if not pd.api.types.is_numeric_dtype(self.data[column]):
            raise ValueError(f"列 '{column}' 不是数值类型")
        
        col_data = self.data[column].dropna()
        
        if method == 'iqr':
            Q1 = col_data.quantile(0.25)
            Q3 = col_data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR
            outliers = self.data[(self.data[column] < lower_bound) | 
                                (self.data[column] > upper_bound)]
        elif method == 'zscore':
            mean = col_data.mean()
            std = col_data.std()
            z_scores = np.abs((self.data[column] - mean) / std)
            outliers = self.data[z_scores > threshold]
        else:
            raise ValueError(f"不支持的方法: {method}")
        
        return outliers

    def time_series_analysis(self, date_column: str, 
                            value_column: str,
                            freq: str = 'M') -> pd.DataFrame:
        if date_column not in self.data.columns:
            raise ValueError(f"日期列 '{date_column}' 不存在")
        if value_column not in self.data.columns:
            raise ValueError(f"值列 '{value_column}' 不存在")
        
        temp_data = self.data.copy()
        temp_data[date_column] = pd.to_datetime(temp_data[date_column], errors='coerce')
        temp_data = temp_data.dropna(subset=[date_column, value_column])
        temp_data = temp_data.set_index(date_column)
        
        resampled = temp_data[value_column].resample(freq).agg(['mean', 'std', 'min', 'max', 'count'])
        resampled = resampled.reset_index()
        resampled.columns = [date_column, 'mean', 'std', 'min', 'max', 'count']
        
        return resampled

    def distribution_analysis(self, column: str, 
                             bins: int = 10) -> Dict[str, Any]:
        if column not in self.data.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        col_data = self.data[column].dropna()
        
        result = {
            'histogram': None,
            'statistics': {}
        }
        
        if pd.api.types.is_numeric_dtype(col_data):
            hist, bin_edges = np.histogram(col_data, bins=bins)
            result['histogram'] = {
                'counts': hist.tolist(),
                'bin_edges': bin_edges.tolist()
            }
            result['statistics'] = {
                'mean': float(col_data.mean()),
                'median': float(col_data.median()),
                'std': float(col_data.std()),
                'skewness': float(col_data.skew()),
                'kurtosis': float(col_data.kurtosis())
            }
        else:
            value_counts = col_data.value_counts()
            result['histogram'] = {
                'counts': value_counts.values.tolist(),
                'labels': value_counts.index.tolist()
            }
        
        return result

    def summary_report(self) -> Dict[str, Any]:
        report = {
            'basic_info': {
                'rows': len(self.data),
                'columns': len(self.data.columns),
                'memory_usage': self.data.memory_usage(deep=True).sum() / 1024
            },
            'column_types': self.data.dtypes.astype(str).to_dict(),
            'missing_values': self.data.isnull().sum().to_dict(),
            'missing_percentage': (self.data.isnull().sum() / len(self.data) * 100).to_dict(),
            'numeric_summary': None,
            'categorical_summary': None
        }
        
        numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
        if numeric_cols:
            report['numeric_summary'] = self.data[numeric_cols].describe().to_dict()
        
        categorical_cols = self.data.select_dtypes(include=['object', 'category']).columns.tolist()
        if categorical_cols:
            cat_summary = {}
            for col in categorical_cols:
                cat_summary[col] = {
                    'unique_values': self.data[col].nunique(),
                    'top_value': str(self.data[col].mode().iloc[0]) if len(self.data[col].mode()) > 0 else None,
                    'top_frequency': int(self.data[col].value_counts().iloc[0]) if len(self.data[col]) > 0 else 0
                }
            report['categorical_summary'] = cat_summary
        
        return report
