import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
import numpy as np
from typing import Optional, List, Dict, Any, Tuple
import os

matplotlib.use('Agg')

plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class Visualizer:
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.fig = None
        self.ax = None
        self.style_config = {
            'figsize': (10, 6),
            'title_fontsize': 14,
            'label_fontsize': 12,
            'tick_fontsize': 10,
            'title': '',
            'xlabel': '',
            'ylabel': '',
            'legend': True,
            'grid': True,
            'color': '#4472C4',
            'colormap': 'viridis'
        }

    def set_style(self, **kwargs):
        self.style_config.update(kwargs)

    def _setup_figure(self, figsize: Tuple[int, int] = None):
        if figsize is None:
            figsize = self.style_config['figsize']
        self.fig, self.ax = plt.subplots(figsize=figsize)

    def _apply_style(self):
        if self.style_config['title']:
            self.ax.set_title(self.style_config['title'], 
                            fontsize=self.style_config['title_fontsize'])
        if self.style_config['xlabel']:
            self.ax.set_xlabel(self.style_config['xlabel'], 
                              fontsize=self.style_config['label_fontsize'])
        if self.style_config['ylabel']:
            self.ax.set_ylabel(self.style_config['ylabel'], 
                              fontsize=self.style_config['label_fontsize'])
        
        self.ax.tick_params(axis='both', labelsize=self.style_config['tick_fontsize'])
        
        if self.style_config['grid']:
            self.ax.grid(True, alpha=0.3)
        
        if self.style_config['legend']:
            if self.ax.get_legend_handles_labels()[0]:
                self.ax.legend()

    def line_plot(self, x_column: str, y_columns: List[str],
                  figsize: Tuple[int, int] = None,
                  title: str = None,
                  xlabel: str = None,
                  ylabel: str = None,
                  marker: str = 'o',
                  linestyle: str = '-',
                  colors: List[str] = None) -> plt.Figure:
        if x_column not in self.data.columns:
            raise ValueError(f"X轴列 '{x_column}' 不存在")
        
        for col in y_columns:
            if col not in self.data.columns:
                raise ValueError(f"Y轴列 '{col}' 不存在")
        
        self._setup_figure(figsize)
        
        if colors is None:
            cmap = plt.cm.get_cmap(self.style_config['colormap'])
            colors = [cmap(i / len(y_columns)) for i in range(len(y_columns))]
        
        for i, col in enumerate(y_columns):
            self.ax.plot(self.data[x_column], self.data[col], 
                        marker=marker, linestyle=linestyle,
                        color=colors[i], label=col)
        
        if title:
            self.style_config['title'] = title
        if xlabel:
            self.style_config['xlabel'] = xlabel
        if ylabel:
            self.style_config['ylabel'] = ylabel
        
        self._apply_style()
        plt.tight_layout()
        return self.fig

    def bar_plot(self, x_column: str, y_column: str = None,
                 figsize: Tuple[int, int] = None,
                 title: str = None,
                 xlabel: str = None,
                 ylabel: str = None,
                 orientation: str = 'vertical',
                 color: str = None,
                 stacked: bool = False) -> plt.Figure:
        if x_column not in self.data.columns:
            raise ValueError(f"X轴列 '{x_column}' 不存在")
        
        self._setup_figure(figsize)
        
        if y_column is None:
            value_counts = self.data[x_column].value_counts()
            x_data = value_counts.index
            y_data = value_counts.values
        else:
            if y_column not in self.data.columns:
                raise ValueError(f"Y轴列 '{y_column}' 不存在")
            x_data = self.data[x_column]
            y_data = self.data[y_column]
        
        if color is None:
            color = self.style_config['color']
        
        if orientation == 'vertical':
            self.ax.bar(x_data, y_data, color=color)
        else:
            self.ax.barh(x_data, y_data, color=color)
        
        if title:
            self.style_config['title'] = title
        if xlabel:
            self.style_config['xlabel'] = xlabel
        if ylabel:
            self.style_config['ylabel'] = ylabel
        
        self._apply_style()
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return self.fig

    def pie_chart(self, column: str,
                  figsize: Tuple[int, int] = None,
                  title: str = None,
                  autopct: str = '%1.1f%%',
                  startangle: float = 90,
                  colors: List[str] = None) -> plt.Figure:
        if column not in self.data.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        if figsize is None:
            figsize = (8, 8)
        self._setup_figure(figsize)
        
        value_counts = self.data[column].value_counts()
        
        if colors is None:
            cmap = plt.cm.get_cmap(self.style_config['colormap'])
            colors = [cmap(i / len(value_counts)) for i in range(len(value_counts))]
        
        self.ax.pie(value_counts.values, labels=value_counts.index,
                   autopct=autopct, startangle=startangle, colors=colors)
        
        if title:
            self.style_config['title'] = title
            self.ax.set_title(title, fontsize=self.style_config['title_fontsize'])
        
        plt.tight_layout()
        return self.fig

    def histogram(self, column: str,
                  figsize: Tuple[int, int] = None,
                  title: str = None,
                  xlabel: str = None,
                  ylabel: str = 'Frequency',
                  bins: int = 10,
                  color: str = None,
                  edgecolor: str = 'white',
                  kde: bool = False) -> plt.Figure:
        if column not in self.data.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        self._setup_figure(figsize)
        
        if color is None:
            color = self.style_config['color']
        
        self.ax.hist(self.data[column].dropna(), bins=bins, 
                    color=color, edgecolor=edgecolor, alpha=0.7)
        
        if kde:
            from scipy import stats
            data_clean = self.data[column].dropna()
            kde_x = np.linspace(data_clean.min(), data_clean.max(), 100)
            kde = stats.gaussian_kde(data_clean)
            self.ax.plot(kde_x, kde(kde_x) * len(data_clean) * (data_clean.max() - data_clean.min()) / bins,
                        color='red', linewidth=2, label='KDE')
        
        if title:
            self.style_config['title'] = title
        if xlabel:
            self.style_config['xlabel'] = xlabel
        self.style_config['ylabel'] = ylabel
        
        self._apply_style()
        plt.tight_layout()
        return self.fig

    def scatter_plot(self, x_column: str, y_column: str,
                     figsize: Tuple[int, int] = None,
                     title: str = None,
                     xlabel: str = None,
                     ylabel: str = None,
                     color: str = None,
                     size: int = 50,
                     alpha: float = 0.6,
                     hue_column: str = None) -> plt.Figure:
        if x_column not in self.data.columns:
            raise ValueError(f"X轴列 '{x_column}' 不存在")
        if y_column not in self.data.columns:
            raise ValueError(f"Y轴列 '{y_column}' 不存在")
        
        self._setup_figure(figsize)
        
        if hue_column and hue_column in self.data.columns:
            unique_values = self.data[hue_column].unique()
            cmap = plt.cm.get_cmap(self.style_config['colormap'])
            colors = [cmap(i / len(unique_values)) for i in range(len(unique_values))]
            
            for i, val in enumerate(unique_values):
                mask = self.data[hue_column] == val
                self.ax.scatter(self.data.loc[mask, x_column], 
                               self.data.loc[mask, y_column],
                               c=colors[i], s=size, alpha=alpha, label=str(val))
        else:
            if color is None:
                color = self.style_config['color']
            self.ax.scatter(self.data[x_column], self.data[y_column],
                           c=color, s=size, alpha=alpha)
        
        if title:
            self.style_config['title'] = title
        if xlabel:
            self.style_config['xlabel'] = xlabel
        if ylabel:
            self.style_config['ylabel'] = ylabel
        
        self._apply_style()
        plt.tight_layout()
        return self.fig

    def heatmap(self, data: pd.DataFrame = None,
                columns: List[str] = None,
                figsize: Tuple[int, int] = None,
                title: str = None,
                cmap: str = 'coolwarm',
                annot: bool = True,
                fmt: str = '.2f') -> plt.Figure:
        if data is None:
            if columns is None:
                columns = self.data.select_dtypes(include=['number']).columns.tolist()
            data = self.data[columns].corr()
        
        if figsize is None:
            figsize = (10, 8)
        self._setup_figure(figsize)
        
        sns.heatmap(data, ax=self.ax, cmap=cmap, annot=annot, fmt=fmt,
                   square=True, linewidths=0.5)
        
        if title:
            self.style_config['title'] = title
            self.ax.set_title(title, fontsize=self.style_config['title_fontsize'])
        
        plt.tight_layout()
        return self.fig

    def box_plot(self, columns: List[str] = None,
                 figsize: Tuple[int, int] = None,
                 title: str = None,
                 xlabel: str = None,
                 ylabel: str = None,
                 color: str = None) -> plt.Figure:
        if columns is None:
            columns = self.data.select_dtypes(include=['number']).columns.tolist()
        else:
            for col in columns:
                if col not in self.data.columns:
                    raise ValueError(f"列 '{col}' 不存在")
        
        self._setup_figure(figsize)
        
        box_data = [self.data[col].dropna() for col in columns]
        
        bp = self.ax.boxplot(box_data, labels=columns, patch_artist=True)
        
        if color is None:
            color = self.style_config['color']
        for patch in bp['boxes']:
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        
        if title:
            self.style_config['title'] = title
        if ylabel:
            self.style_config['ylabel'] = ylabel
        
        self._apply_style()
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return self.fig

    def save_figure(self, filepath: str, dpi: int = 300, 
                    bbox_inches: str = 'tight'):
        if self.fig is None:
            raise ValueError("没有可保存的图表")
        
        directory = os.path.dirname(filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        self.fig.savefig(filepath, dpi=dpi, bbox_inches=bbox_inches)
        print(f"图表已保存至: {filepath}")

    def close_figure(self):
        if self.fig is not None:
            plt.close(self.fig)
            self.fig = None
            self.ax = None

    def show_figure(self):
        if self.fig is not None:
            plt.show()

    def create_dashboard(self, plots_config: List[Dict[str, Any]],
                         figsize: Tuple[int, int] = None,
                         title: str = None) -> plt.Figure:
        n_plots = len(plots_config)
        
        if figsize is None:
            figsize = (15, 5 * ((n_plots + 1) // 2))
        
        n_cols = min(2, n_plots)
        n_rows = (n_plots + 1) // 2
        
        self.fig, axes = plt.subplots(n_rows, n_cols, figsize=figsize)
        
        if n_plots == 1:
            axes = [axes]
        else:
            axes = axes.flatten()
        
        for i, config in enumerate(plots_config):
            if i >= len(axes):
                break
            
            plot_type = config.get('type', 'line')
            ax = axes[i]
            
            if plot_type == 'line':
                x_col = config.get('x')
                y_cols = config.get('y', [])
                for y_col in y_cols:
                    ax.plot(self.data[x_col], self.data[y_col], marker='o', label=y_col)
                ax.legend()
            elif plot_type == 'bar':
                x_col = config.get('x')
                y_col = config.get('y')
                if y_col:
                    ax.bar(self.data[x_col], self.data[y_col])
                else:
                    value_counts = self.data[x_col].value_counts()
                    ax.bar(value_counts.index, value_counts.values)
            elif plot_type == 'scatter':
                x_col = config.get('x')
                y_col = config.get('y')
                ax.scatter(self.data[x_col], self.data[y_col])
            elif plot_type == 'hist':
                col = config.get('column')
                bins = config.get('bins', 10)
                ax.hist(self.data[col].dropna(), bins=bins)
            elif plot_type == 'pie':
                col = config.get('column')
                value_counts = self.data[col].value_counts()
                ax.pie(value_counts.values, labels=value_counts.index, autopct='%1.1f%%')
            
            if config.get('title'):
                ax.set_title(config['title'])
            if config.get('xlabel'):
                ax.set_xlabel(config['xlabel'])
            if config.get('ylabel'):
                ax.set_ylabel(config['ylabel'])
        
        for i in range(n_plots, len(axes)):
            axes[i].set_visible(False)
        
        if title:
            self.fig.suptitle(title, fontsize=16)
        
        plt.tight_layout()
        return self.fig
