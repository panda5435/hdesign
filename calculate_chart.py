#!/usr/bin/env python3
"""
使用例: ヒューマンデザインチャートの計算

使い方:
    python examples/calculate_chart.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hdesign import calculate_chart, format_chart


def main():
    # =============================================
    # 例: 1990年5月15日 14:30 東京生まれ (UTC+9)
    # =============================================
    chart = calculate_chart(
        birth_year=1990,
        birth_month=5,
        birth_day=15,
        birth_hour=14,
        birth_minute=30,
        utc_offset_hours=9.0,  # 日本標準時
    )

    print(format_chart(chart))

    # =============================================
    # 例2: Ra Uru Hu (1948年4月9日 12:00 モントリオール, UTC-5)
    # =============================================
    print("\n\n")
    chart2 = calculate_chart(
        birth_year=1948,
        birth_month=4,
        birth_day=9,
        birth_hour=12,
        birth_minute=0,
        utc_offset_hours=-5.0,
    )
    print(format_chart(chart2))


if __name__ == "__main__":
    main()
