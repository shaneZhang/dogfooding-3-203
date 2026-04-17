import pandas as pd
import json
import os
from typing import Optional, Dict, Any


class DataLoader:
    def __init__(self):
        self.data: Optional[pd.DataFrame] = None
        self.file_path: str = ""
        self.encoding: str = "utf-8"
    
    def load_csv(self, file_path: str, encoding: str = "utf-8", **kwargs) -> pd.DataFrame:
        try:
            self.file_path = file_path
            self.encoding = encoding
            self.data = pd.read_csv(file_path, encoding=encoding, **kwargs)
            return self.data
        except Exception as e:
            raise Exception(f"读取CSV文件失败: {str(e)}")
    
    def load_excel(self, file_path: str, sheet_name: Optional[str] = None, **kwargs) -> pd.DataFrame:
        try:
            self.file_path = file_path
            if sheet_name:
                self.data = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
            else:
                self.data = pd.read_excel(file_path, **kwargs)
            return self.data
        except Exception as e:
            raise Exception(f"读取Excel文件失败: {str(e)}")
    
    def load_json(self, file_path: str, encoding: str = "utf-8", **kwargs) -> pd.DataFrame:
        try:
            self.file_path = file_path
            self.encoding = encoding
            with open(file_path, 'r', encoding=encoding) as f:
                json_data = json.load(f)
            self.data = pd.json_normalize(json_data, **kwargs)
            return self.data
        except Exception as e:
            raise Exception(f"读取JSON文件失败: {str(e)}")
    
    def get_data_info(self) -> Dict[str, Any]:
        if self.data is None:
            return {"error": "未加载数据"}
        
        info = {
            "文件路径": self.file_path,
            "编码格式": self.encoding,
            "行数": len(self.data),
            "列数": len(self.data.columns),
            "列名": list(self.data.columns),
            "数据类型": dict(self.data.dtypes.apply(str)),
            "缺失值统计": dict(self.data.isnull().sum()),
            "内存使用": f"{self.data.memory_usage(deep=True).sum() / 1024**2:.2f} MB"
        }
        return info
    
    def preview_data(self, n: int = 5) -> pd.DataFrame:
        if self.data is None:
            raise Exception("未加载数据")
        return self.data.head(n)
    
    def get_data(self) -> Optional[pd.DataFrame]:
        return self.data
    
    def set_data(self, data: pd.DataFrame):
        self.data = data
    
    @staticmethod
    def get_supported_formats() -> list:
        return ["csv", "xlsx", "xls", "json"]
    
    @staticmethod
    def detect_file_type(file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.csv':
            return 'csv'
        elif ext in ['.xlsx', '.xls']:
            return 'excel'
        elif ext == '.json':
            return 'json'
        else:
            return 'unknown'
    
    def auto_load(self, file_path: str, **kwargs) -> pd.DataFrame:
        file_type = self.detect_file_type(file_path)
        
        if file_type == 'csv':
            return self.load_csv(file_path, **kwargs)
        elif file_type == 'excel':
            return self.load_excel(file_path, **kwargs)
        elif file_type == 'json':
            return self.load_json(file_path, **kwargs)
        else:
            raise Exception(f"不支持的文件格式: {file_path}")
