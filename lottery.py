#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大乐透号码生成工具 - 主程序
整合随机生成和历史数据分析功能
"""

import argparse
from datetime import datetime
from lottery_generator import LotteryGenerator
from lottery_analyzer import LotteryAnalyzer


def format_number(num):
    """格式化号码为两位数"""
    return f"{num:02d}"


def format_output(front, back):
    """格式化输出一注号码"""
    front_str = " ".join([format_number(n) for n in front])
    back_str = " ".join([format_number(n) for n in back])
    return f"前区: {front_str}  |  后区: {back_str}"


def print_results(results, title="生成结果"):
    """打印生成结果"""
    print("\n" + "=" * 60)
    print(f"{title} - {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}")
    print("=" * 60)
    print(f"共生成 {len(results)} 注号码：\n")

    for idx, (front, back) in enumerate(results, 1):
        print(f"第 {idx:2d} 注: {format_output(front, back)}")

    print("\n" + "=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description='大乐透号码生成工具 - 支持随机生成和基于历史数据分析',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
生成模式:
  random  : 完全随机生成（默认）
  hot     : 基于热门号码生成（倾向高频号码）
  cold    : 基于冷门号码生成（倾向低频号码）
  balanced: 平衡生成（混合热门和冷门）

示例:
  完全随机生成5注:
    python lottery.py -n 5

  基于热门号码生成3注:
    python lottery.py -m hot -n 3

  基于冷门号码生成5注:
    python lottery.py -m cold -n 5

  平衡模式生成10注:
    python lottery.py -m balanced -n 10

  查看历史数据统计:
    python lottery.py -s

  使用自定义历史数据文件:
    python lottery.py -m hot -n 5 -f my_data.json
        """
    )

    parser.add_argument(
        '-m', '--mode',
        choices=['random', 'hot', 'cold', 'balanced'],
        default='random',
        help='生成模式 (默认: random)'
    )

    parser.add_argument(
        '-n', '--number',
        type=int,
        default=5,
        help='生成号码的注数 (默认: 5)'
    )

    parser.add_argument(
        '-f', '--file',
        type=str,
        default='historical_data.json',
        help='历史数据文件路径 (默认: historical_data.json)'
    )

    parser.add_argument(
        '-s', '--stats',
        action='store_true',
        help='显示历史数据统计信息'
    )

    args = parser.parse_args()

    # 验证输入
    if args.number < 1 or args.number > 100:
        print("错误：注数必须在1-100之间")
        return

    # 如果只是查看统计信息
    if args.stats:
        analyzer = LotteryAnalyzer(args.file)
        if analyzer.load_data():
            analyzer.analyze_frequency()
            analyzer.print_statistics()
        return

    results = []

    # 根据模式生成号码
    if args.mode == 'random':
        # 完全随机模式
        print("\n使用模式: 完全随机生成")
        generator = LotteryGenerator()
        results = generator.generate_multiple(args.number)

    else:
        # 基于历史数据的模式
        analyzer = LotteryAnalyzer(args.file)

        if not analyzer.load_data():
            print("\n无法加载历史数据，请先生成示例数据:")
            print("  python generate_sample_data.py")
            print("\n或使用随机模式:")
            print("  python lottery.py -m random -n 5")
            return

        analyzer.analyze_frequency()

        mode_names = {
            'hot': '热门号码倾向',
            'cold': '冷门号码倾向',
            'balanced': '平衡模式（热门+冷门）'
        }

        print(f"\n使用模式: {mode_names.get(args.mode, args.mode)}")

        for _ in range(args.number):
            if args.mode == 'hot':
                result = analyzer.generate_by_hot()
            elif args.mode == 'cold':
                result = analyzer.generate_by_cold()
            elif args.mode == 'balanced':
                result = analyzer.generate_balanced()

            if result:
                results.append(result)

    # 打印结果
    if results:
        print_results(results, f"大乐透号码 - {args.mode.upper()}模式")
        print("温馨提示：")
        print("  • 所有生成方法仅基于历史统计，不能预测未来开奖结果")
        print("  • 彩票开奖完全随机，每个号码中奖概率相等")
        print("  • 理性购彩，量力而行，谨防沉迷")
        print("=" * 60)


if __name__ == "__main__":
    main()
