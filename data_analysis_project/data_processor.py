import pandas as pd
from typing import Optional, List, Union, Dict, Any


class DataProcessor:
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
        self.original_data = data.copy()

    def handle_missing_values(self, columns: List[str] = None, 
                              method: str = 'drop', 
                              fill_value: Any = None) -> pd.DataFrame:
        if columns is None:
            columns = self.data.columns.tolist()
        
        for col in columns:
            if col not in self.data.columns:
                raise ValueError(f"列 '{col}' 不存在")
        
        if method == 'drop':
            self.data = self.data.dropna(subset=columns)
        elif method == 'fill':
            if fill_value is None:
                raise ValueError("填充模式下必须指定fill_value")
            self.data[columns] = self.data[columns].fillna(fill_value)
        elif method == 'mean':
            for col in columns:
                if pd.api.types.is_numeric_dtype(self.data[col]):
                    self.data[col] = self.data[col].fillna(self.data[col].mean())
        elif method == 'median':
            for col in columns:
                if pd.api.types.is_numeric_dtype(self.data[col]):
                    self.data[col] = self.data[col].fillna(self.data[col].median())
        elif method == 'mode':
            for col in columns:
                mode_val = self.data[col].mode()
                if len(mode_val) > 0:
                    self.data[col] = self.data[col].fillna(mode_val[0])
        elif method == 'forward':
            self.data[columns] = self.data[columns].fillna(method='ffill')
        elif method == 'backward':
            self.data[columns] = self.data[columns].fillna(method='bfill')
        else:
            raise ValueError(f"不支持的处理方法: {method}")
        
        return self.data

    def convert_type(self, column: str, target_type: str, 
                     date_format: str = None) -> pd.DataFrame:
        if column not in self.data.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        try:
            if target_type == 'numeric':
                self.data[column] = pd.to_numeric(self.data[column], errors='coerce')
            elif target_type == 'string':
                self.data[column] = self.data[column].astype(str)
            elif target_type == 'datetime':
                if date_format:
                    self.data[column] = pd.to_datetime(self.data[column], 
                                                       format=date_format, 
                                                       errors='coerce')
                else:
                    self.data[column] = pd.to_datetime(self.data[column], 
                                                       errors='coerce')
            elif target_type == 'int':
                self.data[column] = pd.to_numeric(self.data[column], 
                                                  errors='coerce').astype('Int64')
            elif target_type == 'float':
                self.data[column] = pd.to_numeric(self.data[column], 
                                                  errors='coerce').astype('float64')
            elif target_type == 'bool':
                self.data[column] = self.data[column].astype(bool)
            elif target_type == 'category':
                self.data[column] = self.data[column].astype('category')
            else:
                raise ValueError(f"不支持的目标类型: {target_type}")
        except Exception as e:
            raise ValueError(f"类型转换失败: {str(e)}")
        
        return self.data

    def filter_data(self, conditions: Dict[str, Any], 
                    operator: str = 'and') -> pd.DataFrame:
        if operator not in ('and', 'or'):
            raise ValueError("operator必须是'and'或'or'")
        
        masks = []
        for col, condition in conditions.items():
            if col not in self.data.columns:
                raise ValueError(f"列 '{col}' 不存在")
            
            if isinstance(condition, dict):
                op = condition.get('operator', '==')
                value = condition.get('value')
                
                if op == '==':
                    masks.append(self.data[col] == value)
                elif op == '!=':
                    masks.append(self.data[col] != value)
                elif op == '>':
                    masks.append(self.data[col] > value)
                elif op == '>=':
                    masks.append(self.data[col] >= value)
                elif op == '<':
                    masks.append(self.data[col] < value)
                elif op == '<=':
                    masks.append(self.data[col] <= value)
                elif op == 'in':
                    masks.append(self.data[col].isin(value))
                elif op == 'not_in':
                    masks.append(~self.data[col].isin(value))
                elif op == 'contains':
                    masks.append(self.data[col].astype(str).str.contains(value, na=False))
                elif op == 'between':
                    masks.append(self.data[col].between(value[0], value[1]))
                else:
                    raise ValueError(f"不支持的操作符: {op}")
            else:
                masks.append(self.data[col] == condition)
        
        if not masks:
            return self.data
        
        if operator == 'and':
            combined_mask = masks[0]
            for mask in masks[1:]:
                combined_mask = combined_mask & mask
        else:
            combined_mask = masks[0]
            for mask in masks[1:]:
                combined_mask = combined_mask | mask
        
        self.data = self.data[combined_mask]
        return self.data

    def sort_data(self, columns: Union[str, List[str]], 
                  ascending: Union[bool, List[bool]] = True) -> pd.DataFrame:
        if isinstance(columns, str):
            columns = [columns]
        
        for col in columns:
            if col not in self.data.columns:
                raise ValueError(f"列 '{col}' 不存在")
        
        self.data = self.data.sort_values(by=columns, ascending=ascending)
        self.data = self.data.reset_index(drop=True)
        return self.data

    def calculate_statistics(self, columns: List[str] = None) -> pd.DataFrame:
        if columns is None:
            numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
            columns = numeric_cols
        else:
            for col in columns:
                if col not in self.data.columns:
                    raise ValueError(f"列 '{col}' 不存在")
        
        stats = {}
        for col in columns:
            col_data = self.data[col]
            stats[col] = {
                'count': col_data.count(),
                'mean': col_data.mean() if pd.api.types.is_numeric_dtype(col_data) else None,
                'median': col_data.median() if pd.api.types.is_numeric_dtype(col_data) else None,
                'std': col_data.std() if pd.api.types.is_numeric_dtype(col_data) else None,
                'min': col_data.min(),
                'max': col_data.max(),
                'missing': col_data.isnull().sum()
            }
        
        return pd.DataFrame(stats).T

    def group_by(self, group_columns: Union[str, List[str]], 
                 agg_dict: Dict[str, Union[str, List[str]]]) -> pd.DataFrame:
        if isinstance(group_columns, str):
            group_columns = [group_columns]
        
        for col in group_columns:
            if col not in self.data.columns:
                raise ValueError(f"分组列 '{col}' 不存在")
        
        for agg_col in agg_dict.keys():
            if agg_col not in self.data.columns:
                raise ValueError(f"聚合列 '{agg_col}' 不存在")
        
        result = self.data.groupby(group_columns).agg(agg_dict)
        result.columns = ['_'.join(col) if isinstance(col, tuple) else col 
                         for col in result.columns]
        result = result.reset_index()
        return result

    def drop_duplicates(self, subset: List[str] = None, 
                        keep: str = 'first') -> pd.DataFrame:
        self.data = self.data.drop_duplicates(subset=subset, keep=keep)
        self.data = self.data.reset_index(drop=True)
        return self.data

    def drop_columns(self, columns: List[str]) -> pd.DataFrame:
        for col in columns:
            if col not in self.data.columns:
                raise ValueError(f"列 '{col}' 不存在")
        
        self.data = self.data.drop(columns=columns)
        return self.data

    def rename_columns(self, rename_dict: Dict[str, str]) -> pd.DataFrame:
        self.data = self.data.rename(columns=rename_dict)
        return self.data

    def add_column(self, name: str, values: Union[list, pd.Series]) -> pd.DataFrame:
        self.data[name] = values
        return self.data

    def apply_function(self, column: str, func, new_column: str = None) -> pd.DataFrame:
        if column not in self.data.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        result = self.data[column].apply(func)
        
        if new_column:
            self.data[new_column] = result
        else:
            self.data[column] = result
        
        return self.data

    def reset_data(self) -> pd.DataFrame:
        self.data = self.original_data.copy()
        return self.data

    def get_data(self) -> pd.DataFrame:
        return self.data

    def get_shape(self) -> tuple:
        return self.data.shape

    def get_columns(self) -> List[str]:
        return self.data.columns.tolist()
