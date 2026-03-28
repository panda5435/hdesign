"""
解釈付きフルレポート生成

チャート計算結果 + 解釈データベースを統合し、
人間が読める詳細なレポートを出力する。
"""

from .calculator import HumanDesignChart, format_chart
from .bodygraph import CHANNELS, GATE_TO_CENTER, CENTERS
from .ephemeris import PLANET_NAMES_JA, PLANET_SYMBOLS
from .types import (
    TYPES, STRATEGIES, SIGNATURES, NOT_SELF_THEMES,
    AUTHORITIES, DEFINITION_TYPES, PROFILE_NAMES,
)
from .interpretations.gates import GATES
from .interpretations.channels import CHANNEL_INTERPRETATIONS
from .interpretations.details import (
    TYPE_INTERPRETATIONS,
    AUTHORITY_INTERPRETATIONS,
    PROFILE_INTERPRETATIONS,
    CENTER_INTERPRETATIONS,
)


def generate_report(chart: HumanDesignChart) -> str:
    """チャートから解釈付きフルレポートを生成"""
    sections = []

    sections.append(_header(chart))
    sections.append(_section_type(chart))
    sections.append(_section_authority(chart))
    sections.append(_section_profile(chart))
    sections.append(_section_definition(chart))
    sections.append(_section_incarnation_cross(chart))
    sections.append(_section_centers(chart))
    sections.append(_section_channels(chart))
    sections.append(_section_gates_personality(chart))
    sections.append(_section_gates_design(chart))

    return "\n".join(sections)


def _header(chart: HumanDesignChart) -> str:
    t = TYPES[chart.hd_type]
    a = AUTHORITIES[chart.authority]
    p = PROFILE_NAMES.get(chart.profile, f"{chart.profile[0]}/{chart.profile[1]}")
    d = DEFINITION_TYPES[chart.definition_type]
    c = chart.incarnation_cross

    return f"""{'═' * 70}
  HUMAN DESIGN フルレポート
{'═' * 70}

出生日時 (UTC): {chart.birth_datetime_utc.strftime('%Y-%m-%d %H:%M:%S')}
Design日時(UTC): {chart.design_datetime_utc.strftime('%Y-%m-%d %H:%M:%S')}

┌─────────────────────────────────────────────────┐
│  タイプ:     {t['name_ja']:　<20s} ({t['name_en']})
│  オーソリティ: {a['name_ja']:　<20s}
│  プロファイル: {p}
│  定義:       {d['name_ja']:　<20s}
│  クロス:     {c.get('angle_ja','')} {c.get('name','')}
│  ストラテジー: {chart.strategy}
│  シグネチャー: {chart.signature}
│  ノットセルフ: {chart.not_self_theme}
└─────────────────────────────────────────────────┘
"""


def _section_type(chart: HumanDesignChart) -> str:
    info = TYPE_INTERPRETATIONS.get(chart.hd_type, {})
    desc = info.get("description_ja", "")
    pop = info.get("population", "")

    return f"""
{'─' * 70}
■ タイプ: {info.get('name_ja', '')} ({info.get('name_en', '')})
  人口の{pop} / オーラ: {info.get('aura_ja', '')}
{'─' * 70}

{desc}
"""


def _section_authority(chart: HumanDesignChart) -> str:
    info = AUTHORITY_INTERPRETATIONS.get(chart.authority, {})
    return f"""
{'─' * 70}
■ オーソリティ（内的権威）: {info.get('name_ja', '')}
{'─' * 70}

{info.get('description_ja', '')}
"""


def _section_profile(chart: HumanDesignChart) -> str:
    info = PROFILE_INTERPRETATIONS.get(chart.profile, {})
    return f"""
{'─' * 70}
■ プロファイル: {info.get('name_ja', '')}
{'─' * 70}

{info.get('description_ja', '')}
"""


def _section_definition(chart: HumanDesignChart) -> str:
    d = DEFINITION_TYPES[chart.definition_type]
    groups_text = ""
    if chart.definition_groups:
        for i, group in enumerate(chart.definition_groups, 1):
            centers_ja = [CENTERS[c]["name_ja"] for c in sorted(group)]
            groups_text += f"  グループ{i}: {', '.join(centers_ja)}\n"

    desc = ""
    if chart.definition_type == 0:
        desc = "全てのセンターが未定義です。環境と他者のエネルギーを反射する存在。"
    elif chart.definition_type == 1:
        desc = "全ての定義済みセンターが一つに繋がっています。自己完結的なエネルギーの流れを持ち、他者を必要とせずに内部で情報を処理できます。"
    elif chart.definition_type == 2:
        desc = "定義済みセンターが2つのグループに分かれています。2つのグループを橋渡しする他者の存在がエネルギーの統合を助けます。特定のゲートやチャネルを持つ人に惹かれる傾向があります。"
    elif chart.definition_type == 3:
        desc = "定義済みセンターが3つのグループに分かれています。多くの人々との交流を通じて自分を完全に体験します。社交的な環境がエネルギーの統合を助けます。"
    elif chart.definition_type == 4:
        desc = "定義済みセンターが4つのグループに分かれています。非常にまれな定義。多様な人々との交流がエネルギーの統合に不可欠です。"

    return f"""
{'─' * 70}
■ 定義タイプ: {d['name_ja']} ({d['name_en']})
{'─' * 70}

{desc}

{groups_text}"""


