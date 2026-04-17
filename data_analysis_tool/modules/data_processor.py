import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any, Union


class DataProcessor:
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
    
    def handle_missing_values(self, strategy: str = "drop", fill_value: Any = None, 
                             columns: Optional[List[str]] = None) -> pd.DataFrame:
        if columns is None:
            columns = self.data.columns.tolist()
        
        if strategy == "drop":
            self.data = self.data.dropna(subset=columns)
        elif strategy == "fill":
            if fill_value is not None:
                self.data[columns] = self.data[columns].fillna(fill_value)
            else:
                for col in columns:
                    if self.data[col].dtype in ['int64', 'float64']:
                        self.data[col] = self.data[col].fillna(self.data[col].mean())
                    else:
                        self.data[col] = self.data[col].fillna(self.data[col].mode()[0] if not self.data[col].mode().empty else "未知")
        elif strategy == "fill_zero":
            self.data[columns] = self.data[columns].fillna(0)
        elif strategy == "fill_mean":
            for col in columns:
                if self.data[col].dtype in ['int64', 'float64']:
                    self.data[col] = self.data[col].fillna(self.data[col].mean())
        elif strategy == "fill_median":
            for col in columns:
                if self.data[col].dtype in ['int64', 'float64']:
                    self.data[col] = self.data[col].fillna(self.data[col].median())
        
        return self.data
    
    def convert_data_type(self, column: str, target_type: str, 
                         date_format: Optional[str] = None) -> pd.DataFrame:
        try:
            if target_type == "numeric":
                self.data[column] = pd.to_numeric(self.data[column], errors='coerce')
            elif target_type == "string":
                self.data[column] = self.data[column].astype(str)
            elif target_type == "datetime":
                if date_format:
                    self.data[column] = pd.to_datetime(self.data[column], format=date_format, errors='coerce')
                else:
                    self.data[column] = pd.to_datetime(self.data[column], errors='coerce')
            elif target_type == "category":
                self.data[column] = self.data[column].astype('category')
            elif target_type == "int":
                self.data[column] = self.data[column].astype('int64')
            elif target_type == "float":
                self.data[column] = self.data[column].astype('float64')
        except Exception as e:
            raise Exception(f"转换数据类型失败: {str(e)}")
        
        return self.data
    
    def filter_data(self, conditions: List[Dict[str, Any]]) -> pd.DataFrame:
        mask = pd.Series([True] * len(self.data), index=self.data.index)
        
        for condition in conditions:
            column = condition.get('column')
            operator = condition.get('operator')
            value = condition.get('value')
            
            if column not in self.data.columns:
                continue
            
            if operator == 'eq':
                mask &= (self.data[column] == value)
            elif operator == 'ne':
                mask &= (self.data[column] != value)
            elif operator == 'gt':
                mask &= (self.data[column] > value)
            elif operator == 'gte':
                mask &= (self.data[column] >= value)
            elif operator == 'lt':
                mask &= (self.data[column] < value)
            elif operator == 'lte':
                mask &= (self.data[column] <= value)
            elif operator == 'in':
                mask &= (self.data[column].isin(value))
            elif operator == 'contains':
                mask &= (self.data[column].astype(str).str.contains(str(value), na=False))
            elif operator == 'startswith':
                mask &= (self.data[column].astype(str).str.startswith(str(value), na=False))
            elif operator == 'endswith':
                mask &= (self.data[column].astype(str).str.endswith(str(value), na=False))
        
        self.data = self.data[mask]
        return self.data
    
    def sort_data(self, columns: Union[str, List[str]], 
                  ascending: Union[bool, List[bool]] = True) -> pd.DataFrame:
        if isinstance(columns, str):
            columns = [columns]
        if isinstance(ascending, bool):
            ascending = [ascending] * len(columns)
        
        self.data = self.data.sort_values(by=columns, ascending=ascending)
        return self.data
    
    def calculate_statistics(self, columns: Optional[List[str]] = None) -> pd.DataFrame:
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        stats = self.data[columns].agg(['count', 'mean', 'median', 'std', 'min', 'max'])
        stats.loc['range'] = stats.loc['max'] - stats.loc['min']
        stats.loc['q25'] = self.data[columns].quantile(0.25)
        stats.loc['q75'] = self.data[columns].quantile(0.75)
        stats.loc['iqr'] = stats.loc['q75'] - stats.loc['q25']
        
        return stats
    
    def group_by(self, group_columns: Union[str, List[str]], 
                 agg_columns: Optional[Dict[str, List[str]]] = None) -> pd.DataFrame:
        if isinstance(group_columns, str):
            group_columns = [group_columns]
        
        if agg_columns is None:
            numeric_cols = self.data.select_dtypes(include=[np.number]).columns.tolist()
            agg_columns = {col: ['mean', 'sum', 'count'] for col in numeric_cols if col not in group_columns}
        
        grouped = self.data.groupby(group_columns).agg(agg_columns)
        grouped.columns = ['_'.join(col).strip() if isinstance(col, tuple) else col for col in grouped.columns.values]
        grouped = grouped.reset_index()
        
        return grouped
    
    def add_column(self, column_name: str, values: Union[pd.Series, List, Any]) -> pd.DataFrame:
        self.data[column_name] = values
        return self.data
    
    def drop_columns(self, columns: Union[str, List[str]]) -> pd.DataFrame:
        if isinstance(columns, str):
            columns = [columns]
        self.data = self.data.drop(columns=columns, errors='ignore')
        return self.data
    
    def rename_columns(self, rename_dict: Dict[str, str]) -> pd.DataFrame:
        self.data = self.data.rename(columns=rename_dict)
        return self.data
    
    def remove_duplicates(self, subset: Optional[List[str]] = None, 
                         keep: str = 'first') -> pd.DataFrame:
        self.data = self.data.drop_duplicates(subset=subset, keep=keep)
        return self.data
    
    def get_data(self) -> pd.DataFrame:
        return self.data
    
    def set_data(self, data: pd.DataFrame):
        self.data = data.copy()
