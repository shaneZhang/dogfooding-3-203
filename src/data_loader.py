import pandas as pd
import os
from typing import Optional, Dict, Any


class DataLoader:
    def __init__(self):
        self.data: Optional[pd.DataFrame] = None
        self.file_path: str = ""
        self.file_type: str = ""

    def load_csv(self, file_path: str, encoding: str = "utf-8", **kwargs) -> pd.DataFrame:
        try:
            self.data = pd.read_csv(file_path, encoding=encoding, **kwargs)
            self.file_path = file_path
            self.file_type = "csv"
            return self.data
        except Exception as e:
            raise Exception(f"读取CSV文件失败: {str(e)}")

    def load_excel(self, file_path: str, sheet_name: int = 0, **kwargs) -> pd.DataFrame:
        try:
            self.data = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
            self.file_path = file_path
            self.file_type = "excel"
            return self.data
        except Exception as e:
            raise Exception(f"读取Excel文件失败: {str(e)}")

    def load_json(self, file_path: str, encoding: str = "utf-8", **kwargs) -> pd.DataFrame:
        try:
            self.data = pd.read_json(file_path, encoding=encoding, **kwargs)
            self.file_path = file_path
            self.file_type = "json"
            return self.data
        except Exception as e:
            raise Exception(f"读取JSON文件失败: {str(e)}")

    def load_file(self, file_path: str, **kwargs) -> pd.DataFrame:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        file_ext = os.path.splitext(file_path)[1].lower()

        if file_ext == ".csv":
            return self.load_csv(file_path, **kwargs)
        elif file_ext in [".xlsx", ".xls"]:
            return self.load_excel(file_path, **kwargs)
        elif file_ext == ".json":
            return self.load_json(file_path, **kwargs)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")

    def get_basic_info(self) -> Dict[str, Any]:
        if self.data is None:
            raise ValueError("未加载数据")

        return {
            "行数": len(self.data),
            "列数": len(self.data.columns),
            "列名": list(self.data.columns),
            "数据类型": self.data.dtypes.to_dict(),
            "内存占用": f"{self.data.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB",
            "缺失值数量": self.data.isnull().sum().to_dict()
        }

    def print_basic_info(self) -> None:
        info = self.get_basic_info()
        print("=" * 50)
        print("数据基本信息")
        print("=" * 50)
        print(f"文件路径: {self.file_path}")
        print(f"文件类型: {self.file_type.upper()}")
        print(f"行数: {info['行数']}")
        print(f"列数: {info['列数']}")
        print(f"内存占用: {info['内存占用']}")
        print("\n列名和数据类型:")
        for col, dtype in info["数据类型"].items():
            print(f"  {col}: {dtype}")
        print("\n缺失值统计:")
        for col, count in info["缺失值数量"].items():
            if count > 0:
                print(f"  {col}: {count} ({count/len(self.data)*100:.2f}%)")
        print("=" * 50)