def _section_incarnation_cross(chart: HumanDesignChart) -> str:
    c = chart.incarnation_cross
    gates = c.get("gates", (0, 0, 0, 0))

    gate_descs = []
    for i, (label, gate_num) in enumerate([
        ("Personality太陽", gates[0]),
        ("Personality地球", gates[1]),
        ("Design太陽", gates[2]),
        ("Design地球", gates[3]),
    ]):
        g = GATES.get(gate_num, {})
        gate_descs.append(
            f"  {label}: ゲート{gate_num} - {g.get('name_ja', '')} ({g.get('name_en', '')})"
        )

    return f"""
{'─' * 70}
■ インカネーション・クロス: {c.get('angle_ja', '')} {c.get('name', '')}
{'─' * 70}

インカネーション・クロスは人生の大きなテーマと目的を表します。
4つのゲートの組み合わせが、あなたの人生の方向性を示しています。

{chr(10).join(gate_descs)}

角度: {c.get('angle_ja', '')}
"""


def _section_centers(chart: HumanDesignChart) -> str:
    lines = []
    lines.append(f"\n{'─' * 70}")
    lines.append("■ センター（定義済み / 未定義）")
    lines.append(f"{'─' * 70}\n")

    # 定義済みセンター
    lines.append("【定義済みセンター（色付き）】\n")
    for center_key in sorted(chart.defined_centers):
        info = CENTER_INTERPRETATIONS.get(center_key, {})
        lines.append(f"  ● {info.get('name_ja', center_key)}")
        lines.append(f"    機能: {info.get('function_ja', '')}")
        lines.append(f"    {info.get('defined_ja', '')}")
        lines.append("")

    # 未定義センター
    lines.append("\n【未定義センター（白）】\n")
    for center_key in sorted(chart.undefined_centers):
        info = CENTER_INTERPRETATIONS.get(center_key, {})
        lines.append(f"  ○ {info.get('name_ja', center_key)}")
        lines.append(f"    機能: {info.get('function_ja', '')}")
        lines.append(f"    {info.get('undefined_ja', '')}")
        lines.append("")

    return "\n".join(lines)


def _section_channels(chart: HumanDesignChart) -> str:
    lines = []
    lines.append(f"\n{'─' * 70}")
    lines.append(f"■ 定義済みチャネル ({len(chart.defined_channels)})")
    lines.append(f"{'─' * 70}\n")

    for (ga, gb) in chart.defined_channels:
        ch_info = CHANNELS.get((ga, gb), {})
        interp = CHANNEL_INTERPRETATIONS.get((ga, gb), {})

        ca = GATE_TO_CENTER[ga]
        cb = GATE_TO_CENTER[gb]
        ca_ja = CENTERS[ca]["name_ja"]
        cb_ja = CENTERS[cb]["name_ja"]

        lines.append(f"  ▶ チャネル {ga}-{gb}: {interp.get('name_ja', ch_info.get('name_ja', ''))}")
        lines.append(f"    {ca_ja} ↔ {cb_ja} / {interp.get('circuit', '')} / {interp.get('type', '')}")
        lines.append(f"    {interp.get('description_ja', '')}")
        lines.append("")

    return "\n".join(lines)


def _format_gate_activation(act, side_label: str) -> str:
    """1つのゲート活性化の解釈テキストを生成"""
    g = GATES.get(act.gate, {})
    name = PLANET_NAMES_JA[act.planet]
    sym = PLANET_SYMBOLS[act.planet]
    center = GATE_TO_CENTER.get(act.gate, "?")
    center_ja = CENTERS.get(center, {}).get("name_ja", center)

    lines = []
    lines.append(f"  {sym} {name} → ゲート{act.gate}.{act.line} {g.get('name_ja', '')} ({g.get('name_en', '')})")
    lines.append(f"    センター: {center_ja} / キーノート: {g.get('keynote_ja', '')}")
    lines.append(f"    {g.get('description_ja', '')}")
    return "\n".join(lines)


def _section_gates_personality(chart: HumanDesignChart) -> str:
    lines = []
    lines.append(f"\n{'─' * 70}")
    lines.append("■ Personality（意識側・黒）ゲート活性化")
    lines.append(f"{'─' * 70}\n")

    for act in chart.personality_activations:
        lines.append(_format_gate_activation(act, "Personality"))
        lines.append("")

    return "\n".join(lines)


def _section_gates_design(chart: HumanDesignChart) -> str:
    lines = []
    lines.append(f"\n{'─' * 70}")
    lines.append("■ Design（無意識側・赤）ゲート活性化")
    lines.append(f"{'─' * 70}\n")

    for act in chart.design_activations:
        lines.append(_format_gate_activation(act, "Design"))
        lines.append("")

    return "\n".join(lines)
