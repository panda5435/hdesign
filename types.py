"""
タイプ・オーソリティ・プロファイル・インカネーションクロスの判定ロジック

定義済みセンターとチャネルのパターンからこれらの属性を機械的に算出する。
"""

from .bodygraph import (
    find_defined_channels,
    find_defined_centers,
    count_definition_splits,
    is_throat_connected_to_motor,
    GATE_TO_CENTER,
)


# =============================================================================
# タイプ判定
# =============================================================================

TYPES = {
    "manifestor":           {"name_ja": "マニフェスター",           "name_en": "Manifestor"},
    "generator":            {"name_ja": "ジェネレーター",           "name_en": "Generator"},
    "manifesting_generator": {"name_ja": "マニフェスティング・ジェネレーター", "name_en": "Manifesting Generator"},
    "projector":            {"name_ja": "プロジェクター",           "name_en": "Projector"},
    "reflector":            {"name_ja": "リフレクター",             "name_en": "Reflector"},
}

STRATEGIES = {
    "manifestor":            {"ja": "知らせる", "en": "To Inform"},
    "generator":             {"ja": "応答を待つ", "en": "To Respond"},
    "manifesting_generator":  {"ja": "応答を待つ", "en": "To Respond"},
    "projector":             {"ja": "招待を待つ", "en": "To Wait for the Invitation"},
    "reflector":             {"ja": "月のサイクルを待つ", "en": "To Wait a Lunar Cycle"},
}

SIGNATURES = {
    "manifestor":            {"ja": "平和", "en": "Peace"},
    "generator":             {"ja": "満足", "en": "Satisfaction"},
    "manifesting_generator":  {"ja": "満足", "en": "Satisfaction"},
    "projector":             {"ja": "成功", "en": "Success"},
    "reflector":             {"ja": "驚き", "en": "Surprise"},
}

NOT_SELF_THEMES = {
    "manifestor":            {"ja": "怒り", "en": "Anger"},
    "generator":             {"ja": "フラストレーション", "en": "Frustration"},
    "manifesting_generator":  {"ja": "フラストレーション・怒り", "en": "Frustration & Anger"},
    "projector":             {"ja": "苦味", "en": "Bitterness"},
    "reflector":             {"ja": "失望", "en": "Disappointment"},
}


def determine_type(defined_channels: list[tuple[int, int]],
                   defined_centers: set[str]) -> str:
    """
    タイプを判定する。

    判定ロジック:
    1. 定義済みセンターがゼロ → リフレクター
    2. 仙骨が定義済み:
       - スロートがモーターに接続 → マニフェスティング・ジェネレーター
       - 接続なし → ジェネレーター
    3. 仙骨が未定義:
       - スロートがモーター（仙骨除く）に接続 → マニフェスター
       - 接続なし → プロジェクター
    """
    if not defined_centers:
        return "reflector"

    sacral_defined = "sacral" in defined_centers

    if sacral_defined:
        if is_throat_connected_to_motor(defined_channels):
            return "manifesting_generator"
        return "generator"
    else:
        if is_throat_connected_to_motor(defined_channels, exclude_sacral=True):
            return "manifestor"
        return "projector"


# =============================================================================
# オーソリティ判定
# =============================================================================

AUTHORITIES = {
    "emotional":        {"name_ja": "感情オーソリティ",     "name_en": "Emotional (Solar Plexus)"},
    "sacral":           {"name_ja": "仙骨オーソリティ",     "name_en": "Sacral"},
    "splenic":          {"name_ja": "脾臓オーソリティ",     "name_en": "Splenic"},
    "ego_manifested":   {"name_ja": "エゴ・マニフェステッド", "name_en": "Ego Manifested"},
    "ego_projected":    {"name_ja": "エゴ・プロジェクテッド", "name_en": "Ego Projected"},
    "self_projected":   {"name_ja": "セルフ・プロジェクテッド", "name_en": "Self-Projected"},
    "mental":           {"name_ja": "環境/メンタル",       "name_en": "Mental (Environment)"},
    "lunar":            {"name_ja": "月のオーソリティ",     "name_en": "Lunar"},
}


def determine_authority(defined_channels: list[tuple[int, int]],
                        defined_centers: set[str],
                        hd_type: str) -> str:
    """
    オーソリティ（内的権威）を判定する。

    優先順位:
    1. ソーラープレクサスが定義済み → 感情オーソリティ
    2. 仙骨が定義済み → 仙骨オーソリティ
    3. 脾臓が定義済み → 脾臓オーソリティ
    4. ハートが定義済みでスロートに接続 → エゴ・マニフェステッド
    5. ハートが定義済み → エゴ・プロジェクテッド
    6. Gセンターが定義済みでスロートに接続 → セルフ・プロジェクテッド
    7. 定義ありだが上記に該当せず → メンタル/環境
    8. 定義なし（リフレクター） → 月のオーソリティ
    """
    if hd_type == "reflector":
        return "lunar"

    if "solar_plexus" in defined_centers:
        return "emotional"

    if "sacral" in defined_centers:
        return "sacral"

    if "spleen" in defined_centers:
        return "splenic"

    if "heart" in defined_centers:
        # ハートがスロートに接続しているか
        from .bodygraph import build_center_adjacency
        adj = build_center_adjacency(defined_channels)
        # 直接接続チェック（チャネル45-21）
        if "throat" in adj.get("heart", set()):
            return "ego_manifested"
        return "ego_projected"

    if "g_center" in defined_centers:
        from .bodygraph import build_center_adjacency
        adj = build_center_adjacency(defined_channels)
        if "throat" in adj.get("g_center", set()):
            return "self_projected"

    if defined_centers:
        return "mental"

    return "lunar"


