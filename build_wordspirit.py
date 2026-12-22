#!/usr/bin/env python3
"""Build 言灵周期表.html from 龙族 言灵.txt (and element data from generate.py)."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

from generate import ELEMENTS

BASE = Path(__file__).resolve().parent
SRC = BASE / "龙族 言灵.txt"
OUT = BASE / "言灵周期表.html"

ELEMENT_BY_Z = {e[0]: e for e in ELEMENTS}

BLOOD_LABEL = {
    "black": "黑王 · 尼德霍格",
    "white": "白王",
    "bronze": "青铜与火之王",
    "sky": "天空与风之王",
    "ocean": "海洋与水之王",
    "earth": "大地与山之王",
    "unknown": "未知",
}
BLOOD_SHORT = {
    "black": "黑王",
    "white": "白王",
    "bronze": "青铜与火之王",
    "sky": "天空与风之王",
    "ocean": "海洋与水之王",
    "earth": "大地与山之王",
    "unknown": "未知",
}
BLOOD_ORDER = ["black", "white", "bronze", "sky", "ocean", "earth", "unknown"]
BLOOD_LONG = {
    "black": "黑王",
    "white": "白王",
    "bronze": "青铜与火之王",
    "sky": "天空与风之王",
    "ocean": "海洋与水之王",
    "earth": "大地与山之王",
    "unknown": "未知 / 其他",
}

# bloodline inferred from the text when the 血系源流 field is absent
BLOOD_INFER = {
    "归墟": ("ocean", "使用者为海洋与水之王"),
    "湿婆业舞": ("earth", "原文称其为大地与山之王灭世级言灵"),
    "审判": ("white", "按设定归为白王"),
    "神谕": ("white", "原文称其为白王专属言灵"),
    "苍雷支配": ("white", "使用者为白王"),
    "血脉牵引": ("white", "使用者为白王"),
}

EXTRA_CHEATS = [
    (
        "The Gathering",
        "路鸣泽给的临时言灵。星际1的秘籍，游戏中效果为施法单位法力无限。使用该言灵后，路明非就有了操纵生命的力量，解锁了“不要死”的言灵。",
    ),
    (
        "No Glues",
        "路鸣泽给的临时言灵。星际1的秘籍，游戏中效果为敌方单位无法施法。等同于副校长的言灵“戒律”。第一部中路明非使用这个言灵封印了诺顿的灭世言灵“烛龙”。不知道第二部中对芬里厄使用的和第三部中对白王赫尔佐格使用的“取消”是不是这个言灵。",
    ),
]

DANGER_NORMALIZE = {
    "中": "中等",
    "中等": "中等",
    "高": "高",
    "高危": "高危",
    "低": "低",
    "无": "无",
    "灭世": "灭世",
    "未知": "未知",
    "不明": "未知",
    "": "未知",
}
DANGER_CLASS = {
    "灭世": "annihilate",
    "高危": "high",
    "高": "high",
    "中等": "mid",
    "低": "low",
    "无": "none",
    "未知": "unknown",
}


def blood_from_raw(raw: str | None) -> str:
    raw = (raw or "").strip()
    if not raw or raw == "未知":
        return "unknown"
    if "黑" in raw:
        return "black"
    if "白王" in raw:
        return "white"
    if "青铜" in raw:
        return "bronze"
    if "天空" in raw:
        return "sky"
    if "海洋" in raw:
        return "ocean"
    if "大地" in raw:
        return "earth"
    return "unknown"


def danger_from_raw(raw: str | None) -> str:
    raw = (raw or "").strip()
    return DANGER_NORMALIZE.get(raw, raw or "未知")


def first(fields: dict[str, list[str]], key: str) -> str:
    vals = fields.get(key) or []
    return vals[0].strip() if vals else ""


def extract_quote(paras: list[str]) -> tuple[list[str], str, str]:
    paras = [p for p in paras if p and p.strip()]
    quote = quote_by = ""
    if len(paras) >= 2 and paras[-1].startswith("——"):
        quote = paras[-2]
        quote_by = paras[-1].lstrip("—").strip()
        paras = paras[:-2]
    elif paras and re.match(r'^[“”"\']', paras[-1]):
        last = paras[-1]
        m = re.match(r"^(.*?)\s*(?:--|——|”—)\s*(.+)$", last)
        if m:
            quote, quote_by = m.group(1).strip(), m.group(2).strip()
        else:
            quote = last
        paras = paras[:-1]
    return paras, quote, quote_by


def parse_source() -> dict:
    raw = SRC.read_text(encoding="utf-8").replace("•", "·")
    lines: list[str] = []
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        if s == "原创）":
            lines.append("言灵·未具名（原创）")
            continue
        if s.startswith("使用者：风魔金"):
            continue
        lines.append(s)

    split_lines: list[str] = []
    for line in lines:
        m = re.match(
            r"^言灵[：:]\s*(.+?)序列号[：:]\s*(\S+?)使用者[：:]\s*(.*)$", line
        )
        if m:
            split_lines += [
                f"言灵·{m.group(1)}",
                f"序列号：{m.group(2)}",
                f"使用者：{m.group(3)}",
            ]
        else:
            split_lines.append(line)
    lines = [
        l
        for l in split_lines
        if not re.fullmatch(r"\d{1,2}", l) and l != "一改瞬间逼格就没了"
    ]

    cut = next(i for i, l in enumerate(lines) if l.startswith("明妃特有作弊码"))
    spirit_lines, cheat_lines = lines[:cut], lines[cut + 1 :]

    compact_unknown = {
        "雷池（龙马玄一郎）",
        "不朽（樱井七海）",
        "涡（宫本志雄）",
        "苍雷支配（白王）",
        "血脉牵引（白王）",
    }
    manual_markers = (
        ("未知效果言灵：", None),
        ("因陀罗（", None),
        ("116号：", None),
        ("森罗（", None),
        ("婆裟世界（", None),
        ("修普诺斯（", None),
    )

    clean_spirit: list[str] = []
    for l in spirit_lines:
        if any(l.startswith(m) for m, _ in manual_markers):
            continue
        clean_spirit.append(l)
    spirit_lines = clean_spirit

    headings = ("言灵·", "血源刻印·")
    bare_heads = {"血的恩赐", "冰之皇"}
    field_re = re.compile(
        r"^(序列号|序号|血系源流|危险程度|发现及命名者|介绍|效果|使用者|原文|相关事件)[：:]\s*(.*)$"
    )

    raw_entries: list[dict] = []
    cur: dict | None = None
    for l in spirit_lines:
        if l.startswith(headings) or l in bare_heads:
            cur = {"heading": l, "fields": {}, "paras": []}
            raw_entries.append(cur)
            continue
        m = field_re.match(l)
        if m and cur is not None:
            cur["fields"].setdefault(m.group(1), []).append(m.group(2))
            continue
        if cur is not None:
            cur["paras"].append(l)
        else:
            raise ValueError(f"orphan line: {l}")

    # manual compact entries that follow the main numbered list
    # "未知效果言灵：雷池（…）、不朽（…）…"
    # "116号：因陀罗之怒（奥丁）" etc.
    extra_specs = [
        dict(name="雷池", users="龙马玄一郎", serial_raw="未知", tag="未知效果"),
        dict(name="不朽", users="樱井七海", serial_raw="未知", tag="未知效果"),
        dict(name="涡", users="宫本志雄", serial_raw="未知", tag="未知效果"),
        dict(name="苍雷支配", users="白王", serial_raw="未知", tag="未知效果"),
        dict(name="血脉牵引", users="白王", serial_raw="未知", tag="未知效果"),
        dict(name="因陀罗", users="阿巴斯中东人", serial_raw="未知", tag=""),
        dict(name="因陀罗之怒", users="奥丁", serial_raw="116号", tag=""),
        dict(name="森罗", users="奥丁", serial_raw="未知", tag=""),
        dict(name="婆裟世界", users="奥丁", serial_raw="未知", tag=""),
        dict(name="修普诺斯", users="富山雅史", serial_raw="未知", tag=""),
    ]

    assembled: list[dict] = []
    for r in raw_entries:
        fields, paras = r["fields"], r["paras"]
        heading = r["heading"]
        if heading.startswith("血源刻印·"):
            kind, title = "血源刻印", heading.split("·", 1)[1]
        elif heading.startswith("言灵·"):
            kind, title = "言灵", heading.split("·", 1)[1]
        else:
            kind, title = ("特殊" if heading == "血的恩赐" else "言灵"), heading
        m = re.match(r"^(.*?)（(.+)）$", title)
        if m:
            name, alias = m.group(1).strip(), m.group(2).strip()
        else:
            name, alias = title.strip(), ""

        serial_raw = first(fields, "序列号") or first(fields, "序号")
        content: list[str] = []
        for k in ("介绍", "效果", "原文"):
            content += [v.strip() for v in fields.get(k, []) if v.strip()]
        content += [p.strip() for p in paras if p.strip()]
        content = [p for p in content if p != "这个言"]
        related = [v.strip() for v in fields.get("相关事件", []) if v.strip()]
        content, quote, quote_by = extract_quote(content)

        blood = blood_from_raw(first(fields, "血系源流"))
        blood_inferred = ""
        if name in BLOOD_INFER:
            blood, blood_inferred = BLOOD_INFER[name]
        danger = danger_from_raw(first(fields, "危险程度"))
        assembled.append(
            dict(
                name=name,
                alias=alias,
                kind=kind,
                serial_raw=serial_raw,
                blood=blood,
                blood_inferred=blood_inferred,
                danger=danger,
                finder=first(fields, "发现及命名者"),
                users=first(fields, "使用者"),
                content=content,
                related=related,
                quote=quote,
                quote_by=quote_by,
            )
        )

    existing_names = {e["name"] for e in assembled}
    for spec in extra_specs:
        if spec["name"] == "因陀罗之怒":
            content = [
                "原文仅以「116号：因陀罗之怒（奥丁）」记录，未给出具体效果描述。"
            ]
        else:
            content = [
                "原文未记载该言灵的具体效果，仅列出名称与相关使用者。"
            ]
        if spec["name"] in existing_names:
            continue
        blood = blood_from_raw("")
        blood_inferred = ""
        if spec["name"] in BLOOD_INFER:
            blood, blood_inferred = BLOOD_INFER[spec["name"]]
        assembled.append(
            dict(
                name=spec["name"],
                alias="",
                kind="言灵",
                serial_raw=spec["serial_raw"],
                blood=blood,
                blood_inferred=blood_inferred,
                danger="未知",
                finder="",
                users=spec["users"],
                content=content,
                related=[],
                quote="",
                quote_by="",
                tag=spec["tag"],
            )
        )

    # order for unnumbered entries: keep source order, move the 116 entry into grid
    # cheat codes
    cheats: list[dict] = []
    cheat_cur = None
    for l in cheat_lines:
        m = re.match(r"^\d+[\.、]\s*(.+)$", l)
        if m and len(m.group(1)) < 40:
            cheat_cur = {"name": m.group(1).strip(), "content": []}
            cheats.append(cheat_cur)
        elif cheat_cur is not None:
            cheat_cur["content"].append(l)

    for name, content in EXTRA_CHEATS:
        cheats.append({"name": name, "content": [content]})

    return {"entries": assembled, "cheats": cheats}


def finalize(parsed: dict) -> dict:
    entries: list[dict] = []
    eid = 0
    grid_used: dict[int, str] = {}
    for raw in parsed["entries"]:
        name = raw["name"]
        serial_raw = raw.get("serial_raw", "").strip()
        serial_note = ""
        if name == "吸血镰":
            serial_note = (
                f"原文序列号为 {serial_raw}，现按要求直接置于 71 号位"
                "（对应元素 Lu 镥）。"
            )
            serial_raw = "71"
        z = None
        mz = re.fullmatch(r"(\d{1,3})(?:号)?", serial_raw)
        if mz:
            zn = int(mz.group(1))
            if 1 <= zn <= 121:
                z = zn
        tag = raw.get("tag", "")
        alias = raw.get("alias", "")

        # classify grid placement
        grid = None
        if z is not None and z <= 118:
            el = ELEMENT_BY_Z[z]
            _, sym, zh, en, _, group, period = el
            if group == 0:
                start = 57 if z <= 71 else 89
                col, row = 3 + (z - start), 9 if z <= 71 else 10
            else:
                col, row = group, period
            grid = {"col": col, "row": row, "zone": "main"}
        elif z == 121:
            grid = {"col": 3, "row": 8, "zone": "ext"}

        # variant: serial like 59+（原71）
        if name == "吸血镰":
            tag = "衍生"
            alias = alias or ""
        elif z is None and re.match(r"^\d+\+", serial_raw):
            tag = "衍生"
            alias = alias or ""

        if raw["kind"] == "言灵" and not tag:
            if name == "未具名" and "原创" in alias:
                tag = "原创"
            elif name == "未具名" and "残页" in alias:
                tag = "残页"

        # serial label used on cards
        if serial_raw:
            serial_label = serial_raw
        else:
            serial_label = "未编号"

        # element info for detail modal
        element = None
        if z is not None and z in ELEMENT_BY_Z:
            _, sym, zh, en, _cat, group, period = ELEMENT_BY_Z[z]
            element = {
                "sym": sym,
                "zh": zh,
                "en": en,
                "group": group,
                "period": period,
                "fblock": group == 0,
                "future": False,
            }
        elif z == 121:
            element = {
                "sym": "—",
                "zh": "未发现",
                "en": "Undiscovered",
                "group": 3,
                "period": 8,
                "fblock": False,
                "future": True,
            }

        blood = raw["blood"]
        danger = raw["danger"]
        eid += 1
        entry = {
            "id": f"e{eid}",
            "name": name,
            "alias": alias,
            "kind": raw["kind"],
            "tag": tag,
            "serial_raw": serial_raw,
            "serial_note": serial_note,
            "serial_label": serial_label,
            "z": z,
            "grid": grid,
            "element": element,
            "blood": blood,
            "blood_label": BLOOD_LABEL[blood],
            "blood_inferred": raw.get("blood_inferred", ""),
            "danger": danger,
            "danger_class": DANGER_CLASS.get(danger, "unknown"),
            "finder": raw.get("finder", ""),
            "users": raw.get("users", ""),
            "content": raw.get("content", []),
            "related": raw.get("related", []),
            "quote": raw.get("quote", ""),
            "quote_by": raw.get("quote_by", ""),
            "search": "",
        }
        if grid is not None:
            if z in grid_used:
                raise ValueError(f"duplicate grid z={z}")
            grid_used[z] = entry["id"]
        search_bits = [
            entry["name"],
            entry["alias"],
            entry["kind"],
            entry["tag"],
            entry["serial_raw"],
            entry["serial_label"],
            entry["serial_note"],
            BLOOD_LABEL[blood],
            entry["danger"],
            entry["finder"],
            entry["users"],
            *entry["content"],
            *entry["related"],
            entry["quote"],
            entry["quote_by"],
        ]
        entry["search"] = " ".join(b for b in search_bits if b).lower()
        entries.append(entry)

    cheats = []
    for i, c in enumerate(parsed["cheats"], 1):
        cid = f"c{i}"
        content = c["content"]
        cheats.append(
            {
                "id": cid,
                "name": c["name"],
                "alias": "",
                "kind": "作弊码",
                "tag": "",
                "serial_raw": "",
                "serial_note": "",
                "serial_label": f"作弊码 {i}",
                "z": None,
                "grid": None,
                "element": None,
                "blood": None,
                "blood_label": "",
                "blood_inferred": "",
                "danger": "",
                "danger_class": "",
                "finder": "",
                "users": "",
                "content": content,
                "related": [],
                "quote": "",
                "quote_by": "",
                "search": " ".join([c["name"], *content]).lower(),
            }
        )
    return {"entries": entries, "cheats": cheats}


# ---------------------------------------------------------------------------
# HTML rendering
# ---------------------------------------------------------------------------

CELL_W, CELL_H = 68, 84
GAP_X, GAP_Y = 4, 6
PITCH_X, PITCH_Y = CELL_W + GAP_X, CELL_H + GAP_Y
LABEL_W = 40
TOP = 30
EXT_TOP = TOP + 7 * PITCH_Y
FB_TOP = EXT_TOP + CELL_H + 24
STAGE_W = LABEL_W + 18 * PITCH_X - GAP_X
STAGE_H = FB_TOP + PITCH_Y + CELL_H + 18


def x_col(col: int) -> int:
    return LABEL_W + (col - 1) * PITCH_X


def y_row(row: int) -> int:
    if row in (9, 10):
        return FB_TOP + (row - 9) * PITCH_Y
    return TOP + (row - 1) * PITCH_Y


def position_of(grid: dict) -> tuple[int, int]:
    return x_col(grid["col"]), y_row(grid["row"])


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def render_cell(e: dict) -> str:
    left, top = position_of(e["grid"])
    el_sym = e["element"]["sym"] if e.get("element") else "—"
    name = e["name"]
    n = len(name)
    size_cls = f"len-{max(2, min(n, 6))}"
    num = f"{e['z']:02d}" if e["z"] else e["serial_label"]
    tip = (
        f"{e['serial_raw']} · {name} · {e['blood_label']} · 危险程度：{e['danger']}"
    )
    return (
        f'<button class="cell has-data bl-{e["blood"]}" type="button" '
        f'style="left:{left}px;top:{top}px" data-id="{e["id"]}" '
        f'data-blood="{e["blood"]}" title="{esc(tip)}" '
        f'aria-label="{esc(tip)}">'
        f'<span class="cell-num">{esc(num)}</span>'
        f'<span class="cell-el">{esc(el_sym)}</span>'
        f'<span class="cell-name {size_cls}">{esc(name)}</span>'
        f'<span class="cell-danger d-{e["danger_class"]}">{esc(e["danger"])}</span>'
        f"</button>"
    )


def render_ghost(z: int, sym: str, zh: str, col: int, top: int) -> str:
    left = x_col(col)
    return (
        f'<div class="cell empty" style="left:{left}px;top:{top}px" aria-hidden="true">'
        f'<span class="cell-num">{z}</span>'
        f'<span class="ghost-sym">{esc(sym)}</span>'
        f'<span class="ghost-zh">{esc(zh)}</span>'
        f"</div>"
    )


def render_main_grid(data: dict) -> str:
    entries = data["entries"]
    by_z = {e["z"]: e for e in entries if e["grid"] and e["z"] is not None}
    parts: list[str] = []

    # group numbers
    for g in range(1, 19):
        left = x_col(g)
        parts.append(
            f'<div class="axis gnum" style="left:{left}px;width:{CELL_W}px">{g}</div>'
        )
    # period numbers (1–7 + extension row 8)
    for p in range(1, 9):
        top = y_row(p) + CELL_H // 2 - 6
        parts.append(
            f'<div class="axis pnum" style="top:{top}px">{p}</div>'
        )
    for row, label in ((9, "镧系"), (10, "锕系")):
        top = y_row(row) + CELL_H // 2 - 7
        accent = "bl-black" if row == 9 else "bl-white"
        parts.append(
            f'<div class="axis fb {accent}" style="top:{top}px">{label}</div>'
        )
    # spacer cells (period 6/7 group 3)
    for period, rng, label in ((6, "57–71", "镧系"), (7, "89–103", "锕系")):
        left, top = x_col(3), y_row(period)
        parts.append(
            f'<div class="spacer" style="left:{left}px;top:{top}px;width:{CELL_W}px;height:{CELL_H}px">'
            f'<span class="sp-num">{rng}</span><span class="sp-lab">{label}</span></div>'
        )

    # real element positions (occupied → 言灵 cell, otherwise ghost)
    for z, sym, zh, en, cat, group, period in ELEMENTS:
        if group == 0:
            start = 57 if z <= 71 else 89
            col = 3 + (z - start)
            top = y_row(9 if z <= 71 else 10)
        else:
            col, top = group, y_row(period)
        if z in by_z:
            parts.append(render_cell(by_z[z]))
        else:
            parts.append(render_ghost(z, sym, zh, col, top))

    # period 8 extension row (directly under period 7, before the detached f-block rows)
    ext_top = y_row(8)
    for num, sym, name, pos, tip in (
        (
            119,
            "Uue",
            "Ununennium",
            "第1族 碱金属",
            "119 · Uue · Ununennium · 第 8 周期 · 第 1 族（碱金属）· IUPAC 系统命名 · 元素尚未发现",
        ),
        (
            120,
            "Ubn",
            "Unbinilium",
            "第2族 碱土金属",
            "120 · Ubn · Unbinilium · 第 8 周期 · 第 2 族（碱土金属）· IUPAC 系统命名 · 元素尚未发现",
        ),
    ):
        parts.append(
            f'<div class="cell future-el" style="left:{x_col(num - 118)}px;top:{ext_top}px" '
            f'title="{esc(tip)}" aria-label="{esc(tip)}">'
            f'<span class="cell-num">{num}</span>'
            f'<span class="future-sym">{sym}</span>'
            f'<span class="future-name">{name}</span>'
            f'<span class="future-pos">{pos}</span>'
            f"</div>"
        )
    if 121 in by_z:
        parts.append(render_cell(by_z[121]))
    return (
        f'<div class="table-scroll"><div class="table-stage" style="width:{STAGE_W}px;height:{STAGE_H}px">'
        + "".join(parts)
        + "</div></div>"
    )


def render_bloodline_view(data: dict) -> str:
    entries = [e for e in data["entries"] if e["kind"] in ("言灵", "特殊")]
    groups: dict[str, list[tuple[int, dict]]] = {k: [] for k in BLOOD_ORDER}
    for idx, e in enumerate(entries):
        groups[e["blood"]].append((idx, e))
    cols = []
    for k in BLOOD_ORDER:
        items = sorted(
            groups[k],
            key=lambda t: (0, t[1]["z"]) if t[1]["z"] else (1, t[0]),
        )
        cards = []
        for _, e in items:
            num = f"{e['z']:02d}" if e["z"] else "—"
            sym = e["element"]["sym"] if e.get("element") else ""
            el_html = (
                f'<span class="bcard-el">{esc(sym)}</span>'
                if sym
                else '<span class="bcard-el none"></span>'
            )
            tip = (
                f"{e['serial_raw'] or '未编号'} · {e['name']} · "
                f"{e['blood_label']} · 危险程度：{e['danger']}"
            )
            cards.append(
                f'<button class="bcard" type="button" data-id="{e["id"]}" '
                f'data-blood="{e["blood"]}" title="{esc(tip)}" aria-label="{esc(tip)}">'
                f'<span class="bcard-num">{num}</span>'
                f'<span class="bcard-name">{esc(e["name"])}</span>'
                f'{el_html}'
                f'<span class="bcard-danger d-{e["danger_class"]}">{esc(e["danger"])}</span>'
                f'</button>'
            )
        cards_html = "".join(cards)
        cols.append(
            f'<section class="bl-col bl-{k}" data-blood="{k}" aria-label="{BLOOD_LONG[k]}">'
            f'<div class="bl-col-head"><span class="dot"></span>'
            f'<span class="bl-col-name">{BLOOD_LONG[k]}</span>'
            f'<span class="bl-col-count">{len(items)}</span></div>'
            f'<div class="bl-col-list">{cards_html}</div>'
            f'</section>'
        )
    cols_html = "".join(cols)
    return (
        f'<div class="bloodline-scroll"><div class="bl-stage">{cols_html}</div></div>'
    )


def render_uw_card(e: dict) -> str:
    excerpt = e["content"][0] if e["content"] else "原文未记载具体效果。"
    serial = e["serial_raw"] or "未编号"
    tag_html = f'<span class="uw-tag">{esc(e["tag"])}</span>' if e["tag"] else ""
    alias_html = ""
    if e["alias"] and e["alias"] != e["tag"]:
        alias_html = f'<span class="uw-alias">{esc(e["alias"])}</span>'
    user_html = (
        f'<span class="uw-user">使用者 · {esc(e["users"])}</span>'
        if e["users"]
        else '<span class="uw-user">使用者 · 未知</span>'
    )
    tip = f"{serial} · {e['name']} · {e['blood_label']} · 危险程度：{e['danger']}"
    return (
        f'<button class="uw-card bl-{e["blood"]}" type="button" data-id="{e["id"]}" '
        f'data-blood="{e["blood"]}" title="{esc(tip)}">'
        f'<span class="uw-top"><span class="uw-serial">{esc(serial)}</span>'
        f'<span class="uw-blood">{esc(BLOOD_SHORT[e["blood"]])}</span></span>'
        f'<span class="uw-name-row"><span class="uw-name">{esc(e["name"])}</span>{tag_html}</span>'
        f"{alias_html}"
        f'<span class="uw-desc">{esc(excerpt)}</span>'
        f'<span class="uw-foot">{user_html}'
        f'<span class="uw-danger d-{e["danger_class"]}">{esc(e["danger"])}</span></span>'
        f"</button>"
    )


def render_special_card(e: dict) -> str:
    excerpt = e["content"][0] if e["content"] else "原文未记载具体效果。"
    serial = e["serial_raw"] or "无"
    return (
        f'<button class="uw-card special-card" type="button" data-id="{e["id"]}" data-blood="unknown">'
        f'<span class="uw-top"><span class="uw-serial">序列号 · {esc(serial)}</span>'
        f'<span class="uw-blood">血源刻印</span></span>'
        f'<span class="uw-name-row"><span class="uw-name">所罗门的小钥匙</span>'
        f'<span class="uw-tag">血源刻印</span></span>'
        f'<span class="uw-alias">并非言灵 · 完全遗传而来 · 可沟通炼金物品</span>'
        f'<span class="uw-desc">{esc(excerpt)}</span>'
        f'<span class="uw-foot"><span class="uw-user">发现者 · {esc(e["finder"])}</span>'
        f'<span class="uw-danger d-{e["danger_class"]}">{esc(e["danger"])}</span></span>'
        f"</button>"
    )


def render_cheat_item(i: int, c: dict) -> str:
    excerpt = c["content"][0] if c["content"] else ""
    return (
        f'<button class="cheat-item" type="button" data-id="{c["id"]}" data-blood="cheat">'
        f'<span class="cheat-idx">{i:02d}</span>'
        f'<span class="cheat-main"><span class="cheat-name">{esc(c["name"])}</span>'
        f'<span class="cheat-desc">{esc(excerpt)}</span></span>'
        f'<span class="cheat-arrow">→</span>'
        f"</button>"
    )


CSS = r"""
* { box-sizing: border-box; }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
html { scroll-behavior: smooth; -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  min-height: 100vh;
  color: #e8edf5;
  font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", "Source Han Sans SC", system-ui, sans-serif;
  background:
    radial-gradient(1100px 620px at 8% -5%, rgba(124, 58, 237, .20), transparent 60%),
    radial-gradient(950px 560px at 96% 0%, rgba(14, 165, 233, .15), transparent 58%),
    radial-gradient(800px 520px at 50% 112%, rgba(231, 194, 125, .07), transparent 62%),
    #070a11;
  background-attachment: fixed;
  -webkit-font-smoothing: antialiased;
}
:root {
  --line: rgba(148, 163, 184, .14);
  --mono: "SF Mono", ui-monospace, "JetBrains Mono", Menlo, Consolas, monospace;
  --gold: #e7c27d;
}
button { font: inherit; color: inherit; -webkit-appearance: none; appearance: none; }
[hidden] { display: none !important; }
.bl-black { --accent: #b99cff; --fill: rgba(139, 92, 246, .18); --line: rgba(185, 156, 255, .50); --glow: rgba(139, 92, 246, .40); }
.bl-white { --accent: #f6c76b; --fill: rgba(245, 158, 11, .15); --line: rgba(246, 199, 107, .50); --glow: rgba(245, 158, 11, .32); }
.bl-bronze { --accent: #ff8a7a; --fill: rgba(239, 68, 68, .16); --line: rgba(255, 138, 122, .50); --glow: rgba(239, 68, 68, .34); }
.bl-sky { --accent: #6dd9f0; --fill: rgba(34, 211, 238, .14); --line: rgba(109, 217, 240, .48); --glow: rgba(34, 211, 238, .30); }
.bl-ocean { --accent: #7aa7ff; --fill: rgba(59, 130, 246, .17); --line: rgba(122, 167, 255, .50); --glow: rgba(59, 130, 246, .34); }
.bl-earth { --accent: #8fe3a8; --fill: rgba(74, 222, 128, .14); --line: rgba(143, 227, 168, .48); --glow: rgba(74, 222, 128, .30); }
.bl-unknown { --accent: #a8b3c4; --fill: rgba(148, 163, 184, .12); --line: rgba(168, 179, 196, .38); --glow: rgba(148, 163, 184, .24); }
.bl-relic { --accent: #e7c27d; --fill: rgba(231, 194, 125, .09); --line: rgba(231, 194, 125, .36); --glow: rgba(231, 194, 125, .24); }
.bl-cheat { --accent: #67e8f9; --fill: rgba(103, 232, 249, .10); --line: rgba(103, 232, 249, .38); --glow: rgba(103, 232, 249, .25); }

.page { max-width: 1430px; margin: 0 auto; padding: 0 28px 54px; }

/* hero */
.hero { display: flex; justify-content: space-between; align-items: flex-end; gap: 30px; flex-wrap: wrap; padding: 36px 0 28px; }
.hero-main { display: flex; gap: 22px; align-items: flex-start; min-width: 0; }
.seal {
  flex: 0 0 auto; width: 60px; height: 60px; margin-top: 8px; border-radius: 12px;
  background: linear-gradient(150deg, #a91d1d, #6e1014);
  border: 1px solid rgba(248, 214, 160, .45);
  box-shadow: 0 10px 26px rgba(155, 20, 20, .35), inset 0 0 0 2px rgba(255, 230, 190, .12);
  display: flex; align-items: center; justify-content: center; transform: rotate(-2.5deg);
}
.seal span { writing-mode: vertical-rl; font-family: "Songti SC", "STSong", "Noto Serif SC", serif; font-size: 22px; letter-spacing: 3px; font-weight: 700; color: #fbe7c6; line-height: 1; }
.eyebrow { font-family: var(--mono); font-size: 10px; letter-spacing: 3.6px; color: #b99a63; margin: 0 0 10px; }
.hero-title {
  margin: 0; font-size: clamp(38px, 4.8vw, 58px); line-height: 1.06; font-weight: 900; letter-spacing: 5px;
  background: linear-gradient(180deg, #fff9ec 0%, #efd7a6 52%, #b98b4e 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent; -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 2px 14px rgba(231, 194, 125, .15));
}
.hero-tagline { margin: 15px 0 0; max-width: 780px; font-size: 13.5px; line-height: 1.9; color: #93a3b8; }
.hero-tagline b { color: #d9c092; font-weight: 600; }
.stats { display: flex; gap: 10px; flex-wrap: wrap; }
.stat { min-width: 94px; padding: 11px 15px 10px; border-radius: 14px; border: 1px solid var(--line); background: linear-gradient(180deg, rgba(18, 26, 44, .85), rgba(11, 16, 29, .7)); box-shadow: inset 0 1px 0 rgba(255, 255, 255, .04); }
.stat b { display: block; font-family: var(--mono); font-size: 19px; font-weight: 700; color: #ecd3a1; letter-spacing: .5px; line-height: 1.2; }
.stat span { display: block; margin-top: 4px; font-size: 10.5px; color: #7f8fa6; letter-spacing: 1px; }

/* controls */
.controls { margin: 4px 0 8px; padding: 15px 18px 16px; border-radius: 18px; border: 1px solid var(--line); background: linear-gradient(180deg, rgba(15, 22, 38, .86), rgba(10, 15, 27, .78)); box-shadow: inset 0 1px 0 rgba(255, 255, 255, .03); }
.controls-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.search { flex: 1 1 280px; max-width: 430px; display: flex; align-items: center; gap: 9px; height: 40px; padding: 0 13px; border-radius: 11px; border: 1px solid rgba(148, 163, 184, .18); background: rgba(6, 10, 20, .78); color: #7f8fa6; transition: border-color .15s, box-shadow .15s; }
.search:focus-within { border-color: rgba(231, 194, 125, .55); box-shadow: 0 0 0 3px rgba(231, 194, 125, .10); }
.search svg { flex: 0 0 auto; }
.search input { flex: 1; min-width: 0; border: 0; outline: 0; background: transparent; color: #e8edf5; font-size: 13px; }
.search input::placeholder { color: #5f6f86; }
.status { font-size: 12px; color: #8796ac; margin-left: auto; white-space: nowrap; font-variant-numeric: tabular-nums; }
.status b { color: #e7c27d; font-weight: 600; }
.reset-btn { display: none; align-items: center; height: 32px; padding: 0 12px; border-radius: 999px; border: 1px solid rgba(231, 194, 125, .38); background: rgba(231, 194, 125, .08); color: #e7c27d; font-size: 12px; cursor: pointer; transition: background .15s; }
.reset-btn:hover { background: rgba(231, 194, 125, .16); }
.reset-btn.visible { display: inline-flex; }
.legend { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 13px; align-items: center; }
.legend-label { font-size: 11px; letter-spacing: 1.5px; color: #6c7c93; margin-right: 4px; }
.chip { display: inline-flex; align-items: center; gap: 7px; height: 30px; padding: 0 11px 0 10px; border-radius: 999px; border: 1px solid rgba(148, 163, 184, .16); background: rgba(15, 22, 38, .6); color: #b9c6d8; font-size: 12px; cursor: pointer; transition: all .15s ease; white-space: nowrap; }
.chip .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--accent); box-shadow: 0 0 8px var(--glow); }
.chip .chip-count { font-family: var(--mono); font-size: 10px; color: #6f8098; }
.chip:hover { border-color: var(--line); background: var(--fill); color: var(--accent); }
.chip[aria-pressed="true"] { border-color: var(--accent); background: var(--fill); color: var(--accent); box-shadow: 0 0 0 1px var(--line), 0 0 18px -6px var(--glow); }
.chip[aria-pressed="true"] .chip-count { color: var(--accent); opacity: .8; }
.chip-note { font-size: 10.5px; color: #5f6f86; margin-left: 2px; }

.no-results { margin: 12px 0 0; padding: 16px; border-radius: 14px; border: 1px dashed rgba(148, 163, 184, .22); background: rgba(148, 163, 184, .04); color: #8796ac; font-size: 13px; text-align: center; }

/* section heads */
.section-head { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; flex-wrap: wrap; margin: 28px 2px 13px; }
.section-title { display: flex; align-items: center; gap: 10px; margin: 0; font-size: 18px; font-weight: 800; letter-spacing: 1.5px; color: #eef3fa; }
.section-title::before { content: ""; width: 4px; height: 18px; border-radius: 2px; background: linear-gradient(180deg, #f3ddb0, #b58543); box-shadow: 0 0 12px rgba(231, 194, 125, .35); }
.section-title em { font-style: normal; font-family: var(--mono); font-size: 10px; letter-spacing: 2.4px; color: #6d7d94; font-weight: 500; margin-left: 4px; }
.section-hint { font-size: 11.5px; color: #6d7d94; }

/* main table */
.table-panel {
  position: relative; overflow: hidden; border: 1px solid var(--line); border-radius: 20px;
  background:
    radial-gradient(820px 320px at 50% 0%, rgba(99, 102, 241, .08), transparent 70%),
    linear-gradient(180deg, rgba(15, 22, 38, .74), rgba(9, 13, 24, .84));
  box-shadow: 0 26px 70px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .035);
  padding: 16px 14px 18px;
}
.table-scroll { overflow-x: auto; padding: 2px 4px 8px; scrollbar-color: rgba(148, 163, 184, .25) transparent; }
.table-scroll::-webkit-scrollbar { height: 8px; }
.table-scroll::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, .22); border-radius: 8px; }
.table-scroll::-webkit-scrollbar-track { background: transparent; }
.table-stage { position: relative; margin: 0 auto; }
.axis { position: absolute; font-family: var(--mono); font-size: 10.5px; color: #5e6f87; line-height: 1; user-select: none; }
.axis.gnum { top: 5px; height: 16px; text-align: center; }
.axis.pnum { left: 4px; width: 22px; text-align: right; font-weight: 600; }
.axis.fb { left: 0; width: 33px; text-align: right; font-family: inherit; font-size: 10px; font-weight: 600; letter-spacing: .4px; color: var(--accent); opacity: .95; }
.spacer { position: absolute; border-radius: 11px; border: 1px dashed rgba(148, 163, 184, .22); background: rgba(148, 163, 184, .035); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; color: #7586a0; user-select: none; }
.sp-num { font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: .3px; }
.sp-lab { font-size: 9px; color: #5f7089; letter-spacing: 1px; }

.cell { position: absolute; width: 68px; height: 84px; border-radius: 11px; padding: 0; display: block; user-select: none; }
.cell.empty { background: rgba(148, 163, 184, .035); border: 1px solid rgba(148, 163, 184, .075); }
.cell.empty .cell-num { position: absolute; left: 7px; top: 6px; font-family: var(--mono); font-size: 9px; color: #36455b; }
.ghost-sym { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-family: var(--mono); font-size: 17px; font-weight: 700; color: #2d3b51; transform: translateY(-4px); letter-spacing: .5px; }
.ghost-zh { position: absolute; left: 0; right: 0; bottom: 9px; text-align: center; font-size: 9px; color: #2b394e; }
.cell.empty.future { border-style: dashed; background: transparent; }
.cell.empty.future .ghost-sym { font-size: 15px; color: #33425a; }
.cell.has-data {
  background: linear-gradient(160deg, var(--fill) 0%, rgba(13, 19, 34, .8) 76%);
  border: 1px solid var(--line); cursor: pointer; text-align: center;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .055);
  transition: transform .16s ease, border-color .16s ease, box-shadow .16s ease, opacity .18s ease;
}
.cell.has-data:hover, .cell.has-data:focus-visible { transform: translateY(-3px); border-color: var(--accent); box-shadow: 0 10px 24px -8px rgba(0, 0, 0, .7), 0 0 22px -6px var(--glow), inset 0 1px 0 rgba(255, 255, 255, .08); z-index: 4; outline: none; }
.cell.has-data:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.cell-num { position: absolute; top: 7px; left: 8px; font-family: var(--mono); font-size: 10.5px; font-weight: 700; color: var(--accent); letter-spacing: .2px; }
.cell.has-data .cell-el { position: absolute; top: 8px; right: 8px; font-family: var(--mono); font-size: 9px; font-weight: 600; color: #6f819a; letter-spacing: .3px; }
.cell-name { position: absolute; left: 50%; top: 44%; transform: translate(-50%, -50%); color: var(--accent); font-weight: 800; white-space: nowrap; line-height: 1; text-shadow: 0 2px 10px rgba(0, 0, 0, .45); pointer-events: none; }
.cell-name.len-2 { font-size: 20px; letter-spacing: 1px; }
.cell-name.len-3 { font-size: 16.5px; letter-spacing: .5px; }
.cell-name.len-4 { font-size: 14px; letter-spacing: 0; }
.cell-name.len-5 { font-size: 11.8px; letter-spacing: 0; }
.cell-name.len-6 { font-size: 10px; }
.cell-danger { position: absolute; left: 0; right: 0; bottom: 8px; font-size: 9px; font-weight: 600; letter-spacing: .6px; line-height: 1; pointer-events: none; }
.cell-danger::before { content: ""; display: inline-block; width: 4px; height: 4px; border-radius: 50%; background: currentColor; margin-right: 3px; vertical-align: 1.5px; opacity: .9; }
.d-annihilate { color: #ff7b7b; }
.d-high { color: #ffa778; }
.d-mid { color: #ecc56f; }
.d-low { color: #86d9a4; }
.d-none { color: #98a6ba; }
.d-unknown { color: #6f8098; }
.cell.has-data.dimmed { opacity: .14; filter: saturate(.3); }
.cell.has-data.hit { border-color: var(--accent); box-shadow: 0 0 0 1px var(--line), 0 0 24px -6px var(--glow); z-index: 2; }
.table-stage.filtering .cell.empty, .table-stage.filtering .spacer { opacity: .32; }
.table-stage.filtering .axis { opacity: .55; }
.table-stage .cell, .table-stage .spacer, .table-stage .axis { transition-property: opacity, transform, border-color, box-shadow; transition-duration: .18s; }

/* unnumbered cards */
.uw-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(232px, 1fr)); gap: 12px; }
.uw-card {
  position: relative; display: flex; flex-direction: column; align-items: stretch; gap: 7px; text-align: left;
  padding: 14px 15px 13px; border-radius: 14px; border: 1px solid var(--line);
  background: linear-gradient(160deg, var(--fill) 0%, rgba(13, 19, 34, .8) 74%);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .045); cursor: pointer; min-height: 154px;
  transition: transform .16s ease, border-color .16s ease, box-shadow .16s ease, opacity .16s ease;
}
.uw-card:hover, .uw-card:focus-visible { transform: translateY(-3px); border-color: var(--accent); box-shadow: 0 14px 30px -14px rgba(0, 0, 0, .8), 0 0 22px -8px var(--glow); outline: none; }
.uw-card:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.uw-card.hit { border-color: var(--accent); box-shadow: 0 0 22px -8px var(--glow); }
.uw-card[style*="display: none"] { display: none !important; }
.uw-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-family: var(--mono); font-size: 10px; letter-spacing: .4px; }
.uw-serial { color: var(--accent); font-weight: 700; }
.uw-blood { color: #7f8fa6; font-family: inherit; font-size: 10px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.uw-name-row { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
.uw-name { font-size: 18px; font-weight: 800; color: var(--accent); letter-spacing: .5px; line-height: 1.2; }
.uw-tag { display: inline-flex; align-items: center; height: 18px; padding: 0 7px; border-radius: 999px; border: 1px solid var(--line); background: rgba(255, 255, 255, .035); color: var(--accent); font-size: 9.5px; letter-spacing: .5px; white-space: nowrap; }
.uw-alias { font-size: 11px; color: var(--accent); opacity: .85; margin-top: -3px; line-height: 1.5; }
.uw-desc { font-size: 12px; line-height: 1.75; color: #8fa0b6; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; margin-top: 1px; }
.uw-foot { margin-top: auto; padding-top: 7px; display: flex; justify-content: space-between; align-items: center; gap: 10px; font-size: 10.5px; color: #687992; border-top: 1px dashed rgba(148, 163, 184, .12); }
.uw-user { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; flex: 1; }
.uw-danger { flex: 0 0 auto; font-weight: 700; letter-spacing: .5px; }

/* special */
.special-grid { display: grid; grid-template-columns: minmax(0, .92fr) minmax(0, 1.08fr); gap: 14px; align-items: stretch; }
.special-grid.no-relic, .special-grid.no-cheats { grid-template-columns: 1fr; }
.special-card { --accent: #e7c27d; --fill: rgba(231, 194, 125, .075); --line: rgba(231, 194, 125, .34); --glow: rgba(231, 194, 125, .22); min-height: 100%; }
.special-card .uw-name { font-size: 21px; }
.cheat-wrap { border: 1px solid rgba(103, 232, 249, .16); border-radius: 16px; background: linear-gradient(180deg, rgba(11, 22, 36, .72), rgba(8, 14, 26, .82)); padding: 12px; display: flex; flex-direction: column; gap: 8px; }
.cheat-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; padding: 2px 6px 4px; font-size: 11px; color: #7f8fa6; letter-spacing: 1px; }
.cheat-head b { color: #67e8f9; font-weight: 600; font-family: var(--mono); font-size: 10px; letter-spacing: 1.5px; }
.cheat-item { display: flex; align-items: center; gap: 12px; width: 100%; text-align: left; padding: 10px 12px; border-radius: 11px; border: 1px solid rgba(103, 232, 249, .14); background: rgba(8, 15, 28, .65); cursor: pointer; transition: border-color .15s, background .15s, transform .15s; }
.cheat-item:hover, .cheat-item:focus-visible { border-color: rgba(103, 232, 249, .55); background: rgba(15, 35, 52, .65); box-shadow: 0 0 20px -8px rgba(103, 232, 249, .4); outline: none; transform: translateX(2px); }
.cheat-idx { font-family: var(--mono); font-size: 10px; color: #67e8f9; opacity: .8; width: 18px; flex: 0 0 auto; }
.cheat-main { min-width: 0; flex: 1; display: flex; flex-direction: column; gap: 3px; }
.cheat-name { font-family: var(--mono); font-size: 12.5px; font-weight: 700; color: #d7f7fd; letter-spacing: .2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cheat-desc { font-size: 11px; line-height: 1.6; color: #7e90a8; display: -webkit-box; -webkit-line-clamp: 1; -webkit-box-orient: vertical; overflow: hidden; }
.cheat-arrow { color: #4c6b7c; font-family: var(--mono); }
.cheat-item:hover .cheat-arrow { color: #67e8f9; }

/* period 8 extension row */
.cell.future-el {
  border: 1px dashed rgba(148, 163, 184, .28);
  background: linear-gradient(160deg, rgba(148, 163, 184, .07), rgba(11, 17, 30, .6));
}
.cell.future-el .cell-num { top: 7px; left: 8px; font-family: var(--mono); font-size: 10.5px; font-weight: 700; color: #9fb0c6; }
.future-sym { position: absolute; left: 0; right: 0; top: 24px; text-align: center; font-family: var(--mono); font-size: 16px; font-weight: 700; color: #cbd5e3; line-height: 1; letter-spacing: .3px; }
.future-name { position: absolute; left: 0; right: 0; top: 44px; text-align: center; font-family: var(--mono); font-size: 7.8px; color: #93a4bb; white-space: nowrap; }
.future-pos { position: absolute; left: 0; right: 0; bottom: 8px; text-align: center; font-size: 8.3px; color: #6f819a; white-space: nowrap; }

/* view switch + bloodline columns */
.view-controls { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
.view-switch { display: inline-flex; padding: 3px; border-radius: 999px; border: 1px solid var(--line); background: rgba(8, 13, 25, .75); }
.view-btn { border: 0; background: transparent; color: #8b9bb2; font-size: 12px; padding: 6px 13px; border-radius: 999px; cursor: pointer; transition: all .15s ease; white-space: nowrap; }
.view-btn:hover { color: #dbe4f0; }
.view-btn.active { background: linear-gradient(180deg, rgba(231, 194, 125, .22), rgba(231, 194, 125, .1)); color: #f0d9aa; box-shadow: inset 0 1px 0 rgba(255, 255, 255, .08); }
.view-btn:focus-visible { outline: 2px solid #e7c27d; outline-offset: 2px; }
.bloodline-panel {
  border: 1px solid var(--line); border-radius: 20px; padding: 16px 14px 18px;
  background:
    radial-gradient(820px 320px at 50% 0%, rgba(99, 102, 241, .08), transparent 70%),
    linear-gradient(180deg, rgba(15, 22, 38, .74), rgba(9, 13, 24, .84));
  box-shadow: 0 26px 70px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .035);
}
.bloodline-scroll { overflow-x: auto; padding: 2px 4px 8px; scrollbar-color: rgba(148, 163, 184, .25) transparent; }
.bloodline-scroll::-webkit-scrollbar { height: 8px; }
.bloodline-scroll::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, .22); border-radius: 8px; }
.bloodline-scroll::-webkit-scrollbar-track { background: transparent; }
.bl-stage { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 10px; min-width: 1320px; align-items: start; }
.bl-col { border: 1px solid var(--line); border-radius: 14px; background: linear-gradient(180deg, var(--fill), rgba(10, 15, 28, .55)); padding: 11px 10px 10px; min-width: 0; }
.bl-col-head { display: flex; align-items: center; gap: 7px; padding: 2px 2px 10px; font-size: 12.5px; font-weight: 700; color: var(--accent); letter-spacing: .3px; }
.bl-col-head .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--accent); box-shadow: 0 0 8px var(--glow); flex: 0 0 auto; }
.bl-col-name { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.bl-col-count { font-family: var(--mono); font-size: 10px; color: #7f90a8; font-weight: 600; flex: 0 0 auto; }
.bl-col-list { display: flex; flex-direction: column; gap: 6px; }
.bcard {
  display: flex; align-items: center; gap: 7px; width: 100%; text-align: left;
  padding: 9px 9px 9px 10px; border-radius: 10px; border: 1px solid var(--line);
  background: linear-gradient(160deg, rgba(13, 19, 34, .72), rgba(9, 13, 24, .65));
  cursor: pointer; transition: transform .15s ease, border-color .15s ease, box-shadow .15s ease, background .15s ease;
}
.bcard:hover, .bcard:focus-visible { border-color: var(--accent); background: linear-gradient(160deg, var(--fill), rgba(13, 19, 34, .85)); box-shadow: 0 0 18px -8px var(--glow); transform: translateX(2px); outline: none; }
.bcard:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.bcard.hit { border-color: var(--accent); box-shadow: 0 0 18px -8px var(--glow); }
.bcard-num { font-family: var(--mono); font-size: 9.5px; font-weight: 600; color: var(--accent); width: 22px; flex: 0 0 auto; }
.bcard-name { flex: 1; min-width: 0; font-size: 13px; font-weight: 700; color: var(--accent); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; letter-spacing: .2px; }
.bcard-el { font-family: var(--mono); font-size: 9px; color: #6f819a; flex: 0 0 auto; width: 15px; text-align: center; }
.bcard-el.none { visibility: hidden; }
.bcard-danger { font-size: 9px; font-weight: 600; letter-spacing: .3px; flex: 0 0 auto; }

/* footer */
.site-footer { margin-top: 36px; padding-top: 18px; border-top: 1px solid var(--line); display: flex; justify-content: space-between; gap: 16px 28px; flex-wrap: wrap; color: #62738b; font-size: 11px; line-height: 1.9; }
.site-footer b { color: #8a9ab0; font-weight: 500; }
.footer-note { max-width: 840px; }

/* modal */
body.locked { overflow: hidden; }
.modal-backdrop { position: fixed; inset: 0; z-index: 100; display: flex; justify-content: center; align-items: flex-start; overflow-y: auto; padding: clamp(16px, 5vh, 56px) 16px 40px; background: rgba(2, 4, 10, .74); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); opacity: 0; transition: opacity .18s ease; }
.modal-backdrop[hidden] { display: none; }
.modal-backdrop.open { opacity: 1; }
.modal-panel {
  position: relative; width: min(760px, 100%); border-radius: 20px; border: 1px solid var(--line);
  background: linear-gradient(180deg, #111a2e 0%, #0a1020 100%);
  box-shadow: 0 40px 100px -20px rgba(0, 0, 0, .9), inset 0 1px 0 rgba(255, 255, 255, .05);
  padding: 30px 32px 32px; overflow: hidden;
  transform: translateY(14px) scale(.985); opacity: 0; transition: transform .2s ease, opacity .2s ease;
}
.modal-backdrop.open .modal-panel { transform: none; opacity: 1; }
.modal-panel::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3px; background: linear-gradient(90deg, var(--accent), transparent 72%); opacity: .92; }
.modal-close { position: absolute; top: 16px; right: 16px; width: 34px; height: 34px; border-radius: 50%; border: 1px solid rgba(148, 163, 184, .2); background: rgba(10, 15, 27, .6); color: #9fb0c6; font-size: 20px; line-height: 1; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all .15s; z-index: 2; }
.modal-close:hover { color: #fff; border-color: var(--accent); background: var(--fill); }
.m-head { display: flex; gap: 18px; align-items: center; padding-right: 38px; }
.m-serial { flex: 0 0 auto; width: 66px; height: 70px; border-radius: 14px; border: 1px solid var(--line); background: linear-gradient(160deg, var(--fill), rgba(8, 12, 24, .8)); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; box-shadow: inset 0 1px 0 rgba(255, 255, 255, .06); }
.m-serial-num { font-family: var(--mono); font-size: 22px; font-weight: 800; color: var(--accent); line-height: 1; }
.m-serial.small .m-serial-num { font-size: 15px; letter-spacing: 0; }
.m-serial-sub { font-family: var(--mono); font-size: 9px; letter-spacing: 1px; color: #7f8fa6; }
.m-kicker { font-family: var(--mono); font-size: 10px; letter-spacing: 2px; color: var(--accent); margin-bottom: 8px; opacity: .92; }
.m-title { margin: 0; font-size: 29px; line-height: 1.15; font-weight: 800; letter-spacing: 1.5px; color: #f8fafc; overflow-wrap: anywhere; }
.m-title.cheat-title { font-family: var(--mono); font-size: 24px; letter-spacing: 0; }
.m-alias { margin-top: 8px; font-size: 12px; color: var(--accent); opacity: .9; letter-spacing: .3px; line-height: 1.6; }
.m-badges { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 18px; }
.m-badge { display: inline-flex; align-items: center; gap: 6px; height: 28px; padding: 0 11px; border-radius: 999px; border: 1px solid var(--line); background: var(--fill); color: var(--accent); font-size: 11.5px; letter-spacing: .3px; white-space: nowrap; }
.m-badge .dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.m-badge.neutral { --accent: #9fb0c6; --fill: rgba(148, 163, 184, .08); --line: rgba(148, 163, 184, .22); }
.m-badge.danger-annihilate { --accent: #ff8686; --fill: rgba(239, 68, 68, .15); --line: rgba(248, 113, 113, .48); }
.m-badge.danger-high { --accent: #ffab7a; --fill: rgba(249, 115, 22, .12); --line: rgba(251, 146, 60, .4); }
.m-badge.danger-mid { --accent: #f0cc7c; --fill: rgba(234, 179, 8, .1); --line: rgba(234, 179, 8, .34); }
.m-badge.danger-low { --accent: #8fe0ac; --fill: rgba(34, 197, 94, .1); --line: rgba(74, 222, 128, .32); }
.m-badge.danger-none { --accent: #a9b7c9; }
.m-badge.danger-unknown { --accent: #8d9db3; }
.m-element { margin-top: 15px; display: flex; align-items: center; gap: 10px; padding: 10px 13px; border-radius: 11px; border: 1px dashed rgba(148, 163, 184, .18); background: rgba(6, 10, 20, .45); font-size: 11.5px; color: #8fa0b6; line-height: 1.6; }
.m-element b { color: #dfe7f1; font-weight: 600; }
.m-element .el-tag { font-family: var(--mono); font-size: 11px; color: var(--accent); border: 1px solid var(--line); background: var(--fill); border-radius: 6px; padding: 2px 7px; font-weight: 700; flex: 0 0 auto; }
.m-facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 8px; margin-top: 15px; }
.m-fact { padding: 10px 12px; border-radius: 11px; border: 1px solid rgba(148, 163, 184, .12); background: rgba(10, 16, 29, .55); min-width: 0; }
.m-fact .k { display: block; font-size: 10px; letter-spacing: 1.4px; color: #6f819a; margin-bottom: 4px; }
.m-fact .v { font-size: 12.5px; line-height: 1.65; color: #d7e0ec; overflow-wrap: anywhere; }
.m-body { margin-top: 20px; }
.m-body p { margin: 0 0 12px; font-size: 13.8px; line-height: 1.95; color: #b9c6d8; text-align: justify; overflow-wrap: anywhere; }
.m-body p:last-child { margin-bottom: 0; }
.m-fallback { color: #8090a6 !important; }
.m-related { margin-top: 15px; padding: 12px 14px; border-radius: 12px; background: rgba(231, 194, 125, .06); border: 1px solid rgba(231, 194, 125, .16); }
.m-related h3 { margin: 0 0 6px; font-size: 11px; letter-spacing: 1.5px; color: #d9c092; font-weight: 600; }
.m-related p { margin: 0 0 8px; font-size: 12.5px; line-height: 1.85; color: #aebdd0; overflow-wrap: anywhere; }
.m-related p:last-child { margin-bottom: 0; }
.m-quote { margin: 20px 0 0; padding: 14px 16px 13px; border-left: 3px solid var(--accent); border-radius: 0 12px 12px 0; background: linear-gradient(90deg, var(--fill), rgba(10, 16, 29, 0)); }
.m-quote p { margin: 0; font-size: 14.5px; line-height: 1.9; color: #e3ebf5; font-weight: 500; letter-spacing: .3px; overflow-wrap: anywhere; }
.m-quote cite { display: block; margin-top: 7px; font-style: normal; font-size: 11.5px; color: #8b9bb2; text-align: right; letter-spacing: .4px; }
.m-quote cite::before { content: "—— "; }
.m-note { margin-top: 14px; font-size: 11px; line-height: 1.75; color: #6f8098; }

@media (max-width: 980px) {
  .special-grid { grid-template-columns: 1fr; }
}
@media (max-width: 720px) {
  .page { padding: 0 14px 40px; }
  .hero { padding: 24px 0 20px; gap: 18px; }
  .seal { width: 48px; height: 48px; border-radius: 10px; }
  .seal span { font-size: 17px; letter-spacing: 2px; }
  .hero-main { gap: 14px; }
  .hero-title { letter-spacing: 3px; }
  .hero-tagline { font-size: 12.5px; }
  .stat { min-width: 80px; padding: 9px 12px; }
  .stat b { font-size: 16px; }
  .controls { padding: 12px 12px 13px; }
  .status { margin-left: 0; width: 100%; }
  .view-controls { width: 100%; justify-content: space-between; }
  .table-panel { padding: 12px 8px 14px; border-radius: 16px; }
  .section-title { font-size: 16px; }
  .modal-panel { padding: 24px 18px 24px; border-radius: 16px; }
  .m-head { gap: 12px; padding-right: 30px; }
  .m-serial { width: 56px; height: 62px; }
  .m-title { font-size: 23px; }
  .m-title.cheat-title { font-size: 19px; }
  .m-body p { font-size: 13px; text-align: left; }
  .uw-grid { grid-template-columns: 1fr; }
}
@media (prefers-reduced-motion: reduce) {
  * { transition-duration: .01ms !important; animation-duration: .01ms !important; scroll-behavior: auto !important; }
}
"""


JS = r"""
(function () {
  const DATA = window.__WS_DATA__;
  const entries = DATA.entries;
  const cheats = DATA.cheats;
  const allItems = entries.concat(cheats);
  const itemMap = new Map(allItems.map(e => [e.id, e]));
  const domById = new Map();
  document.querySelectorAll('[data-id]').forEach(el => {
    const id = el.dataset.id;
    if (!domById.has(id)) domById.set(id, []);
    domById.get(id).push(el);
  });

  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));

  const backdrop = document.getElementById('modal-backdrop');
  const panel = document.getElementById('modal-panel');
  const modalBody = document.getElementById('modal-content');
  const closeBtn = document.getElementById('modal-close');
  let lastFocus = null;
  let closeTimer = null;

  function colorClass(e) {
    if (e.kind === '作弊码') return 'bl-cheat';
    if (e.kind === '血源刻印') return 'bl-relic';
    return 'bl-' + (e.blood || 'unknown');
  }

  function serialParts(e) {
    if (e.kind === '作弊码') {
      const n = (e.id || 'c0').replace(/\D/g, '') || '1';
      return { main: '#' + n, sub: 'CODE', small: false };
    }
    if (e.z) {
      const sym = e.element ? e.element.sym : '—';
      return { main: e.z < 100 ? String(e.z).padStart(2, '0') : String(e.z), sub: sym, small: false };
    }
    const main = (e.serial_raw || '').replace(/（.*?）/g, '').replace(/\(.*?\)/g, '') || '—';
    let sub = '未编号';
    if (e.kind === '血源刻印') sub = '刻印';
    else if (/^\d+\+/.test(main)) sub = '衍生';
    const small = /[^\x00-\x7F]/.test(main) || main.length > 3;
    return { main, sub, small };
  }

  function kickerText(e) {
    if (e.kind === '作弊码') {
      const n = (e.id || 'c0').replace(/\D/g, '') || '1';
      return '路明非特有作弊码 · CHEAT CODE ' + String(n).padStart(2, '0');
    }
    return e.kind + ' · 序列号 ' + (e.serial_raw || '未编号');
  }

  function renderModal(e) {
    panel.className = 'modal-panel ' + colorClass(e);
    const sp = serialParts(e);
    let h = '';

    h += '<div class="m-head">';
    h += '<div class="m-serial' + (sp.small ? ' small' : '') + '">' +
         '<span class="m-serial-num">' + esc(sp.main) + '</span>' +
         '<span class="m-serial-sub">' + esc(sp.sub) + '</span></div>';
    h += '<div class="m-titles"><div class="m-kicker">' + esc(kickerText(e)) + '</div>';
    h += '<h2 class="m-title' + (e.kind === '作弊码' ? ' cheat-title' : '') + '" id="modal-title">' + esc(e.name) + '</h2>';
    if (e.alias) h += '<div class="m-alias">' + esc(e.alias) + '</div>';
    h += '</div></div>';

    let badges = '';
    if (e.kind === '作弊码') {
      badges += '<span class="m-badge"><i class="dot"></i>路明非特有作弊码</span>';
      badges += '<span class="m-badge neutral">非言灵 · 特殊权限</span>';
    } else {
      const inf = e.blood_inferred ? '（据原文推断）' : '';
      badges += '<span class="m-badge"><i class="dot"></i>血系 · ' + esc(e.blood_label) + esc(inf) + '</span>';
      if (e.danger) badges += '<span class="m-badge danger-' + esc(e.danger_class) + '"><i class="dot"></i>危险程度 · ' + esc(e.danger) + '</span>';
      if (e.kind === '血源刻印') badges += '<span class="m-badge neutral">血源刻印 · 并非言灵</span>';
      if (e.kind === '特殊') badges += '<span class="m-badge neutral">特殊条目</span>';
      if (e.tag) badges += '<span class="m-badge"><i class="dot"></i>' + esc(e.tag) + '</span>';
    }
    h += '<div class="m-badges">' + badges + '</div>';

    if (e.element) {
      const el = e.element;
      if (el.future) {
        h += '<div class="m-element"><span class="el-tag">' + esc(String(e.z || '—')) + '</span>' +
             '<span>对应元素：<b>尚未发现</b> · 第 8 周期 · 第 3 族（预测位置）</span></div>';
      } else {
        let pos = '';
        if (el.fblock) pos = '第 ' + el.period + ' 周期 · ' + (el.period === 6 ? '镧系' : '锕系');
        else pos = '第 ' + el.period + ' 周期 · 第 ' + el.group + ' 族';
        h += '<div class="m-element"><span class="el-tag">' + esc(el.sym) + '</span>' +
             '<span>对应元素：<b>' + esc(el.zh + ' ' + el.en) + '</b> · ' + esc(pos) + '</span></div>';
      }
    }

    const facts = [];
    if (e.finder) facts.push(['发现及命名者', e.finder]);
    if (e.users) facts.push(['使用者', e.users]);
    const paddedZ = e.z ? String(e.z).padStart(2, '0') : '';
    if (e.serial_raw && e.serial_raw !== String(e.z) && e.serial_raw !== paddedZ) {
      facts.push(['序列号原文', e.serial_raw]);
    }
    if (e.serial_note) facts.push(['序列号说明', e.serial_note]);
    if (e.blood_inferred) facts.push(['血系判定依据', e.blood_inferred]);
    if (e.kind === '作弊码') facts.push(['条目性质', '路明非特有的“作弊码”，名称多取自《星际争霸》秘籍']);
    if (facts.length) {
      h += '<div class="m-facts">';
      for (const [k, v] of facts) {
        h += '<div class="m-fact"><span class="k">' + esc(k) + '</span><span class="v">' + esc(v) + '</span></div>';
      }
      h += '</div>';
    }

    h += '<div class="m-body">';
    if (e.content && e.content.length) {
      for (const p of e.content) h += '<p>' + esc(p) + '</p>';
    } else {
      h += '<p class="m-fallback">原文在此处仅余残页，未记载该言灵的具体效果。</p>';
    }
    h += '</div>';

    if (e.related && e.related.length) {
      h += '<div class="m-related"><h3>相关事件</h3>';
      for (const p of e.related) h += '<p>' + esc(p) + '</p>';
      h += '</div>';
    }
    if (e.quote) {
      h += '<blockquote class="m-quote"><p>' + esc(e.quote) + '</p>' +
           (e.quote_by ? '<cite>' + esc(e.quote_by) + '</cite>' : '') + '</blockquote>';
    }
    if (e.kind !== '作弊码' && !e.z && !(e.grid)) {
      let note = '该条目在原文中没有可定位的确定序列号，收录于主表之外。';
      h += '<p class="m-note">' + esc(note) + '</p>';
    }
    modalBody.innerHTML = h;
  }

  function openModal(id) {
    const e = itemMap.get(id);
    if (!e) return;
    lastFocus = document.activeElement;
    if (closeTimer) { clearTimeout(closeTimer); closeTimer = null; }
    renderModal(e);
    backdrop.hidden = false;
    document.body.classList.add('locked');
    backdrop.scrollTop = 0;
    requestAnimationFrame(() => backdrop.classList.add('open'));
    closeBtn.focus({ preventScroll: true });
  }

  function closeModal() {
    if (backdrop.hidden) return;
    backdrop.classList.remove('open');
    document.body.classList.remove('locked');
    if (lastFocus && typeof lastFocus.focus === 'function') {
      lastFocus.focus({ preventScroll: true });
    }
    closeTimer = setTimeout(() => { backdrop.hidden = true; closeTimer = null; }, 200);
  }

  document.addEventListener('click', ev => {
    const trigger = ev.target.closest('[data-id]');
    if (trigger && itemMap.has(trigger.dataset.id)) {
      ev.preventDefault();
      openModal(trigger.dataset.id);
    }
  });
  closeBtn.addEventListener('click', closeModal);
  backdrop.addEventListener('mousedown', ev => { if (ev.target === backdrop) closeModal(); });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && !backdrop.hidden) closeModal(); });

  const state = { query: '', blood: new Set() };
  const searchInput = document.getElementById('search-input');
  const chips = Array.from(document.querySelectorAll('.chip[data-filter-blood]'));
  const resetBtn = document.getElementById('reset-filters');
  const statusEl = document.getElementById('filter-status');
  const stage = document.querySelector('.table-stage');
  const noResults = document.getElementById('no-results');
  const unnumberedSection = document.getElementById('section-unnumbered');
  const specialSection = document.getElementById('section-special');
  const specialGrid = document.querySelector('.special-grid');
  const cheatWrap = document.getElementById('cheat-wrap');
  const totalAll = allItems.length;
  const numberedCount = entries.filter(e => e.grid).length;

  function matches(e) {
    if (state.blood.size) {
      if (e.kind === '作弊码') return false;
      if (!state.blood.has(e.blood)) return false;
    }
    if (state.query && !(e.search || '').includes(state.query)) return false;
    return true;
  }

  function applyFilters() {
    const active = !!state.query || state.blood.size > 0;
    let matched = 0, mUnn = 0, mRelic = 0, mCheat = 0;
    for (const e of allItems) {
      const nodes = domById.get(e.id) || [];
      if (!nodes.length) continue;
      const ok = matches(e);
      if (ok) {
        matched++;
        if (e.kind === '作弊码') mCheat++;
        else if (e.kind === '血源刻印') mRelic++;
        else if (!e.grid) mUnn++;
      }
      for (const node of nodes) {
        if (node.classList.contains('cell')) {
          node.classList.toggle('dimmed', active && !ok);
          node.classList.toggle('hit', active && ok);
        } else {
          node.style.display = ok ? '' : 'none';
          node.classList.toggle('dimmed', active && !ok);
          node.classList.toggle('hit', active && ok);
        }
      }
    }
    document.querySelectorAll('.bl-col').forEach(col => {
      const cards = Array.from(col.querySelectorAll('.bcard'));
      const anyVisible = cards.some(card => card.style.display !== 'none');
      col.hidden = active && !anyVisible;
    });
    if (stage) stage.classList.toggle('filtering', active);
    if (active) statusEl.innerHTML = '匹配 <b>' + matched + '</b> / ' + totalAll + ' 条';
    else statusEl.innerHTML = '共收录 <b>' + totalAll + '</b> 条 · 有序列号 <b>' + numberedCount + '</b> 条';
    resetBtn.classList.toggle('visible', active);
    noResults.hidden = !(active && matched === 0);
    unnumberedSection.hidden = active && mUnn === 0;
    specialSection.hidden = active && (mRelic + mCheat) === 0;
    cheatWrap.hidden = active && mCheat === 0;
    specialGrid.classList.toggle('no-relic', active && mRelic === 0);
    specialGrid.classList.toggle('no-cheats', active && mCheat === 0);
  }

  searchInput.addEventListener('input', () => {
    state.query = searchInput.value.trim().toLowerCase();
    applyFilters();
  });
  chips.forEach(chip => {
    chip.addEventListener('click', () => {
      const b = chip.dataset.filterBlood;
      if (state.blood.has(b)) state.blood.delete(b); else state.blood.add(b);
      chip.setAttribute('aria-pressed', state.blood.has(b) ? 'true' : 'false');
      applyFilters();
    });
  });
  resetBtn.addEventListener('click', () => {
    state.query = '';
    state.blood.clear();
    searchInput.value = '';
    chips.forEach(c => c.setAttribute('aria-pressed', 'false'));
    applyFilters();
    searchInput.focus();
  });

  const viewButtons = Array.from(document.querySelectorAll('.view-btn'));
  const viewPeriodic = document.getElementById('view-periodic');
  const viewBloodline = document.getElementById('view-bloodline');
  viewButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const isPeriodic = btn.dataset.view === 'periodic';
      viewPeriodic.hidden = !isPeriodic;
      viewBloodline.hidden = isPeriodic;
      viewButtons.forEach(b => {
        const on = b === btn;
        b.classList.toggle('active', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    });
  });

  applyFilters();
})();
"""


def build_html(data: dict) -> str:
    entries, cheats = data["entries"], data["cheats"]
    numbered = [e for e in entries if e["grid"]]
    unnumbered = [
        e for e in entries if not e["grid"] and e["kind"] != "血源刻印"
    ]
    special = [e for e in entries if e["kind"] == "血源刻印"]
    total_all = len(entries) + len(cheats)
    blood_counts = {
        k: sum(1 for e in entries if e["blood"] == k) for k in BLOOD_ORDER
    }
    chip_labels = [BLOOD_LONG[k] for k in BLOOD_ORDER]
    chips_html = "".join(
        f'<button class="chip bl-{k}" type="button" data-filter-blood="{k}" aria-pressed="false">'
        f'<span class="dot"></span>{label}<span class="chip-count">{blood_counts[k]}</span></button>'
        for k, label in zip(BLOOD_ORDER, chip_labels)
    )

    main_grid = render_main_grid(data)
    bloodline_view = render_bloodline_view(data)
    uw_cards = "".join(render_uw_card(e) for e in unnumbered)
    special_cards = "".join(render_special_card(e) for e in special)
    cheat_items = "".join(
        render_cheat_item(i, c) for i, c in enumerate(cheats, 1)
    )

    body = f"""
<main class="page">
  <header class="hero">
    <div class="hero-main">
      <div class="seal" aria-hidden="true"><span>言灵</span></div>
      <div>
        <p class="eyebrow">DRAGON RAJA · WORDS OF POWER</p>
        <h1 class="hero-title">言灵周期表</h1>
        <p class="hero-tagline">以元素周期律为骨架，收录《龙族》系列的<b>言灵</b>、<b>血源刻印</b>与<b>路明非作弊码</b>。序列号即原子序数，血系源流即色彩分类；点击任意条目展开原文记载。</p>
      </div>
    </div>
    <div class="stats" aria-label="收录统计">
      <div class="stat"><b>{total_all}</b><span>收录条目</span></div>
      <div class="stat"><b>{len(numbered)}</b><span>有序列号</span></div>
      <div class="stat"><b>121</b><span>最高序列号</span></div>
      <div class="stat"><b>7</b><span>血系分类</span></div>
    </div>
  </header>

  <section class="controls" aria-label="搜索与图例筛选">
    <div class="controls-row">
      <label class="search">
        <span class="sr-only">搜索言灵、使用者或命名者</span>
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg>
        <input id="search-input" type="search" autocomplete="off" spellcheck="false" placeholder="搜索言灵 / 使用者 / 命名者 / 描述…">
      </label>
      <div class="status" id="filter-status" role="status" aria-live="polite"></div>
      <button class="reset-btn" id="reset-filters" type="button">清除筛选</button>
    </div>
    <div class="legend" aria-label="血系源流图例">
      <span class="legend-label">血系源流</span>
      {chips_html}
    </div>
  </section>
  <div class="no-results" id="no-results" hidden>没有找到匹配的言灵，试试其他关键词，或点击「清除筛选」。</div>

  <section id="section-main" aria-labelledby="title-main">
    <div class="section-head">
      <h2 class="section-title" id="title-main">主表 · 序列言灵<em>THE GRID</em></h2>
      <div class="view-controls">
        <span class="section-hint">点击言灵格查看详情</span>
        <div class="view-switch" role="group" aria-label="主表视图切换">
          <button class="view-btn active" type="button" data-view="periodic" aria-pressed="true">周期表</button>
          <button class="view-btn" type="button" data-view="bloodline" aria-pressed="false">按血系</button>
        </div>
      </div>
    </div>
    <div id="view-periodic"><div class="table-panel">{main_grid}</div></div>
    <div id="view-bloodline" hidden><div class="bloodline-panel">{bloodline_view}</div></div>
  </section>

  <section id="section-unnumbered" aria-labelledby="title-unnumbered">
    <div class="section-head">
      <h2 class="section-title" id="title-unnumbered">未编号 · 未知与衍生<em>UNNUMBERED</em></h2>
      <span class="section-hint">序列号未知 / 不明 / 衍生 / 原创条目 · 共 {len(unnumbered)} 条 · 点击查看详情</span>
    </div>
    <div class="uw-grid">{uw_cards}</div>
  </section>

  <section id="section-special" aria-labelledby="title-special">
    <div class="section-head">
      <h2 class="section-title" id="title-special">特殊条目<em>RELICS &amp; CHEAT CODES</em></h2>
      <span class="section-hint">血源刻印与路明非作弊码不计入血系统计 · 点击查看详情</span>
    </div>
    <div class="special-grid">
      {special_cards}
      <div class="cheat-wrap" id="cheat-wrap">
        <div class="cheat-head"><span>路明非特有作弊码</span><b>{len(cheats)} ENTRIES</b></div>
        {cheat_items}
      </div>
    </div>
  </section>

  <footer class="site-footer">
    <div class="footer-note">整理说明：原文中无序列号、未知效果与原创的条目收录于主表下方；<br />未注明血系的条目归入「未知」，部分血系依据原文描述或使用者推断，并在详情中标注。</div>
    <div>言灵周期表 · 单文件 HTML<br>《龙族》设定版权归原作者及权利方所有</div>
  </footer>
</main>

<div class="modal-backdrop" id="modal-backdrop" hidden>
  <article class="modal-panel" id="modal-panel" role="dialog" aria-modal="true" aria-labelledby="modal-title">
    <button class="modal-close" id="modal-close" type="button" aria-label="关闭详情">×</button>
    <div id="modal-content"></div>
  </article>
</div>
"""

    payload = {
        "entries": entries,
        "cheats": cheats,
    }
    json_data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace(
        "</", "<\\/"
    )
    return (
        "<!DOCTYPE html>\n"
        '<html lang="zh-CN">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="theme-color" content="#070a11">\n'
        '<meta name="description" content="以元素周期表为骨架整理的《龙族》言灵周期表，收录言灵、血源刻印与路明非作弊码。">\n'
        "<title>言灵周期表 · 龙族</title>\n"
        f"<style>{CSS}</style>\n"
        "</head>\n<body>\n"
        f"{body}\n"
        f"<script>window.__WS_DATA__ = {json_data};</script>\n"
        f"<script>{JS}</script>\n"
        "</body>\n</html>\n"
    )


def main() -> None:
    data = finalize(parse_source())
    doc = build_html(data)
    OUT.write_text(doc, encoding="utf-8")

    entries, cheats = data["entries"], data["cheats"]
    total = len(entries) + len(cheats)
    print(f"wrote {OUT.name} ({len(doc):,} bytes)")
    print(
        f"entries: {len(entries)} (grid {sum(1 for e in entries if e['grid'])}, "
        f"unnumbered {sum(1 for e in entries if not e['grid'] and e['kind'] != '血源刻印')}, "
        f"relic {sum(1 for e in entries if e['kind'] == '血源刻印')}), cheats: {len(cheats)}, total {total}"
    )
    for e in entries:
        if e["name"] == "因陀罗之怒":
            print("  check 116:", e["grid"], e["z"], e["serial_raw"])


if __name__ == "__main__":
    main()
