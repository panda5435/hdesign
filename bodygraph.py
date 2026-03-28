"""
ボディグラフの構造定義

9つのセンター、36のチャネル、64のゲートの対応関係。
ゲートの活性化状態からセンターの定義・チャネルの形成を判定する。
"""

# =============================================================================
# 9つのセンター
# =============================================================================

CENTERS = {
    "head":          {"name_ja": "ヘッド",          "name_en": "Head",          "motor": False, "pressure": True},
    "ajna":          {"name_ja": "アジナ",          "name_en": "Ajna",          "motor": False, "pressure": False},
    "throat":        {"name_ja": "スロート",        "name_en": "Throat",        "motor": False, "pressure": False},
    "g_center":      {"name_ja": "Gセンター",       "name_en": "G Center",      "motor": False, "pressure": False},
    "heart":         {"name_ja": "ハート/エゴ",      "name_en": "Heart/Ego",     "motor": True,  "pressure": False},
    "sacral":        {"name_ja": "仙骨",            "name_en": "Sacral",        "motor": True,  "pressure": False},
    "solar_plexus":  {"name_ja": "ソーラープレクサス", "name_en": "Solar Plexus",  "motor": True,  "pressure": False},
    "spleen":        {"name_ja": "脾臓",            "name_en": "Spleen",        "motor": False, "pressure": False},
    "root":          {"name_ja": "ルート",          "name_en": "Root",          "motor": True,  "pressure": True},
}

MOTOR_CENTERS = {k for k, v in CENTERS.items() if v["motor"]}
# → {"sacral", "heart", "solar_plexus", "root"}

# =============================================================================
# ゲート → センター マッピング
# =============================================================================

GATE_TO_CENTER = {
    # Head (3 gates)
    64: "head", 61: "head", 63: "head",
    # Ajna (6 gates)
    47: "ajna", 24: "ajna",  4: "ajna", 17: "ajna", 43: "ajna", 11: "ajna",
    # Throat (11 gates)
    62: "throat", 23: "throat", 56: "throat", 35: "throat", 12: "throat",
    45: "throat", 33: "throat",  8: "throat", 31: "throat", 20: "throat", 16: "throat",
    # G Center (8 gates)
     7: "g_center",  1: "g_center", 13: "g_center", 25: "g_center",
    46: "g_center",  2: "g_center", 15: "g_center", 10: "g_center",
    # Heart / Ego (4 gates)
    21: "heart", 40: "heart", 26: "heart", 51: "heart",
    # Sacral (9 gates)
     5: "sacral", 14: "sacral", 29: "sacral", 59: "sacral",  9: "sacral",
     3: "sacral", 42: "sacral", 27: "sacral", 34: "sacral",
    # Solar Plexus (7 gates)
    36: "solar_plexus", 22: "solar_plexus", 37: "solar_plexus",  6: "solar_plexus",
    49: "solar_plexus", 55: "solar_plexus", 30: "solar_plexus",
    # Spleen (7 gates)
    48: "spleen", 57: "spleen", 44: "spleen", 50: "spleen",
    32: "spleen", 28: "spleen", 18: "spleen",
    # Root (9 gates)
    58: "root", 38: "root", 54: "root", 53: "root", 60: "root",
    52: "root", 19: "root", 39: "root", 41: "root",
}

# =============================================================================
# 36のチャネル定義
# (gate_a, gate_b): {"name": ..., "center_a": ..., "center_b": ...}
# =============================================================================

CHANNELS = {
    # Head ↔ Ajna
    (64, 47): {"name": "Abstraction",      "name_ja": "抽象"},
    (61, 24): {"name": "Awareness",        "name_ja": "気づき"},
    (63,  4): {"name": "Logic",            "name_ja": "論理"},
    # Ajna ↔ Throat
    (17, 62): {"name": "Acceptance",        "name_ja": "受容"},
    (43, 23): {"name": "Structuring",       "name_ja": "構造化"},
    (11, 56): {"name": "Curiosity",         "name_ja": "好奇心"},
    # Throat ↔ Solar Plexus
    (35, 36): {"name": "Transitoriness",    "name_ja": "移ろい"},
    (12, 22): {"name": "Openness",          "name_ja": "開放"},
    # Throat ↔ Heart/Ego
    (45, 21): {"name": "Money Line",        "name_ja": "マネーライン"},
    # Throat ↔ G Center
    ( 8,  1): {"name": "Inspiration",       "name_ja": "インスピレーション"},
    (31,  7): {"name": "The Alpha",         "name_ja": "アルファ"},
    (33, 13): {"name": "The Prodigal",      "name_ja": "放蕩息子"},
    (20, 10): {"name": "Awakening",         "name_ja": "覚醒"},
    # Throat ↔ Spleen
    (16, 48): {"name": "The Wavelength",    "name_ja": "波長"},
    (57, 20): {"name": "The Brainwave",     "name_ja": "ひらめき"},
    # Throat ↔ Sacral
    (34, 20): {"name": "Charisma",          "name_ja": "カリスマ"},
    # Heart/Ego ↔ G Center
    (51, 25): {"name": "Initiation",        "name_ja": "イニシエーション"},
    # Heart/Ego ↔ Spleen
    (26, 44): {"name": "Surrender",         "name_ja": "降伏"},
    # Heart/Ego ↔ Solar Plexus
    (40, 37): {"name": "Community",         "name_ja": "コミュニティ"},
    # G Center ↔ Sacral
    ( 5, 15): {"name": "Rhythms",           "name_ja": "リズム"},
    (14,  2): {"name": "The Beat",          "name_ja": "ビート"},
    (29, 46): {"name": "Discovery",         "name_ja": "発見"},
    (10, 34): {"name": "Exploration",       "name_ja": "探求"},
    # G Center ↔ Spleen
    (10, 57): {"name": "Perfected Form",    "name_ja": "完成された形"},
    # Sacral ↔ Solar Plexus
    (59,  6): {"name": "Intimacy",          "name_ja": "親密"},
    # Sacral ↔ Spleen
    (27, 50): {"name": "Preservation",      "name_ja": "保存"},
    (34, 57): {"name": "Power",             "name_ja": "力"},
    # Sacral ↔ Root
    ( 3, 60): {"name": "Mutation",          "name_ja": "変異"},
    (42, 53): {"name": "Maturation",        "name_ja": "成熟"},
    ( 9, 52): {"name": "Concentration",     "name_ja": "集中"},
    # Root ↔ Spleen
    (54, 32): {"name": "Transformation",    "name_ja": "変容"},
    (38, 28): {"name": "Struggle",          "name_ja": "闘争"},
    (58, 18): {"name": "Judgment",          "name_ja": "判断"},
    # Root ↔ Solar Plexus
    (19, 49): {"name": "Synthesis",         "name_ja": "統合"},
    (39, 55): {"name": "Emoting",           "name_ja": "感情表現"},
    (41, 30): {"name": "Recognition",       "name_ja": "認識"},
}

