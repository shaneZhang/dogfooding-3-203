import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Union


class DataProcessor:
    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.data = df

    def set_data(self, df: pd.DataFrame) -> None:
        self.data = df

    def drop_missing(self, axis: int = 0, subset: Optional[List[str]] = None) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        self.data = self.data.dropna(axis=axis, subset=subset)
        return self.data

    def fill_missing(self, columns: Optional[List[str]] = None, 
                     strategy: str = "mean", fill_value: Any = None) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if columns is None:
            columns = self.data.columns[self.data.isnull().any()].tolist()
        
        for col in columns:
            if strategy == "mean":
                if pd.api.types.is_numeric_dtype(self.data[col]):
                    self.data[col] = self.data[col].fillna(self.data[col].mean())
            elif strategy == "median":
                if pd.api.types.is_numeric_dtype(self.data[col]):
                    self.data[col] = self.data[col].fillna(self.data[col].median())
            elif strategy == "mode":
                self.data[col] = self.data[col].fillna(self.data[col].mode()[0])
            elif strategy == "value":
                self.data[col] = self.data[col].fillna(fill_value)
            elif strategy == "ffill":
                self.data[col] = self.data[col].ffill()
            elif strategy == "bfill":
                self.data[col] = self.data[col].bfill()
        
        return self.data

    def convert_type(self, column: str, dtype: str, **kwargs) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if dtype == "numeric":
            self.data[column] = pd.to_numeric(self.data[column], errors="coerce", **kwargs)
        elif dtype == "string":
            self.data[column] = self.data[column].astype(str)
        elif dtype == "datetime":
            self.data[column] = pd.to_datetime(self.data[column], errors="coerce", **kwargs)
        elif dtype == "category":
            self.data[column] = self.data[column].astype("category")
        else:
            self.data[column] = self.data[column].astype(dtype)
        
        return self.data

    def filter_rows(self, condition: str) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        self.data = self.data.query(condition)
        return self.data

    def filter_by_value(self, column: str, values: List[Any]) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        self.data = self.data[self.data[column].isin(values)]
        return self.data

    def sort_data(self, columns: Union[str, List[str]], 
                  ascending: Union[bool, List[bool]] = True) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        self.data = self.data.sort_values(by=columns, ascending=ascending)
        return self.data

    def get_basic_stats(self, columns: Optional[List[str]] = None) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        stats = pd.DataFrame({
            "均值": self.data[columns].mean(),
            "中位数": self.data[columns].median(),
            "最大值": self.data[columns].max(),
            "最小值": self.data[columns].min(),
            "标准差": self.data[columns].std(),
            "方差": self.data[columns].var(),
            "非空数量": self.data[columns].count()
        })
        return stats

    def group_by(self, group_columns: Union[str, List[str]], 
                 agg_columns: Optional[List[str]] = None,
                 agg_funcs: List[str] = ["mean", "sum", "count"]) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if agg_columns is None:
            agg_columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        result = self.data.groupby(group_columns)[agg_columns].agg(agg_funcs)
        return result

    def remove_duplicates(self, subset: Optional[List[str]] = None) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        self.data = self.data.drop_duplicates(subset=subset)
        return self.data

    def rename_columns(self, column_mapping: Dict[str, str]) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        self.data = self.data.rename(columns=column_mapping)
        return self.data

    def select_columns(self, columns: List[str]) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        self.data = self.data[columns]
        return self.data

    def get_sample(self, n: int = 5) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("未加载数据")
        return self.data.head(n)