# =============================================================================
# プロファイル判定
# =============================================================================

PROFILE_NAMES = {
    (1, 3): "1/3 研究者/殉教者",
    (1, 4): "1/4 研究者/日和見主義者",
    (2, 4): "2/4 隠遁者/日和見主義者",
    (2, 5): "2/5 隠遁者/異端者",
    (3, 5): "3/5 殉教者/異端者",
    (3, 6): "3/6 殉教者/ロールモデル",
    (4, 6): "4/6 日和見主義者/ロールモデル",
    (4, 1): "4/1 日和見主義者/研究者",
    (5, 1): "5/1 異端者/研究者",
    (5, 2): "5/2 異端者/隠遁者",
    (6, 2): "6/2 ロールモデル/隠遁者",
    (6, 3): "6/3 ロールモデル/殉教者",
}

PROFILE_NAMES_EN = {
    (1, 3): "1/3 Investigator/Martyr",
    (1, 4): "1/4 Investigator/Opportunist",
    (2, 4): "2/4 Hermit/Opportunist",
    (2, 5): "2/5 Hermit/Heretic",
    (3, 5): "3/5 Martyr/Heretic",
    (3, 6): "3/6 Martyr/Role Model",
    (4, 6): "4/6 Opportunist/Role Model",
    (4, 1): "4/1 Opportunist/Investigator",
    (5, 1): "5/1 Heretic/Investigator",
    (5, 2): "5/2 Heretic/Hermit",
    (6, 2): "6/2 Role Model/Hermit",
    (6, 3): "6/3 Role Model/Martyr",
}


def determine_profile(personality_sun_line: int, design_sun_line: int) -> tuple[int, int]:
    """
    プロファイルを判定する。

    Personality（意識側）太陽のラインとDesign（無意識側）太陽のラインの組み合わせ。
    """
    return (personality_sun_line, design_sun_line)


# =============================================================================
# 定義タイプ
# =============================================================================

DEFINITION_TYPES = {
    0: {"name_ja": "無定義", "name_en": "No Definition"},
    1: {"name_ja": "シングル", "name_en": "Single Definition"},
    2: {"name_ja": "スプリット", "name_en": "Split Definition"},
    3: {"name_ja": "トリプルスプリット", "name_en": "Triple Split Definition"},
    4: {"name_ja": "クワドラプルスプリット", "name_en": "Quadruple Split Definition"},
}


# =============================================================================
# インカネーション・クロス
# =============================================================================

def determine_incarnation_cross(
    personality_sun_gate: int,
    personality_earth_gate: int,
    design_sun_gate: int,
    design_earth_gate: int,
    personality_sun_line: int,
    design_sun_line: int = 0,
) -> dict:
    """
    インカネーション・クロスを判定する。

    4つのゲート（意識側の太陽・地球、無意識側の太陽・地球）から構成される。
    プロファイルによってクロスの角度が決まる:
    - プロファイル 1/3, 1/4, 2/4, 2/5, 3/5, 3/6, 4/6 → Right Angle Cross（個人的運命）
    - プロファイル 4/1 → Juxtaposition Cross（固定的運命）
    - プロファイル 5/1, 5/2, 6/2, 6/3 → Left Angle Cross（超個人的運命）
    """
    if personality_sun_line in (1, 2, 3):
        angle = "right_angle"
        angle_ja = "ライトアングル"
        angle_en = "Right Angle"
    elif personality_sun_line == 4:
        # 4/6 = Right Angle, 4/1 = Juxtaposition
        if design_sun_line == 1:
            angle = "juxtaposition"
            angle_ja = "ジャクスタポジション"
            angle_en = "Juxtaposition"
        else:
            angle = "right_angle"
            angle_ja = "ライトアングル"
            angle_en = "Right Angle"
    else:  # 5, 6
        angle = "left_angle"
        angle_ja = "レフトアングル"
        angle_en = "Left Angle"

    return {
        "gates": (personality_sun_gate, personality_earth_gate,
                  design_sun_gate, design_earth_gate),
        "angle": angle,
        "angle_ja": angle_ja,
        "angle_en": angle_en,
        "name": f"Cross of {personality_sun_gate}/{personality_earth_gate} | {design_sun_gate}/{design_earth_gate}",
    }
