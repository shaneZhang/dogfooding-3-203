#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 清除字体缓存
fm._load_fontmanager(try_read_cache=False)

# 查找中文字体
chinese_fonts = ['PingFang HK', 'Heiti TC', 'STHeiti', 'Songti SC', 'SimHei', 'Arial Unicode MS']
available_fonts = [f.name for f in fm.fontManager.ttflist]

print('可用中文字体:')
for font in chinese_fonts:
    if font in available_fonts:
        print(f'  ✓ {font}')
    else:
        print(f'  ✗ {font}')

# 设置字体
for font in chinese_fonts:
    if font in available_fonts:
        plt.rcParams['font.sans-serif'] = [font]
        plt.rcParams['font.family'] = 'sans-serif'
        print(f'\n已设置字体: {font}')
        break

plt.rcParams['axes.unicode_minus'] = False

# 测试
fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(['类别A', '类别B', '类别C'], [10, 20, 15])
ax.set_title('中文测试标题', fontsize=14)
ax.set_xlabel('横轴标签', fontsize=12)
ax.set_ylabel('纵轴标签', fontsize=12)
plt.tight_layout()
plt.savefig('output/font_test.png', dpi=150, bbox_inches='tight')
print('测试图已保存到 output/font_test.png')
plt.close()
