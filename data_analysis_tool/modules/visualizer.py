import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any, Tuple, Union
import os


# 强制重新加载字体管理器
fm.fontManager.__init__()

# 查找并设置中文字体
chinese_fonts = ['PingFang HK', 'Heiti TC', 'STHeiti', 'Songti SC', 'SimHei', 'Arial Unicode MS']
available_fonts = [f.name for f in fm.fontManager.ttflist]

chinese_font = None
for font in chinese_fonts:
    if font in available_fonts:
        chinese_font = font
        break

if chinese_font:
    plt.rcParams['font.family'] = chinese_font
else:
    plt.rcParams['font.sans-serif'] = ['DejaVu Sans']

plt.rcParams['axes.unicode_minus'] = False


class Visualizer:
    def __init__(self, data: pd.DataFrame, style: str = 'seaborn-v0_8'):
        self.data = data.copy()
        self.style = style
        self.default_figsize = (10, 6)
        self.default_dpi = 100

        # 保存当前字体设置
        current_font = plt.rcParams['font.family']
        
        plt.style.use(style)
        sns.set_palette("husl")
        
        # 恢复字体设置（样式可能会覆盖）
        if chinese_font:
            plt.rcParams['font.family'] = chinese_font
        else:
            plt.rcParams['font.family'] = current_font

    def _setup_figure(self, figsize: Optional[Tuple[int, int]] = None,
                     dpi: Optional[int] = None) -> Tuple[plt.Figure, plt.Axes]:
        figsize = figsize or self.default_figsize
        dpi = dpi or self.default_dpi
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        return fig, ax

    def line_chart(self, x_column: str, y_columns: Union[str, List[str]],
                   title: str = "折线图", xlabel: str = None, ylabel: str = None,
                   figsize: Optional[Tuple[int, int]] = None,
                   save_path: Optional[str] = None,
                   show_legend: bool = True,
                   marker: str = 'o') -> plt.Figure:
        fig, ax = self._setup_figure(figsize)

        if isinstance(y_columns, str):
            y_columns = [y_columns]

        for y_col in y_columns:
            ax.plot(self.data[x_column], self.data[y_col], marker=marker, label=y_col, linewidth=2)

        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(xlabel or x_column, fontsize=12)
        ax.set_ylabel(ylabel or ', '.join(y_columns), fontsize=12)

        if show_legend and len(y_columns) > 1:
            ax.legend(loc='best')

        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存至: {save_path}")

        return fig

    def bar_chart(self, x_column: str, y_column: str,
                  title: str = "柱状图", xlabel: str = None, ylabel: str = None,
                  figsize: Optional[Tuple[int, int]] = None,
                  save_path: Optional[str] = None,
                  horizontal: bool = False,
                  color: Optional[str] = None) -> plt.Figure:
        fig, ax = self._setup_figure(figsize)

        if horizontal:
            ax.barh(self.data[x_column], self.data[y_column], color=color)
        else:
            ax.bar(self.data[x_column], self.data[y_column], color=color)

        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(xlabel or x_column, fontsize=12)
        ax.set_ylabel(ylabel or y_column, fontsize=12)

        if not horizontal:
            plt.xticks(rotation=45, ha='right')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存至: {save_path}")

        return fig

    def pie_chart(self, labels_column: str, values_column: str,
                  title: str = "饼图", figsize: Optional[Tuple[int, int]] = None,
                  save_path: Optional[str] = None,
                  autopct: str = '%1.1f%%',
                  explode: Optional[List[float]] = None) -> plt.Figure:
        fig, ax = self._setup_figure(figsize)

        colors = plt.cm.Set3(np.linspace(0, 1, len(self.data)))

        ax.pie(self.data[values_column], labels=self.data[labels_column],
               autopct=autopct, startangle=90, colors=colors,
               explode=explode, shadow=True)

        ax.set_title(title, fontsize=14, fontweight='bold')
        plt.axis('equal')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存至: {save_path}")

        return fig

    def histogram(self, column: str, bins: int = 30,
                  title: str = "直方图", xlabel: str = None, ylabel: str = "频数",
                  figsize: Optional[Tuple[int, int]] = None,
                  save_path: Optional[str] = None,
                  kde: bool = True, color: Optional[str] = None) -> plt.Figure:
        fig, ax = self._setup_figure(figsize)

        sns.histplot(data=self.data, x=column, bins=bins, kde=kde,
                    color=color, ax=ax, alpha=0.7)

        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(xlabel or column, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.grid(True, alpha=0.3)
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存至: {save_path}")

        return fig

    def scatter_plot(self, x_column: str, y_column: str,
                     title: str = "散点图", xlabel: str = None, ylabel: str = None,
                     figsize: Optional[Tuple[int, int]] = None,
                     save_path: Optional[str] = None,
                     hue_column: Optional[str] = None,
                     size_column: Optional[str] = None,
                     add_regression: bool = False) -> plt.Figure:
        fig, ax = self._setup_figure(figsize)

        if add_regression:
            sns.regplot(data=self.data, x=x_column, y=y_column, ax=ax,
                       scatter_kws={'alpha':0.6}, line_kws={'color':'red'})
        elif hue_column:
            sns.scatterplot(data=self.data, x=x_column, y=y_column,
                          hue=hue_column, size=size_column, ax=ax, alpha=0.7)
        else:
            ax.scatter(self.data[x_column], self.data[y_column], alpha=0.6)

        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(xlabel or x_column, fontsize=12)
        ax.set_ylabel(ylabel or y_column, fontsize=12)
        ax.grid(True, alpha=0.3)
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存至: {save_path}")

        return fig

    def heatmap(self, corr_matrix: Optional[pd.DataFrame] = None,
                columns: Optional[List[str]] = None,
                title: str = "热力图", figsize: Optional[Tuple[int, int]] = None,
                save_path: Optional[str] = None,
                annot: bool = True, cmap: str = 'coolwarm') -> plt.Figure:
        fig, ax = self._setup_figure(figsize)

        if corr_matrix is None:
            if columns is None:
                columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
            corr_matrix = self.data[columns].corr()

        sns.heatmap(corr_matrix, annot=annot, cmap=cmap, center=0,
                   square=True, linewidths=0.5, cbar_kws={"shrink": 0.8}, ax=ax)

        ax.set_title(title, fontsize=14, fontweight='bold')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存至: {save_path}")

        return fig

    def box_plot(self, x_column: Optional[str] = None, y_column: Optional[str] = None,
                 title: str = "箱线图", figsize: Optional[Tuple[int, int]] = None,
                 save_path: Optional[str] = None) -> plt.Figure:
        fig, ax = self._setup_figure(figsize)

        if x_column and y_column:
            sns.boxplot(data=self.data, x=x_column, y=y_column, ax=ax)
        elif y_column:
            sns.boxplot(data=self.data, y=y_column, ax=ax)
        else:
            numeric_cols = self.data.select_dtypes(include=[np.number]).columns.tolist()
            self.data[numeric_cols].boxplot(ax=ax)

        ax.set_title(title, fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存至: {save_path}")

        return fig

    def pair_plot(self, columns: Optional[List[str]] = None,
                  hue_column: Optional[str] = None,
                  save_path: Optional[str] = None) -> sns.PairGrid:
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()[:5]

        g = sns.pairplot(self.data[columns + ([hue_column] if hue_column else [])],
                        hue=hue_column, diag_kind='kde')

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存至: {save_path}")

        return g

    def time_series_plot(self, time_column: str, value_columns: Union[str, List[str]],
                        title: str = "时间序列图", figsize: Optional[Tuple[int, int]] = None,
                        save_path: Optional[str] = None) -> plt.Figure:
        fig, ax = self._setup_figure(figsize)

        df_copy = self.data.copy()
        df_copy[time_column] = pd.to_datetime(df_copy[time_column])
        df_copy = df_copy.sort_values(time_column)

        if isinstance(value_columns, str):
            value_columns = [value_columns]

        for col in value_columns:
            ax.plot(df_copy[time_column], df_copy[col], marker='o', label=col, linewidth=2)

        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('时间', fontsize=12)
        ax.set_ylabel('数值', fontsize=12)
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存至: {save_path}")

        return fig

    def set_style(self, style: str):
        self.style = style
        plt.style.use(style)

    def set_default_figsize(self, figsize: Tuple[int, int]):
        self.default_figsize = figsize

    def show(self):
        plt.show()

    def close_all(self):
        plt.close('all')
