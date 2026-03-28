"""
Rave Mandala: 黄道座標 → ゲート＆ライン変換テーブル

360°の黄道を64ゲートに等分（各ゲート = 5.625° = 5°37'30"）。
各ゲートはさらに6ラインに分割（各ライン = 0.9375° = 56'15"）。

ゲートの配列は伏羲（Fuxi）配列に基づき、ゲート41から始まる。
"""

# Rave Mandala のゲート順序（黄道に沿った順序）
# ゲート41が Rave Year の開始点（約302°= 水瓶座2°付近）
MANDALA_GATE_SEQUENCE = [
    41, 19, 13, 49, 30, 55, 37, 63,
    22, 36, 25, 17, 21, 51, 42,  3,
    27, 24,  2, 23,  8, 20, 16, 35,
    45, 12, 15, 52, 39, 53, 62, 56,
    31, 33,  7,  4, 29, 59, 40, 64,
    47,  6, 46, 18, 48, 57, 32, 50,
    28, 44,  1, 43, 14, 34,  9,  5,
    26, 11, 10, 58, 38, 54, 61, 60,
]

# 各ゲートの幅（度数）
GATE_ARC = 360.0 / 64  # = 5.625°

# 各ラインの幅（度数）
LINE_ARC = GATE_ARC / 6  # = 0.9375°

# ゲート41の開始度数（黄道経度）
# ゲート25の開始 = 358.25°（28°15' 魚座）から逆算:
# ゲート25はシーケンスの位置10 → 開始度数 = GATE41_START + 10 * 5.625
# 358.25 = GATE41_START + 56.25 → GATE41_START = 302.0°
GATE_41_START_DEGREE = 302.0


def _build_gate_degree_table():
    """ゲート番号 → (開始度数, 終了度数) のマッピングを構築"""
    table = {}
    for i, gate in enumerate(MANDALA_GATE_SEQUENCE):
        start = (GATE_41_START_DEGREE + i * GATE_ARC) % 360
        end = (start + GATE_ARC) % 360
        table[gate] = (start, end)
    return table


# ゲート番号 → (開始度数, 終了度数)
GATE_DEGREE_TABLE = _build_gate_degree_table()


def longitude_to_gate_line(longitude: float) -> tuple[int, int]:
    """
    黄道経度（0-360°）からゲート番号とライン番号を算出する。

    Args:
        longitude: 黄道経度（0.0 ～ 360.0）

    Returns:
        (gate_number, line_number) のタプル
        gate_number: 1-64
        line_number: 1-6
    """
    longitude = longitude % 360

    # ゲート41の開始点からのオフセット
    offset = (longitude - GATE_41_START_DEGREE) % 360

    # 何番目のゲートか（0-indexed）
    gate_index = int(offset / GATE_ARC)
    gate_index = min(gate_index, 63)  # 安全策

    gate_number = MANDALA_GATE_SEQUENCE[gate_index]

    # ゲート内でのオフセット → ライン番号（1-6）
    gate_offset = offset - gate_index * GATE_ARC
    line_index = int(gate_offset / LINE_ARC)
    line_number = min(line_index + 1, 6)  # 1-indexed, max 6

    return gate_number, line_number


def longitude_to_gate_line_color_tone_base(longitude: float) -> dict:
    """
    黄道経度からゲート・ライン・カラー・トーン・ベースを算出。

    各ゲート(5.625°)は以下のように細分化される:
    - 6 ライン (各 0.9375°)
    - 6 カラー (各ライン内で均等分割)
    - 6 トーン (各カラー内で均等分割)
    - 5 ベース (各トーン内で均等分割)

    Returns:
        dict with keys: gate, line, color, tone, base
    """
    longitude = longitude % 360
    offset = (longitude - GATE_41_START_DEGREE) % 360

    gate_index = int(offset / GATE_ARC)
    gate_index = min(gate_index, 63)
    gate_number = MANDALA_GATE_SEQUENCE[gate_index]

    gate_offset = offset - gate_index * GATE_ARC

    # ライン (1-6)
    line_arc = GATE_ARC / 6
    line_index = int(gate_offset / line_arc)
    line_number = min(line_index + 1, 6)
    line_offset = gate_offset - (line_number - 1) * line_arc

    # カラー (1-6)
    color_arc = line_arc / 6
    color_index = int(line_offset / color_arc)
    color_number = min(color_index + 1, 6)
    color_offset = line_offset - (color_number - 1) * color_arc

    # トーン (1-6)
    tone_arc = color_arc / 6
    tone_index = int(color_offset / tone_arc)
    tone_number = min(tone_index + 1, 6)
    tone_offset = color_offset - (tone_number - 1) * tone_arc

    # ベース (1-5)
    base_arc = tone_arc / 5
    base_index = int(tone_offset / base_arc)
    base_number = min(base_index + 1, 5)

    return {
        "gate": gate_number,
        "line": line_number,
        "color": color_number,
        "tone": tone_number,
        "base": base_number,
    }
