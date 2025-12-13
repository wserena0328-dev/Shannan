#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成示例历史数据
用于演示数据分析功能
"""

import json
import random
from datetime import datetime, timedelta


def generate_sample_data(num_records=100):
    """生成示例历史数据"""
    data = []
    start_date = datetime(2024, 1, 1)

    for i in range(num_records):
        # 生成日期（每周一、三、六）
        date = start_date + timedelta(days=i * 2)

        # 生成号码
        front = sorted(random.sample(range(1, 36), 5))
        back = sorted(random.sample(range(1, 13), 2))

        record = {
            "period": f"24{i+1:03d}",
            "date": date.strftime("%Y-%m-%d"),
            "front": front,
            "back": back
        }
        data.append(record)

    return data


def save_sample_data(filename='historical_data.json'):
    """保存示例数据到文件"""
    data = generate_sample_data(100)

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"成功生成 {len(data)} 期示例数据，保存到 {filename}")
    print(f"最早期号: {data[0]['period']} ({data[0]['date']})")
    print(f"最新期号: {data[-1]['period']} ({data[-1]['date']})")


if __name__ == "__main__":
    save_sample_data()
