import pandas as pd
import os
from typing import Optional, Dict, Any


class DataLoader:
    def __init__(self):
        self.data: Optional[pd.DataFrame] = None
        self.file_path: Optional[str] = None
        self.file_info: Dict[str, Any] = {}

    def load_csv(self, file_path: str, encoding: str = 'utf-8', 
                 separator: str = ',', **kwargs) -> pd.DataFrame:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        try:
            self.data = pd.read_csv(file_path, encoding=encoding, 
                                   sep=separator, **kwargs)
            self.file_path = file_path
            self._update_file_info()
            return self.data
        except Exception as e:
            raise ValueError(f"CSV文件读取失败: {str(e)}")

    def load_excel(self, file_path: str, sheet_name: str = 0, 
                   **kwargs) -> pd.DataFrame:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        if not file_path.lower().endswith(('.xlsx', '.xls')):
            raise ValueError("文件格式不正确，仅支持.xlsx和.xls格式")
        
        try:
            self.data = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
            self.file_path = file_path
            self._update_file_info()
            return self.data
        except Exception as e:
            raise ValueError(f"Excel文件读取失败: {str(e)}")

    def load_json(self, file_path: str, encoding: str = 'utf-8',
                  orient: str = 'records', **kwargs) -> pd.DataFrame:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        try:
            self.data = pd.read_json(file_path, encoding=encoding,
                                    orient=orient, **kwargs)
            self.file_path = file_path
            self._update_file_info()
            return self.data
        except Exception as e:
            raise ValueError(f"JSON文件读取失败: {str(e)}")

    def load_file(self, file_path: str, encoding: str = 'utf-8', 
                   **kwargs) -> pd.DataFrame:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.csv':
            return self.load_csv(file_path, encoding=encoding, **kwargs)
        elif ext in ('.xlsx', '.xls'):
            return self.load_excel(file_path, **kwargs)
        elif ext == '.json':
            return self.load_json(file_path, encoding=encoding, **kwargs)
        else:
            raise ValueError(f"不支持的文件格式: {ext}")

    def _update_file_info(self):
        if self.data is not None:
            self.file_info = {
                'file_path': self.file_path,
                'rows': len(self.data),
                'columns': len(self.data.columns),
                'column_names': list(self.data.columns),
                'dtypes': self.data.dtypes.to_dict(),
                'memory_usage': self.data.memory_usage(deep=True).sum(),
                'missing_values': self.data.isnull().sum().to_dict()
            }

    def get_info(self) -> Dict[str, Any]:
        return self.file_info

    def display_info(self) -> str:
        if self.data is None:
            return "尚未加载数据"
        
        info_str = "=" * 50 + "\n"
        info_str += "数据基本信息\n"
        info_str += "=" * 50 + "\n"
        info_str += f"文件路径: {self.file_info.get('file_path', 'N/A')}\n"
        info_str += f"行数: {self.file_info.get('rows', 0)}\n"
        info_str += f"列数: {self.file_info.get('columns', 0)}\n"
        info_str += f"内存占用: {self.file_info.get('memory_usage', 0) / 1024:.2f} KB\n"
        info_str += "\n列信息:\n"
        info_str += "-" * 50 + "\n"
        
        for col, dtype in self.file_info.get('dtypes', {}).items():
            missing = self.file_info.get('missing_values', {}).get(col, 0)
            info_str += f"  {col}: {dtype} (缺失值: {missing})\n"
        
        info_str += "=" * 50 + "\n"
        return info_str

    def get_data(self) -> Optional[pd.DataFrame]:
        return self.data

    def get_head(self, n: int = 5) -> Optional[pd.DataFrame]:
        if self.data is not None:
            return self.data.head(n)
        return None

    def get_tail(self, n: int = 5) -> Optional[pd.DataFrame]:
        if self.data is not None:
            return self.data.tail(n)
        return None

    def get_sample(self, n: int = 5, random_state: int = None) -> Optional[pd.DataFrame]:
        if self.data is not None:
            return self.data.sample(n=n, random_state=random_state)
        return None
