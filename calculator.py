"""
Human Design チャート計算エンジン

出生情報（日時・場所）からヒューマンデザインチャートの全要素を算出する。

算出フロー:
1. 出生日時 → UTC変換 → ユリウス日
2. Personality計算: 出生時の13天体の黄道経度を取得
3. Design計算: 太陽88°遡行時点の13天体の黄道経度を取得
4. 各天体の経度 → Rave Mandala でゲート＆ラインに変換
5. 活性化ゲート → チャネル・センター定義を判定
6. 定義パターン → タイプ・オーソリティ・プロファイル等を判定
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta

from .ephemeris import (
    datetime_to_jd,
    get_all_planet_longitudes,
    find_design_date,
    HD_PLANETS,
    PLANET_NAMES_JA,
    PLANET_SYMBOLS,
)
from .mandala import longitude_to_gate_line, longitude_to_gate_line_color_tone_base
from .bodygraph import (
    find_defined_channels,
    find_defined_centers,
    count_definition_splits,
    GATE_TO_CENTER,
    CHANNELS,
)
from .types import (
    determine_type,
    determine_authority,
    determine_profile,
    determine_incarnation_cross,
    TYPES, STRATEGIES, SIGNATURES, NOT_SELF_THEMES,
    AUTHORITIES, DEFINITION_TYPES,
    PROFILE_NAMES, PROFILE_NAMES_EN,
)


@dataclass
class Activation:
    """1つの天体の活性化情報"""
    planet: str
    longitude: float
    gate: int
    line: int
    color: int = 0
    tone: int = 0
    base: int = 0


@dataclass
class HumanDesignChart:
    """計算済みチャートの全データ"""
    # 入力情報
    birth_datetime_utc: datetime
    design_datetime_utc: datetime

    # 天体活性化
    personality_activations: list[Activation]  # 意識側（黒）
    design_activations: list[Activation]       # 無意識側（赤）

    # ボディグラフ構造
    active_gates: set[int] = field(default_factory=set)
    defined_channels: list[tuple[int, int]] = field(default_factory=list)
    defined_centers: set[str] = field(default_factory=set)
    undefined_centers: set[str] = field(default_factory=set)

    # 判定結果
    hd_type: str = ""
    authority: str = ""
    profile: tuple[int, int] = (0, 0)
    definition_type: int = 0
    definition_groups: list[set[str]] = field(default_factory=list)
    incarnation_cross: dict = field(default_factory=dict)

    # ストラテジー・シグネチャー等
    strategy: str = ""
    signature: str = ""
    not_self_theme: str = ""


def calculate_chart(
    birth_year: int,
    birth_month: int,
    birth_day: int,
    birth_hour: int,
    birth_minute: int,
    birth_second: int = 0,
    utc_offset_hours: float = 0.0,
) -> HumanDesignChart:
    """
    ヒューマンデザインチャートを計算する。

    Args:
        birth_year: 出生年
        birth_month: 出生月
        birth_day: 出生日
        birth_hour: 出生時（現地時間）
        birth_minute: 出生分（現地時間）
        birth_second: 出生秒（現地時間）
        utc_offset_hours: UTCからのオフセット（例: 日本=9.0, NYT=-5.0）

    Returns:
        HumanDesignChart オブジェクト
    """
    # UTC に変換
    tz = timezone(timedelta(hours=utc_offset_hours))
    birth_local = datetime(birth_year, birth_month, birth_day,
                           birth_hour, birth_minute, birth_second, tzinfo=tz)
    birth_utc = birth_local.astimezone(timezone.utc)

    # ユリウス日
    birth_jd = datetime_to_jd(birth_utc)

    # === Personality 計算（出生時） ===
    personality_longitudes = get_all_planet_longitudes(birth_jd)
    personality_activations = []
    for planet in HD_PLANETS:
        lon = personality_longitudes[planet]
        detail = longitude_to_gate_line_color_tone_base(lon)
        act = Activation(
            planet=planet,
            longitude=lon,
            gate=detail["gate"],
            line=detail["line"],
            color=detail["color"],
            tone=detail["tone"],
            base=detail["base"],
        )
        personality_activations.append(act)

    # === Design 計算（太陽88°遡行時点） ===
    design_jd = find_design_date(birth_jd)
    design_utc = _jd_to_datetime(design_jd)

    design_longitudes = get_all_planet_longitudes(design_jd)
    design_activations = []
    for planet in HD_PLANETS:
        lon = design_longitudes[planet]
        detail = longitude_to_gate_line_color_tone_base(lon)
        act = Activation(
            planet=planet,
            longitude=lon,
            gate=detail["gate"],
            line=detail["line"],
            color=detail["color"],
            tone=detail["tone"],
            base=detail["base"],
        )
        design_activations.append(act)

    # === ボディグラフ構築 ===

    # 全活性化ゲートの集合（PersonalityとDesign両方）
    active_gates = set()
    for act in personality_activations:
        active_gates.add(act.gate)
    for act in design_activations:
        active_gates.add(act.gate)

    # 定義済みチャネル
    defined_channels = find_defined_channels(active_gates)

    # 定義済みセンター
    defined_centers = find_defined_centers(defined_channels)

    # 未定義センター
    all_centers = {
        "head", "ajna", "throat", "g_center", "heart",
        "sacral", "solar_plexus", "spleen", "root",
    }
    undefined_centers = all_centers - defined_centers

    # === 属性判定 ===

    # タイプ
    hd_type = determine_type(defined_channels, defined_centers)

    # オーソリティ
    authority = determine_authority(defined_channels, defined_centers, hd_type)

    # プロファイル（Personality太陽ライン / Design太陽ライン）
    p_sun = personality_activations[0]  # 太陽は最初
    d_sun = design_activations[0]
    profile = determine_profile(p_sun.line, d_sun.line)

    # 定義タイプ（Split数）
    definition_count, definition_groups = count_definition_splits(defined_channels)

    # インカネーション・クロス
    p_earth = personality_activations[1]  # Earth は2番目（sun, earth, ...）
    # HD_PLANETSの順序: sun, earth, north_node, south_node, moon, ...
    # なので index 0=sun, 1=earth
    d_earth = design_activations[1]
    cross = determine_incarnation_cross(
        p_sun.gate, p_earth.gate,
        d_sun.gate, d_earth.gate,
        p_sun.line,
        d_sun.line,
    )

    # === チャートオブジェクト構築 ===
    chart = HumanDesignChart(
        birth_datetime_utc=birth_utc,
        design_datetime_utc=design_utc,
        personality_activations=personality_activations,
        design_activations=design_activations,
        active_gates=active_gates,
        defined_channels=defined_channels,
        defined_centers=defined_centers,
        undefined_centers=undefined_centers,
        hd_type=hd_type,
        authority=authority,
        profile=profile,
        definition_type=definition_count,
        definition_groups=definition_groups,
        incarnation_cross=cross,
        strategy=STRATEGIES[hd_type]["ja"],
        signature=SIGNATURES[hd_type]["ja"],
        not_self_theme=NOT_SELF_THEMES[hd_type]["ja"],
    )

    return chart


def format_chart(chart: HumanDesignChart, lang: str = "ja") -> str:
    """チャートを人間が読める文字列にフォーマット"""
    lines = []
    lines.append("=" * 60)
    lines.append("  Human Design Chart / ヒューマンデザイン チャート")
    lines.append("=" * 60)

    lines.append(f"\n出生日時 (UTC): {chart.birth_datetime_utc.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"Design日時(UTC): {chart.design_datetime_utc.strftime('%Y-%m-%d %H:%M:%S')}")

    # タイプ
    t = TYPES[chart.hd_type]
    lines.append(f"\nタイプ:           {t['name_ja']} ({t['name_en']})")
    lines.append(f"ストラテジー:      {chart.strategy}")
    lines.append(f"シグネチャー:      {chart.signature}")
    lines.append(f"ノットセルフ:      {chart.not_self_theme}")

    # オーソリティ
    a = AUTHORITIES[chart.authority]
    lines.append(f"オーソリティ:      {a['name_ja']} ({a['name_en']})")

    # プロファイル
    p_key = chart.profile
    p_name = PROFILE_NAMES.get(p_key, f"{p_key[0]}/{p_key[1]}")
    lines.append(f"プロファイル:      {p_name}")

    # 定義タイプ
    d = DEFINITION_TYPES[chart.definition_type]
    lines.append(f"定義:             {d['name_ja']} ({d['name_en']})")

    # インカネーション・クロス
    c = chart.incarnation_cross
    lines.append(f"インカネーション・クロス: {c['angle_ja']} {c['name']}")

    # 定義済みセンター
    lines.append(f"\n定義済みセンター:  {', '.join(sorted(chart.defined_centers))}")
    lines.append(f"未定義センター:    {', '.join(sorted(chart.undefined_centers))}")

    # 定義済みチャネル
    lines.append(f"\n定義済みチャネル ({len(chart.defined_channels)}):")
    for (ga, gb) in chart.defined_channels:
        ch = CHANNELS[(ga, gb)]
        ca = GATE_TO_CENTER[ga]
        cb = GATE_TO_CENTER[gb]
        lines.append(f"  {ga}-{gb}: {ch['name']} ({ch['name_ja']})  [{ca} ↔ {cb}]")

    # Personality活性化
    lines.append(f"\n{'─' * 60}")
    lines.append("Personality（意識側・黒）")
    lines.append(f"{'─' * 60}")
    lines.append(f"  {'天体':<10} {'記号':<4} {'経度':>10} {'ゲート':>6} {'ライン':>6}")
    for act in chart.personality_activations:
        name = PLANET_NAMES_JA[act.planet]
        sym = PLANET_SYMBOLS[act.planet]
        lines.append(f"  {name:<10} {sym:<4} {act.longitude:>10.4f}° {act.gate:>5}.{act.line}")

    # Design活性化
    lines.append(f"\n{'─' * 60}")
    lines.append("Design（無意識側・赤）")
    lines.append(f"{'─' * 60}")
    lines.append(f"  {'天体':<10} {'記号':<4} {'経度':>10} {'ゲート':>6} {'ライン':>6}")
    for act in chart.design_activations:
        name = PLANET_NAMES_JA[act.planet]
        sym = PLANET_SYMBOLS[act.planet]
        lines.append(f"  {name:<10} {sym:<4} {act.longitude:>10.4f}° {act.gate:>5}.{act.line}")

    lines.append("\n" + "=" * 60)
    return "\n".join(lines)


def _jd_to_datetime(jd: float) -> datetime:
    """ユリウス日をUTC datetimeに変換"""
    import swisseph as swe
    year, month, day, hour_frac = swe.revjul(jd)
    hours = int(hour_frac)
    minutes = int((hour_frac - hours) * 60)
    seconds = int(((hour_frac - hours) * 60 - minutes) * 60)
    return datetime(year, month, day, hours, minutes, seconds, tzinfo=timezone.utc)
