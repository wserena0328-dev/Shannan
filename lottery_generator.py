#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透随机号码生成器
生成符合中国体彩大乐透规则的随机号码组合
"""

import random
import argparse
from datetime import datetime


class LotteryGenerator:
    """大乐透号码生成器"""

    def __init__(self):
        self.front_min = 1
        self.front_max = 35
        self.front_count = 5
        self.back_min = 1
        self.back_max = 12
        self.back_count = 2

    def generate_one(self):
        """生成一注号码"""
        # 前区：从01-35中选择5个不重复的号码，并排序
        front = sorted(random.sample(range(self.front_min, self.front_max + 1), self.front_count))

        # 后区：从01-12中选择2个不重复的号码，并排序
        back = sorted(random.sample(range(self.back_min, self.back_max + 1), self.back_count))

        return front, back

    def generate_multiple(self, count=1):
        """生成多注号码"""
        results = []
        for _ in range(count):
            results.append(self.generate_one())
        return results

    def format_number(self, num):
        """格式化号码为两位数"""
        return f"{num:02d}"

    def format_output(self, front, back):
        """格式化输出一注号码"""
        front_str = " ".join([self.format_number(n) for n in front])
        back_str = " ".join([self.format_number(n) for n in back])
        return f"前区: {front_str}  |  后区: {back_str}"

    def print_results(self, results):
        """打印结果"""
        print("=" * 60)
        print(f"大乐透随机号码生成器 - {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}")
        print("=" * 60)
        print(f"共生成 {len(results)} 注号码：\n")

        for idx, (front, back) in enumerate(results, 1):
            print(f"第 {idx:2d} 注: {self.format_output(front, back)}")

        print("\n" + "=" * 60)
        print("温馨提示：彩票开奖结果完全随机，理性购彩，量力而行！")
        print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description='大乐透随机号码生成器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  生成1注号码:
    python lottery_generator.py

  生成5注号码:
    python lottery_generator.py -n 5

  生成10注号码:
    python lottery_generator.py --number 10
        """
    )

    parser.add_argument(
        '-n', '--number',
        type=int,
        default=1,
        help='生成号码的注数 (默认: 1)'
    )

    args = parser.parse_args()

    # 验证输入
    if args.number < 1:
        print("错误：注数必须大于0")
        return

    if args.number > 100:
        print("警告：一次生成过多号码可能不实用，建议不超过100注")
        confirm = input("是否继续？(y/n): ")
        if confirm.lower() != 'y':
            return

    # 生成并打印号码
    generator = LotteryGenerator()
    results = generator.generate_multiple(args.number)
    generator.print_results(results)


if __name__ == "__main__":
    main()
