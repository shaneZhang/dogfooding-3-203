import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any, Union
from scipy import stats


class DataAnalyzer:
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
    
    def descriptive_statistics(self, columns: Optional[List[str]] = None) -> pd.DataFrame:
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()

        if not columns:
            return pd.DataFrame()

        desc_stats = self.data[columns].describe()

        additional_stats = {}
        additional_stats['variance'] = self.data[columns].var()
        additional_stats['skewness'] = self.data[columns].skew()
        additional_stats['kurtosis'] = self.data[columns].kurtosis()
        additional_stats['range'] = self.data[columns].max() - self.data[columns].min()
        additional_stats['cv'] = self.data[columns].std() / self.data[columns].mean()

        additional_df = pd.DataFrame(additional_stats)

        result = pd.concat([desc_stats, additional_df.T], axis=0)
        return result
    
    def correlation_analysis(self, columns: Optional[List[str]] = None, 
                            method: str = 'pearson') -> pd.DataFrame:
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(columns) < 2:
            return pd.DataFrame()
        
        corr_matrix = self.data[columns].corr(method=method)
        return corr_matrix
    
    def group_analysis(self, group_columns: Union[str, List[str]], 
                      agg_dict: Optional[Dict[str, Union[str, List[str]]]] = None) -> pd.DataFrame:
        if isinstance(group_columns, str):
            group_columns = [group_columns]
        
        if agg_dict is None:
            numeric_cols = self.data.select_dtypes(include=[np.number]).columns.tolist()
            agg_dict = {col: ['mean', 'std', 'min', 'max', 'count'] for col in numeric_cols if col not in group_columns}
        
        grouped = self.data.groupby(group_columns).agg(agg_dict)
        grouped.columns = ['_'.join(col).strip() if isinstance(col, tuple) else col for col in grouped.columns.values]
        grouped = grouped.reset_index()
        
        return grouped
    
    def cross_analysis(self, row_column: str, col_column: str, 
                      value_column: Optional[str] = None,
                      agg_func: str = 'count') -> pd.DataFrame:
        if value_column is None:
            cross_tab = pd.crosstab(self.data[row_column], self.data[col_column])
        else:
            if agg_func == 'count':
                cross_tab = pd.crosstab(self.data[row_column], self.data[col_column], 
                                       values=self.data[value_column], aggfunc='count')
            elif agg_func == 'sum':
                cross_tab = pd.crosstab(self.data[row_column], self.data[col_column], 
                                       values=self.data[value_column], aggfunc='sum')
            elif agg_func == 'mean':
                cross_tab = pd.crosstab(self.data[row_column], self.data[col_column], 
                                       values=self.data[value_column], aggfunc='mean')
            elif agg_func == 'max':
                cross_tab = pd.crosstab(self.data[row_column], self.data[col_column], 
                                       values=self.data[value_column], aggfunc='max')
            elif agg_func == 'min':
                cross_tab = pd.crosstab(self.data[row_column], self.data[col_column], 
                                       values=self.data[value_column], aggfunc='min')
            else:
                cross_tab = pd.crosstab(self.data[row_column], self.data[col_column], 
                                       values=self.data[value_column], aggfunc=agg_func)
        
        cross_tab['总计'] = cross_tab.sum(axis=1)
        cross_tab.loc['总计'] = cross_tab.sum()
        
        return cross_tab
    
    def outlier_detection(self, columns: Optional[List[str]] = None, 
                         method: str = 'iqr') -> Dict[str, Any]:
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        outliers = {}
        
        for col in columns:
            if method == 'iqr':
                Q1 = self.data[col].quantile(0.25)
                Q3 = self.data[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                outlier_mask = (self.data[col] < lower_bound) | (self.data[col] > upper_bound)
            elif method == 'zscore':
                z_scores = np.abs(stats.zscore(self.data[col].dropna()))
                outlier_mask = pd.Series(False, index=self.data.index)
                outlier_mask[self.data[col].dropna().index] = z_scores > 3
            
            outliers[col] = {
                'count': outlier_mask.sum(),
                'percentage': (outlier_mask.sum() / len(self.data)) * 100,
                'lower_bound': lower_bound if method == 'iqr' else None,
                'upper_bound': upper_bound if method == 'iqr' else None,
                'outlier_indices': self.data[outlier_mask].index.tolist()
            }
        
        return outliers
    
    def distribution_analysis(self, column: str) -> Dict[str, Any]:
        if column not in self.data.columns:
            raise Exception(f"列 '{column}' 不存在")
        
        series = self.data[column].dropna()
        
        if pd.api.types.is_numeric_dtype(self.data[column]):
            distribution = {
                'mean': series.mean(),
                'median': series.median(),
                'std': series.std(),
                'skewness': series.skew(),
                'kurtosis': series.kurtosis(),
                'min': series.min(),
                'max': series.max(),
                'range': series.max() - series.min()
            }
            
            shapiro_stat, shapiro_p = stats.shapiro(series.sample(min(5000, len(series))))
            distribution['normality_test'] = {
                'shapiro_statistic': shapiro_stat,
                'shapiro_p_value': shapiro_p,
                'is_normal': shapiro_p > 0.05
            }
        else:
            value_counts = series.value_counts()
            distribution = {
                'unique_count': series.nunique(),
                'most_frequent': value_counts.index[0] if len(value_counts) > 0 else None,
                'most_frequent_count': value_counts.iloc[0] if len(value_counts) > 0 else 0,
                'value_distribution': value_counts.head(10).to_dict()
            }
        
        return distribution
    
    def trend_analysis(self, time_column: str, value_column: str, 
                      freq: Optional[str] = None) -> pd.DataFrame:
        if time_column not in self.data.columns:
            raise Exception(f"时间列 '{time_column}' 不存在")
        if value_column not in self.data.columns:
            raise Exception(f"值列 '{value_column}' 不存在")
        
        df_copy = self.data.copy()
        df_copy[time_column] = pd.to_datetime(df_copy[time_column])
        df_copy = df_copy.sort_values(time_column)
        
        if freq:
            df_copy = df_copy.set_index(time_column)
            trend = df_copy[value_column].resample(freq).agg(['mean', 'sum', 'count', 'std'])
            trend = trend.reset_index()
        else:
            trend = df_copy[[time_column, value_column]].copy()
            trend['rolling_mean'] = trend[value_column].rolling(window=7, min_periods=1).mean()
        
        return trend
    
    def get_column_stats(self, column: str) -> Dict[str, Any]:
        if column not in self.data.columns:
            raise Exception(f"列 '{column}' 不存在")
        
        series = self.data[column]
        stats_dict = {
            'column_name': column,
            'dtype': str(series.dtype),
            'total_count': len(series),
            'null_count': series.isnull().sum(),
            'null_percentage': (series.isnull().sum() / len(series)) * 100,
            'unique_count': series.nunique()
        }
        
        if pd.api.types.is_numeric_dtype(series):
            stats_dict.update({
                'min': series.min(),
                'max': series.max(),
                'mean': series.mean(),
                'median': series.median(),
                'std': series.std()
            })
        
        return stats_dict
