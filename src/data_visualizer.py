import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional, List, Dict, Any
import os


class DataVisualizer:
    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.data = df
        self.output_dir = "charts"
        self._setup_style()
        self._ensure_output_dir()

    def set_data(self, df: pd.DataFrame) -> None:
        self.data = df

    def _setup_style(self) -> None:
        plt.rcParams["font.sans-serif"] = ["SimHei", "DejaVu Sans", "Arial Unicode MS"]
        plt.rcParams["axes.unicode_minus"] = False
        plt.rcParams["font.size"] = 10
        plt.rcParams["figure.dpi"] = 100

    def _ensure_output_dir(self) -> None:
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def _save_figure(self, filename: str) -> None:
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, bbox_inches="tight", dpi=150)
        print(f"图表已保存至: {filepath}")

    def set_style(self, style: str = "default", font_size: int = 10, 
                  figure_size: tuple = (10, 6)) -> None:
        plt.style.use(style)
        plt.rcParams["font.size"] = font_size
        plt.rcParams["figure.figsize"] = figure_size

    def line_chart(self, x_column: str, y_columns: List[str], 
                   title: str = "折线图", x_label: Optional[str] = None,
                   y_label: Optional[str] = None, legend: bool = True,
                   save: bool = False, filename: str = "line_chart.png") -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        plt.figure(figsize=(12, 6))
        
        for y_col in y_columns:
            plt.plot(self.data[x_column], self.data[y_col], marker="o", label=y_col, linewidth=2)
        
        plt.title(title, fontsize=14, pad=20)
        plt.xlabel(x_label if x_label else x_column, fontsize=12)
        plt.ylabel(y_label if y_label else "数值", fontsize=12)
        
        if legend:
            plt.legend()
        
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save:
            self._save_figure(filename)
        
        plt.show()

    def bar_chart(self, x_column: str, y_column: str, 
                  title: str = "柱状图", x_label: Optional[str] = None,
                  y_label: Optional[str] = None, horizontal: bool = False,
                  color: str = "#1f77b4", save: bool = False, 
                  filename: str = "bar_chart.png") -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        plt.figure(figsize=(12, 6))
        
        if horizontal:
            plt.barh(self.data[x_column], self.data[y_column], color=color)
        else:
            plt.bar(self.data[x_column], self.data[y_column], color=color)
        
        plt.title(title, fontsize=14, pad=20)
        plt.xlabel(x_label if x_label else x_column, fontsize=12)
        plt.ylabel(y_label if y_label else y_column, fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3, axis="y")
        plt.tight_layout()
        
        if save:
            self._save_figure(filename)
        
        plt.show()

    def pie_chart(self, value_column: str, label_column: str, 
                  title: str = "饼图", autopct: str = "%1.1f%%",
                  save: bool = False, filename: str = "pie_chart.png") -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        plt.figure(figsize=(10, 8))
        
        colors = plt.cm.Set3(np.linspace(0, 1, len(self.data)))
        wedges, texts, autotexts = plt.pie(
            self.data[value_column],
            labels=self.data[label_column],
            autopct=autopct,
            colors=colors,
            startangle=90
        )
        
        plt.setp(autotexts, size=10, weight="bold")
        plt.setp(texts, size=11)
        plt.title(title, fontsize=14, pad=20)
        plt.axis("equal")
        
        if save:
            self._save_figure(filename)
        
        plt.show()

    def histogram(self, column: str, bins: int = 30, 
                  title: str = "直方图", x_label: Optional[str] = None,
                  y_label: str = "频次", color: str = "#1f77b4",
                  kde: bool = True, save: bool = False, 
                  filename: str = "histogram.png") -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        plt.figure(figsize=(12, 6))
        
        sns.histplot(data=self.data, x=column, bins=bins, kde=kde, color=color, edgecolor="black")
        
        plt.title(title, fontsize=14, pad=20)
        plt.xlabel(x_label if x_label else column, fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.grid(True, alpha=0.3, axis="y")
        plt.tight_layout()
        
        if save:
            self._save_figure(filename)
        
        plt.show()

    def scatter_plot(self, x_column: str, y_column: str, 
                     title: str = "散点图", x_label: Optional[str] = None,
                     y_label: Optional[str] = None, hue_column: Optional[str] = None,
                     save: bool = False, filename: str = "scatter_plot.png") -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        plt.figure(figsize=(12, 8))
        
        sns.scatterplot(data=self.data, x=x_column, y=y_column, hue=hue_column, s=100, alpha=0.7)
        
        plt.title(title, fontsize=14, pad=20)
        plt.xlabel(x_label if x_label else x_column, fontsize=12)
        plt.ylabel(y_label if y_label else y_column, fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save:
            self._save_figure(filename)
        
        plt.show()

    def heatmap(self, columns: Optional[List[str]] = None, 
                title: str = "相关性热力图", cmap: str = "coolwarm",
                annot: bool = True, save: bool = False, 
                filename: str = "heatmap.png") -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        corr_matrix = self.data[columns].corr()
        
        plt.figure(figsize=(12, 10))
        
        sns.heatmap(corr_matrix, annot=annot, cmap=cmap, center=0, 
                    square=True, linewidths=0.5, fmt=".2f", 
                    cbar_kws={"shrink": 0.8})
        
        plt.title(title, fontsize=14, pad=20)
        plt.tight_layout()
        
        if save:
            self._save_figure(filename)
        
        plt.show()

    def box_plot(self, x_column: str, y_column: str, 
                 title: str = "箱线图", x_label: Optional[str] = None,
                 y_label: Optional[str] = None, save: bool = False, 
                 filename: str = "box_plot.png") -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        plt.figure(figsize=(12, 6))
        
        sns.boxplot(data=self.data, x=x_column, y=y_column)
        
        plt.title(title, fontsize=14, pad=20)
        plt.xlabel(x_label if x_label else x_column, fontsize=12)
        plt.ylabel(y_label if y_label else y_column, fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3, axis="y")
        plt.tight_layout()
        
        if save:
            self._save_figure(filename)
        
        plt.show()

    def multi_chart_grid(self, columns: List[str], chart_type: str = "hist",
                         title: str = "多图网格", save: bool = False,
                         filename: str = "multi_chart.png") -> None:
        if self.data is None:
            raise ValueError("未加载数据")
        
        n = len(columns)
        rows = (n + 1) // 2
        cols = 2 if n > 1 else 1
        
        fig, axes = plt.subplots(rows, cols, figsize=(15, 5 * rows))
        axes = axes.flatten() if n > 1 else [axes]
        
        for i, col in enumerate(columns):
            if chart_type == "hist":
                sns.histplot(data=self.data, x=col, ax=axes[i], kde=True)
            elif chart_type == "box":
                sns.boxplot(data=self.data, y=col, ax=axes[i])
            
            axes[i].set_title(f"{col} 分布", fontsize=12)
            axes[i].tick_params(axis="x", rotation=45)
        
        for j in range(i + 1, len(axes)):
            axes[j].set_visible(False)
        
        fig.suptitle(title, fontsize=16, y=1.02)
        plt.tight_layout()
        
        if save:
            self._save_figure(filename)
        
        plt.show()
