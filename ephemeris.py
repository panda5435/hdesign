"""
Swiss Ephemeris ラッパー

天体暦（Swiss Ephemeris）を使用して惑星の黄道経度を計算する。
Human Design では以下の13天体を使用:
  太陽, 地球, 月, 北ノード, 南ノード,
  水星, 金星, 火星, 木星, 土星, 天王星, 海王星, 冥王星
"""

from datetime import datetime, timezone, timedelta
import swisseph as swe

# Swiss Ephemeris の天体ID
PLANET_IDS = {
    "sun":       swe.SUN,
    "moon":      swe.MOON,
    "mercury":   swe.MERCURY,
    "venus":     swe.VENUS,
    "mars":      swe.MARS,
    "jupiter":   swe.JUPITER,
    "saturn":    swe.SATURN,
    "uranus":    swe.URANUS,
    "neptune":   swe.NEPTUNE,
    "pluto":     swe.PLUTO,
    "north_node": swe.TRUE_NODE,  # 真ノード（Jovian Archive / Maia Mechanics 準拠）
}

# Human Design で使用する13天体（順序はチャート表示の標準順序）
HD_PLANETS = [
    "sun", "earth", "north_node", "south_node", "moon",
    "mercury", "venus", "mars", "jupiter", "saturn",
    "uranus", "neptune", "pluto",
]

PLANET_NAMES_JA = {
    "sun": "太陽", "earth": "地球", "moon": "月",
    "north_node": "北ノード", "south_node": "南ノード",
    "mercury": "水星", "venus": "金星", "mars": "火星",
    "jupiter": "木星", "saturn": "土星",
    "uranus": "天王星", "neptune": "海王星", "pluto": "冥王星",
}

PLANET_SYMBOLS = {
    "sun": "☉", "earth": "⊕", "moon": "☽",
    "north_node": "☊", "south_node": "☋",
    "mercury": "☿", "venus": "♀", "mars": "♂",
    "jupiter": "♃", "saturn": "♄",
    "uranus": "♅", "neptune": "♆", "pluto": "♇",
}


def datetime_to_jd(dt: datetime) -> float:
    """datetime（UTC）をユリウス日に変換"""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)

    hour = dt.hour + dt.minute / 60.0 + dt.second / 3600.0
    jd = swe.julday(dt.year, dt.month, dt.day, hour)
    return jd


def get_planet_longitude(jd: float, planet_name: str) -> float:
    """
    指定のユリウス日における天体の黄道経度を取得。

    Args:
        jd: ユリウス日
        planet_name: 天体名 ("sun", "earth", "moon", etc.)

    Returns:
        黄道経度（0-360°）
    """
    if planet_name == "earth":
        # 地球 = 太陽の反対側（180°加算）
        sun_lon = get_planet_longitude(jd, "sun")
        return (sun_lon + 180.0) % 360.0

    if planet_name == "south_node":
        # 南ノード = 北ノードの反対側
        nn_lon = get_planet_longitude(jd, "north_node")
        return (nn_lon + 180.0) % 360.0

    planet_id = PLANET_IDS[planet_name]
    result, flags = swe.calc_ut(jd, planet_id, swe.FLG_SWIEPH | swe.FLG_SPEED)
    # result[0] = 黄道経度
    return result[0]


def get_all_planet_longitudes(jd: float) -> dict[str, float]:
    """全13天体の黄道経度を取得"""
    return {planet: get_planet_longitude(jd, planet) for planet in HD_PLANETS}


def find_design_date(birth_jd: float) -> float:
    """
    Design（無意識側）の計算日時を求める。

    出生時の太陽位置から88°遡った位置に太陽があった時点を
    二分法で探索する。

    Args:
        birth_jd: 出生時のユリウス日

    Returns:
        Design 計算時点のユリウス日
    """
    # 出生時の太陽の経度
    sun_at_birth = get_planet_longitude(birth_jd, "sun")

    # 目標: 太陽がこの経度にあった時点
    target_lon = (sun_at_birth - 88.0) % 360.0

    # 約88日前を初期推定値とする（太陽は1日約1°動く）
    estimate_jd = birth_jd - 88.0

    # 二分法で精密に探索
    # 太陽は約88日前にtarget_lonにあったはず
    jd_low = estimate_jd - 5.0   # 少し余裕を持たせる
    jd_high = estimate_jd + 5.0

    for _ in range(64):  # 十分な反復回数
        jd_mid = (jd_low + jd_high) / 2.0
        sun_mid = get_planet_longitude(jd_mid, "sun")

        # 角度差を-180〜+180に正規化
        diff = (target_lon - sun_mid + 180) % 360 - 180

        if abs(diff) < 1e-8:  # 十分な精度
            return jd_mid

        if diff > 0:
            # target はまだ先 → jd_mid をもっと後にする
            jd_low = jd_mid
        else:
            # target を過ぎた → jd_mid をもっと前にする
            jd_high = jd_mid

    return (jd_low + jd_high) / 2.0
