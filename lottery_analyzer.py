#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透历史数据分析器
基于历史开奖数据进行统计分析
"""

import json
import random
from collections import Counter
from datetime import datetime


class LotteryAnalyzer:
    """大乐透数据分析器"""

    def __init__(self, data_file='historical_data.json'):
        self.data_file = data_file
        self.historical_data = []
        self.front_stats = None
        self.back_stats = None

    def load_data(self):
        """加载历史数据"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.historical_data = json.load(f)
            print(f"成功加载 {len(self.historical_data)} 期历史数据")
            return True
        except FileNotFoundError:
            print(f"警告：未找到历史数据文件 {self.data_file}")
            return False
        except json.JSONDecodeError:
            print(f"错误：历史数据文件格式错误")
            return False

    def analyze_frequency(self):
        """分析号码出现频率"""
        if not self.historical_data:
            return None, None

        front_numbers = []
        back_numbers = []

        for record in self.historical_data:
            front_numbers.extend(record['front'])
            back_numbers.extend(record['back'])

        self.front_stats = Counter(front_numbers)
        self.back_stats = Counter(back_numbers)

        return self.front_stats, self.back_stats

    def get_hot_numbers(self, zone='front', top_n=10):
        """获取热门号码（出现频率最高）"""
        if zone == 'front' and self.front_stats:
            return self.front_stats.most_common(top_n)
        elif zone == 'back' and self.back_stats:
            return self.back_stats.most_common(top_n)
        return []

    def get_cold_numbers(self, zone='front', top_n=10):
        """获取冷门号码（出现频率最低）"""
        if zone == 'front' and self.front_stats:
            # 确保所有1-35的号码都在统计中
            all_numbers = {i: self.front_stats.get(i, 0) for i in range(1, 36)}
            sorted_numbers = sorted(all_numbers.items(), key=lambda x: x[1])
            return sorted_numbers[:top_n]
        elif zone == 'back' and self.back_stats:
            # 确保所有1-12的号码都在统计中
            all_numbers = {i: self.back_stats.get(i, 0) for i in range(1, 13)}
            sorted_numbers = sorted(all_numbers.items(), key=lambda x: x[1])
            return sorted_numbers[:top_n]
        return []

    def generate_by_hot(self):
        """基于热门号码生成（倾向选择高频号码）"""
        if not self.front_stats or not self.back_stats:
            return None

        # 前区：从热门号码中随机选择，权重基于出现频率
        front_choices = list(range(1, 36))
        front_weights = [self.front_stats.get(i, 1) for i in front_choices]
        front = sorted(random.choices(front_choices, weights=front_weights, k=5))
        # 确保不重复
        while len(set(front)) != 5:
            front = sorted(random.choices(front_choices, weights=front_weights, k=5))

        # 后区：从热门号码中随机选择
        back_choices = list(range(1, 13))
        back_weights = [self.back_stats.get(i, 1) for i in back_choices]
        back = sorted(random.choices(back_choices, weights=back_weights, k=2))
        while len(set(back)) != 2:
            back = sorted(random.choices(back_choices, weights=back_weights, k=2))

        return list(set(front))[:5], list(set(back))[:2]

    def generate_by_cold(self):
        """基于冷门号码生成（倾向选择低频号码）"""
        if not self.front_stats or not self.back_stats:
            return None

        # 前区：反向权重，冷门号码权重更高
        front_choices = list(range(1, 36))
        front_counts = [self.front_stats.get(i, 0) for i in front_choices]
        max_count = max(front_counts) + 1
        front_weights = [max_count - count for count in front_counts]
        front = sorted(random.choices(front_choices, weights=front_weights, k=5))
        while len(set(front)) != 5:
            front = sorted(random.choices(front_choices, weights=front_weights, k=5))

        # 后区：反向权重
        back_choices = list(range(1, 13))
        back_counts = [self.back_stats.get(i, 0) for i in back_choices]
        max_count = max(back_counts) + 1
        back_weights = [max_count - count for count in back_counts]
        back = sorted(random.choices(back_choices, weights=back_weights, k=2))
        while len(set(back)) != 2:
            back = sorted(random.choices(back_choices, weights=back_weights, k=2))

        return list(set(front))[:5], list(set(back))[:2]

    def generate_balanced(self):
        """生成平衡号码（混合热门和冷门）"""
        if not self.front_stats or not self.back_stats:
            return None

        # 前区：2个热门 + 2个冷门 + 1个随机
        hot_front = [num for num, _ in self.get_hot_numbers('front', 15)]
        cold_front = [num for num, _ in self.get_cold_numbers('front', 15)]

        selected_front = []
        selected_front.extend(random.sample(hot_front, 2))
        selected_front.extend(random.sample(cold_front, 2))

        # 剩余号码池
        remaining = [i for i in range(1, 36) if i not in selected_front]
        selected_front.append(random.choice(remaining))

        front = sorted(selected_front)

        # 后区：1个热门 + 1个冷门
        hot_back = [num for num, _ in self.get_hot_numbers('back', 6)]
        cold_back = [num for num, _ in self.get_cold_numbers('back', 6)]

        back = sorted([random.choice(hot_back), random.choice(cold_back)])

        return front, back

    def print_statistics(self):
        """打印统计信息"""
        if not self.front_stats or not self.back_stats:
            print("没有可用的统计数据")
            return

        print("\n" + "=" * 60)
        print("历史数据统计分析")
        print("=" * 60)

        print(f"\n数据来源：最近 {len(self.historical_data)} 期开奖结果\n")

        # 前区热门号码
        print("前区热门号码 (Top 10):")
        hot_front = self.get_hot_numbers('front', 10)
        for idx, (num, count) in enumerate(hot_front, 1):
            print(f"  {idx:2d}. 号码 {num:02d} - 出现 {count} 次")

        # 前区冷门号码
        print("\n前区冷门号码 (Top 10):")
        cold_front = self.get_cold_numbers('front', 10)
        for idx, (num, count) in enumerate(cold_front, 1):
            print(f"  {idx:2d}. 号码 {num:02d} - 出现 {count} 次")

        # 后区热门号码
        print("\n后区热门号码 (Top 6):")
        hot_back = self.get_hot_numbers('back', 6)
        for idx, (num, count) in enumerate(hot_back, 1):
            print(f"  {idx:2d}. 号码 {num:02d} - 出现 {count} 次")

        # 后区冷门号码
        print("\n后区冷门号码 (Top 6):")
        cold_back = self.get_cold_numbers('back', 6)
        for idx, (num, count) in enumerate(cold_back, 1):
            print(f"  {idx:2d}. 号码 {num:02d} - 出现 {count} 次")

        print("\n" + "=" * 60)
        print("注意：历史统计仅供参考，不代表未来趋势！")
        print("=" * 60)
