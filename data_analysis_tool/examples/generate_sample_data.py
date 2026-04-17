#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np
import json
import os


def generate_sales_data(n_rows=1000):
    np.random.seed(42)
    
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', periods=n_rows)
    
    categories = ['电子产品', '服装', '食品', '家居', '图书']
    regions = ['北京', '上海', '广州', '深圳', '杭州']
    
    data = {
        '订单ID': range(10001, 10001 + n_rows),
        '日期': dates,
        '产品类别': np.random.choice(categories, n_rows),
        '销售地区': np.random.choice(regions, n_rows),
        '销售金额': np.random.uniform(50, 5000, n_rows).round(2),
        '销售数量': np.random.randint(1, 50, n_rows),
        '客户评分': np.random.choice([1, 2, 3, 4, 5, np.nan], n_rows, p=[0.05, 0.1, 0.2, 0.3, 0.3, 0.05]),
        '是否会员': np.random.choice([True, False], n_rows, p=[0.6, 0.4])
    }
    
    df = pd.DataFrame(data)
    return df


def generate_employee_data(n_rows=200):
    np.random.seed(123)
    
    departments = ['技术部', '销售部', '市场部', '人事部', '财务部']
    positions = ['初级', '中级', '高级', '经理', '总监']
    education = ['本科', '硕士', '博士', '大专']
    
    data = {
        '员工ID': range(1, n_rows + 1),
        '姓名': [f'员工_{i}' for i in range(1, n_rows + 1)],
        '部门': np.random.choice(departments, n_rows),
        '职位': np.random.choice(positions, n_rows),
        '年龄': np.random.randint(22, 55, n_rows),
        '工龄': np.random.randint(0, 20, n_rows),
        '月薪': np.random.randint(5000, 50000, n_rows),
        '学历': np.random.choice(education, n_rows),
        '绩效评分': np.random.uniform(60, 100, n_rows).round(1),
        '入职日期': pd.date_range(start='2018-01-01', periods=n_rows, freq='D').tolist()
    }
    
    df = pd.DataFrame(data)
    return df


def save_sample_data():
    output_dir = os.path.dirname(os.path.abspath(__file__))
    
    sales_df = generate_sales_data(1000)
    
    csv_path = os.path.join(output_dir, 'sample_sales_data.csv')
    sales_df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"CSV数据已保存: {csv_path}")
    
    excel_path = os.path.join(output_dir, 'sample_sales_data.xlsx')
    sales_df.to_excel(excel_path, index=False, sheet_name='销售数据')
    print(f"Excel数据已保存: {excel_path}")
    
    json_data = sales_df.head(100).to_dict(orient='records')
    json_path = os.path.join(output_dir, 'sample_sales_data.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2, default=str)
    print(f"JSON数据已保存: {json_path}")
    
    employee_df = generate_employee_data(200)
    employee_path = os.path.join(output_dir, 'sample_employee_data.csv')
    employee_df.to_csv(employee_path, index=False, encoding='utf-8-sig')
    print(f"员工数据已保存: {employee_path}")
    
    print("\n示例数据生成完成!")
    print(f"销售数据: {len(sales_df)} 行")
    print(f"员工数据: {len(employee_df)} 行")


if __name__ == '__main__':
    save_sample_data()