# チャネルを素早く検索できるようゲートペアのセットを構築
_CHANNEL_LOOKUP: dict[int, list[int]] = {}
for (ga, gb) in CHANNELS:
    _CHANNEL_LOOKUP.setdefault(ga, []).append(gb)
    _CHANNEL_LOOKUP.setdefault(gb, []).append(ga)


def get_channel_key(gate_a: int, gate_b: int) -> tuple[int, int] | None:
    """正規化されたチャネルキーを返す。チャネルが存在しなければ None"""
    pair = (min(gate_a, gate_b), max(gate_a, gate_b))
    # CHANNELS のキーは必ずしも小さい順ではないため両方チェック
    if (gate_a, gate_b) in CHANNELS:
        return (gate_a, gate_b)
    if (gate_b, gate_a) in CHANNELS:
        return (gate_b, gate_a)
    return None


def find_defined_channels(active_gates: set[int]) -> list[tuple[int, int]]:
    """
    活性化されたゲートの集合から、定義済みチャネルを見つける。

    チャネルの両端のゲートが活性化されている場合にそのチャネルが定義済みとなる。
    """
    defined = []
    for (ga, gb) in CHANNELS:
        if ga in active_gates and gb in active_gates:
            defined.append((ga, gb))
    return defined


def find_defined_centers(defined_channels: list[tuple[int, int]]) -> set[str]:
    """定義済みチャネルから定義済みセンターを導出"""
    centers = set()
    for (ga, gb) in defined_channels:
        centers.add(GATE_TO_CENTER[ga])
        centers.add(GATE_TO_CENTER[gb])
    return centers


def build_center_adjacency(defined_channels: list[tuple[int, int]]) -> dict[str, set[str]]:
    """定義済みチャネルからセンター間の隣接関係を構築"""
    adj: dict[str, set[str]] = {}
    for (ga, gb) in defined_channels:
        ca = GATE_TO_CENTER[ga]
        cb = GATE_TO_CENTER[gb]
        adj.setdefault(ca, set()).add(cb)
        adj.setdefault(cb, set()).add(ca)
    return adj


def count_definition_splits(defined_channels: list[tuple[int, int]]) -> tuple[int, list[set[str]]]:
    """
    定義の分裂数を計算する（Union-Find）。

    Returns:
        (split_count, groups)
        split_count: 定義グループの数（0 = 無定義, 1 = Single, 2 = Split, etc.）
        groups: 各グループに属するセンターの集合のリスト
    """
    if not defined_channels:
        return 0, []

    adj = build_center_adjacency(defined_channels)
    all_centers = set(adj.keys())
    visited = set()
    groups = []

    def bfs(start):
        group = set()
        queue = [start]
        while queue:
            node = queue.pop(0)
            if node in group:
                continue
            group.add(node)
            for neighbor in adj.get(node, set()):
                if neighbor not in group:
                    queue.append(neighbor)
        return group

    for center in all_centers:
        if center not in visited:
            group = bfs(center)
            visited |= group
            groups.append(group)

    return len(groups), groups


def is_throat_connected_to_motor(defined_channels: list[tuple[int, int]],
                                  exclude_sacral: bool = False) -> bool:
    """
    スロートセンターがモーターセンターに（直接または間接的に）
    接続されているかを判定。

    Args:
        exclude_sacral: True の場合、仙骨センター経由の接続を除外
                       （マニフェスターの判定に使用）
    """
    adj = build_center_adjacency(defined_channels)
    if "throat" not in adj:
        return False

    motors = MOTOR_CENTERS.copy()
    if exclude_sacral:
        motors.discard("sacral")

    # BFS: throat から到達可能なセンターにモーターがあるか
    visited = set()
    queue = ["throat"]
    while queue:
        node = queue.pop(0)
        if node in visited:
            continue
        visited.add(node)
        if node in motors:
            return True
        for neighbor in adj.get(node, set()):
            if neighbor not in visited:
                if exclude_sacral and neighbor == "sacral":
                    continue
                queue.append(neighbor)

    return False
