#!/usr/bin/env python3
"""Generate a standalone periodic-table SVG (118 elements)."""

from html import escape
from pathlib import Path

# (Z, symbol, 中文名, English name, category, group, period)
ELEMENTS = [
    (1, "H", "氢", "Hydrogen", "nonmetal", 1, 1),
    (2, "He", "氦", "Helium", "noble", 18, 1),
    (3, "Li", "锂", "Lithium", "alkali", 1, 2),
    (4, "Be", "铍", "Beryllium", "alkaline", 2, 2),
    (5, "B", "硼", "Boron", "metalloid", 13, 2),
    (6, "C", "碳", "Carbon", "nonmetal", 14, 2),
    (7, "N", "氮", "Nitrogen", "nonmetal", 15, 2),
    (8, "O", "氧", "Oxygen", "nonmetal", 16, 2),
    (9, "F", "氟", "Fluorine", "halogen", 17, 2),
    (10, "Ne", "氖", "Neon", "noble", 18, 2),
    (11, "Na", "钠", "Sodium", "alkali", 1, 3),
    (12, "Mg", "镁", "Magnesium", "alkaline", 2, 3),
    (13, "Al", "铝", "Aluminum", "post", 13, 3),
    (14, "Si", "硅", "Silicon", "metalloid", 14, 3),
    (15, "P", "磷", "Phosphorus", "nonmetal", 15, 3),
    (16, "S", "硫", "Sulfur", "nonmetal", 16, 3),
    (17, "Cl", "氯", "Chlorine", "halogen", 17, 3),
    (18, "Ar", "氩", "Argon", "noble", 18, 3),
    (19, "K", "钾", "Potassium", "alkali", 1, 4),
    (20, "Ca", "钙", "Calcium", "alkaline", 2, 4),
    (21, "Sc", "钪", "Scandium", "transition", 3, 4),
    (22, "Ti", "钛", "Titanium", "transition", 4, 4),
    (23, "V", "钒", "Vanadium", "transition", 5, 4),
    (24, "Cr", "铬", "Chromium", "transition", 6, 4),
    (25, "Mn", "锰", "Manganese", "transition", 7, 4),
    (26, "Fe", "铁", "Iron", "transition", 8, 4),
    (27, "Co", "钴", "Cobalt", "transition", 9, 4),
    (28, "Ni", "镍", "Nickel", "transition", 10, 4),
    (29, "Cu", "铜", "Copper", "transition", 11, 4),
    (30, "Zn", "锌", "Zinc", "transition", 12, 4),
    (31, "Ga", "镓", "Gallium", "post", 13, 4),
    (32, "Ge", "锗", "Germanium", "metalloid", 14, 4),
    (33, "As", "砷", "Arsenic", "metalloid", 15, 4),
    (34, "Se", "硒", "Selenium", "nonmetal", 16, 4),
    (35, "Br", "溴", "Bromine", "halogen", 17, 4),
    (36, "Kr", "氪", "Krypton", "noble", 18, 4),
    (37, "Rb", "铷", "Rubidium", "alkali", 1, 5),
    (38, "Sr", "锶", "Strontium", "alkaline", 2, 5),
    (39, "Y", "钇", "Yttrium", "transition", 3, 5),
    (40, "Zr", "锆", "Zirconium", "transition", 4, 5),
    (41, "Nb", "铌", "Niobium", "transition", 5, 5),
    (42, "Mo", "钼", "Molybdenum", "transition", 6, 5),
    (43, "Tc", "锝", "Technetium", "transition", 7, 5),
    (44, "Ru", "钌", "Ruthenium", "transition", 8, 5),
    (45, "Rh", "铑", "Rhodium", "transition", 9, 5),
    (46, "Pd", "钯", "Palladium", "transition", 10, 5),
    (47, "Ag", "银", "Silver", "transition", 11, 5),
    (48, "Cd", "镉", "Cadmium", "transition", 12, 5),
    (49, "In", "铟", "Indium", "post", 13, 5),
    (50, "Sn", "锡", "Tin", "post", 14, 5),
    (51, "Sb", "锑", "Antimony", "metalloid", 15, 5),
    (52, "Te", "碲", "Tellurium", "metalloid", 16, 5),
    (53, "I", "碘", "Iodine", "halogen", 17, 5),
    (54, "Xe", "氙", "Xenon", "noble", 18, 5),
    (55, "Cs", "铯", "Cesium", "alkali", 1, 6),
    (56, "Ba", "钡", "Barium", "alkaline", 2, 6),
    (57, "La", "镧", "Lanthanum", "lanthanide", 0, 6),
    (58, "Ce", "铈", "Cerium", "lanthanide", 0, 6),
    (59, "Pr", "镨", "Praseodymium", "lanthanide", 0, 6),
    (60, "Nd", "钕", "Neodymium", "lanthanide", 0, 6),
    (61, "Pm", "钷", "Promethium", "lanthanide", 0, 6),
    (62, "Sm", "钐", "Samarium", "lanthanide", 0, 6),
    (63, "Eu", "铕", "Europium", "lanthanide", 0, 6),
    (64, "Gd", "钆", "Gadolinium", "lanthanide", 0, 6),
    (65, "Tb", "铽", "Terbium", "lanthanide", 0, 6),
    (66, "Dy", "镝", "Dysprosium", "lanthanide", 0, 6),
    (67, "Ho", "钬", "Holmium", "lanthanide", 0, 6),
    (68, "Er", "铒", "Erbium", "lanthanide", 0, 6),
    (69, "Tm", "铥", "Thulium", "lanthanide", 0, 6),
    (70, "Yb", "镱", "Ytterbium", "lanthanide", 0, 6),
    (71, "Lu", "镥", "Lutetium", "lanthanide", 0, 6),
    (72, "Hf", "铪", "Hafnium", "transition", 4, 6),
    (73, "Ta", "钽", "Tantalum", "transition", 5, 6),
    (74, "W", "钨", "Tungsten", "transition", 6, 6),
    (75, "Re", "铼", "Rhenium", "transition", 7, 6),
    (76, "Os", "锇", "Osmium", "transition", 8, 6),
    (77, "Ir", "铱", "Iridium", "transition", 9, 6),
    (78, "Pt", "铂", "Platinum", "transition", 10, 6),
    (79, "Au", "金", "Gold", "transition", 11, 6),
    (80, "Hg", "汞", "Mercury", "transition", 12, 6),
    (81, "Tl", "铊", "Thallium", "post", 13, 6),
    (82, "Pb", "铅", "Lead", "post", 14, 6),
    (83, "Bi", "铋", "Bismuth", "post", 15, 6),
    (84, "Po", "钋", "Polonium", "metalloid", 16, 6),
    (85, "At", "砹", "Astatine", "halogen", 17, 6),
    (86, "Rn", "氡", "Radon", "noble", 18, 6),
    (87, "Fr", "钫", "Francium", "alkali", 1, 7),
    (88, "Ra", "镭", "Radium", "alkaline", 2, 7),
    (89, "Ac", "锕", "Actinium", "actinide", 0, 7),
    (90, "Th", "钍", "Thorium", "actinide", 0, 7),
    (91, "Pa", "镤", "Protactinium", "actinide", 0, 7),
    (92, "U", "铀", "Uranium", "actinide", 0, 7),
    (93, "Np", "镎", "Neptunium", "actinide", 0, 7),
    (94, "Pu", "钚", "Plutonium", "actinide", 0, 7),
    (95, "Am", "镅", "Americium", "actinide", 0, 7),
    (96, "Cm", "锔", "Curium", "actinide", 0, 7),
    (97, "Bk", "锫", "Berkelium", "actinide", 0, 7),
    (98, "Cf", "锎", "Californium", "actinide", 0, 7),
    (99, "Es", "锿", "Einsteinium", "actinide", 0, 7),
    (100, "Fm", "镄", "Fermium", "actinide", 0, 7),
    (101, "Md", "钔", "Mendelevium", "actinide", 0, 7),
    (102, "No", "锘", "Nobelium", "actinide", 0, 7),
    (103, "Lr", "铹", "Lawrencium", "actinide", 0, 7),
    (104, "Rf", "𬬻", "Rutherfordium", "transition", 4, 7),
    (105, "Db", "𬭊", "Dubnium", "transition", 5, 7),
    (106, "Sg", "𬭳", "Seaborgium", "transition", 6, 7),
    (107, "Bh", "𬭛", "Bohrium", "transition", 7, 7),
    (108, "Hs", "𬭶", "Hassium", "transition", 8, 7),
    (109, "Mt", "鿏", "Meitnerium", "transition", 9, 7),
    (110, "Ds", "𫟼", "Darmstadtium", "transition", 10, 7),
    (111, "Rg", "𬬭", "Roentgenium", "transition", 11, 7),
    (112, "Cn", "鿔", "Copernicium", "transition", 12, 7),
    (113, "Nh", "鿭", "Nihonium", "post", 13, 7),
    (114, "Fl", "𫓧", "Flerovium", "post", 14, 7),
    (115, "Mc", "镆", "Moscovium", "post", 15, 7),
    (116, "Lv", "𫟷", "Livermorium", "post", 16, 7),
    (117, "Ts", "鿬", "Tennessine", "halogen", 17, 7),
    (118, "Og", "鿫", "Oganesson", "noble", 18, 7),
]

# key: (accent, fill, 中文类别, English category, gradient color)
CATEGORIES = {
    "alkali": ("#3b6ea5", "#e8f0f8", "碱金属", "Alkali metals", "#4e79a7"),
    "alkaline": ("#c2710c", "#fdf1e3", "碱土金属", "Alkaline earth", "#f28e2b"),
    "transition": ("#c0392b", "#fbeaea", "过渡金属", "Transition metals", "#e15759"),
    "post": ("#22867a", "#e6f4f2", "后过渡金属", "Post-transition", "#76b7b2"),
    "metalloid": ("#4d8b31", "#ecf4e7", "类金属", "Metalloids", "#59a14f"),
    "nonmetal": ("#a67c0b", "#fbf5df", "非金属", "Reactive nonmetals", "#edc948"),
    "halogen": ("#7d4fa3", "#f2ecf8", "卤素", "Halogens", "#b07aa1"),
    "noble": ("#d6457a", "#fceaf1", "稀有气体", "Noble gases", "#ff9da7"),
    "lanthanide": ("#8a5a3c", "#f5ede8", "镧系", "Lanthanides", "#9c755f"),
    "actinide": ("#5b6672", "#eceff2", "锕系", "Actinides", "#8d99a6"),
}

# ---- layout -------------------------------------------------------------
W, H = 70, 80
GAP = 4
PITCH_X = W + GAP
PITCH_Y = H + 6
LEFT = 64
TOP = 140
RIGHT_MARGIN = 48
GRID_W = 18 * PITCH_X - GAP
WIDTH = LEFT + GRID_W + RIGHT_MARGIN

ROW7_BOTTOM = TOP + 7 * PITCH_Y - 6
FBLOCK_Y = ROW7_BOTTOM + 26
FBLOCK_BOTTOM = FBLOCK_Y + 2 * PITCH_Y - 6
LEGEND_Y = FBLOCK_BOTTOM + 44
HEIGHT = LEGEND_Y + 128

FONT_ZH = (
    "'PingFang SC','Hiragino Sans GB','Microsoft YaHei',"
    "'Noto Sans CJK SC','Source Han Sans SC',sans-serif"
)


def x_of_group(group: int) -> float:
    return LEFT + (group - 1) * PITCH_X


def y_of_period(period: int) -> float:
    return TOP + (period - 1) * PITCH_Y


def y_of_row(row: int) -> float:
    return TOP + row * PITCH_Y


def cell_svg(z, sym, zh, en, cat, gx, gy, title):
    accent, fill = CATEGORIES[cat][:2]
    cx = gx + W / 2
    return f"""
    <g class="cell" id="el-{z}" data-z="{z}" data-category="{cat}">
      <title>{title}</title>
      <rect class="box" x="{gx}" y="{gy}" width="{W}" height="{H}" rx="9" fill="{fill}" stroke="{accent}" stroke-opacity="0.38" stroke-width="1.2"/>
      <text class="num" x="{gx + 10}" y="{gy + 20}">{z}</text>
      <text class="sym" x="{cx}" y="{gy + 47}" fill="{accent}">{escape(sym)}</text>
      <text class="zh" x="{cx}" y="{gy + 63.5}">{escape(zh)}</text>
      <text class="en" x="{cx}" y="{gy + 74.5}">{escape(en)}</text>
    </g>"""


def build() -> str:
    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="pt-title pt-desc">'
    )
    out.append('<title id="pt-title">元素周期表</title>')
    out.append(
        '<desc id="pt-desc">包含 118 种元素的元素周期表，按周期（行）和族（列）排列，'
        "并以颜色区分元素类别。</desc>"
    )

    # defs
    stops = "".join(
        f'<stop offset="{i / (len(CATEGORIES) - 1):.3f}" stop-color="{c[4]}"/>'
        for i, c in enumerate(CATEGORIES.values())
    )
    out.append(
        f"""
  <defs>
    <linearGradient id="rainbow" x1="0" y1="0" x2="1" y2="0">{stops}</linearGradient>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="1" stop-color="#f6f8fb"/>
    </linearGradient>
  </defs>

  <style><![CDATA[
    text {{ font-family: {FONT_ZH}; }}
    .title {{ font-size: 34px; font-weight: 800; fill: #1e293b; letter-spacing: 1px; }}
    .subtitle {{ font-size: 11.5px; font-weight: 600; fill: #64748b; letter-spacing: 2.6px; }}
    .meta {{ font-size: 13px; font-weight: 600; fill: #334155; }}
    .meta2 {{ font-size: 11px; fill: #94a3b8; letter-spacing: 0.5px; }}
    .axis {{ font-size: 11px; font-weight: 600; fill: #94a3b8; }}
    .num {{ font-size: 12px; font-weight: 700; }}
    .sym {{ font-size: 24px; font-weight: 800; text-anchor: middle;
            font-family: 'Helvetica Neue', Helvetica, Arial, {FONT_ZH}; }}
    .zh {{ font-size: 11px; font-weight: 500; fill: #1f2937; text-anchor: middle; }}
    .en {{ font-size: 7.4px; font-weight: 500; fill: #7b8794; text-anchor: middle;
           letter-spacing: 0.15px;
           font-family: 'Helvetica Neue', Helvetica, Arial, {FONT_ZH}; }}
    .cell .box {{ transition: stroke-width .12s ease, stroke-opacity .12s ease; }}
    .cell:hover .box {{ stroke-width: 2.4; stroke-opacity: 0.95; }}
    .spacer-t {{ font-size: 12px; font-weight: 700; text-anchor: middle; }}
    .spacer-s {{ font-size: 9px; fill: #94a3b8; text-anchor: middle; }}
    .fb-label {{ font-size: 10px; font-weight: 700; text-anchor: end; }}
    .legend-title {{ font-size: 12px; font-weight: 700; fill: #475569; letter-spacing: 1px; }}
    .legend-zh {{ font-size: 12px; font-weight: 500; fill: #334155; }}
    .legend-en {{ font-size: 9px; fill: #94a3b8; }}
    .note {{ font-size: 10px; fill: #94a3b8; }}
    .chip {{ stroke-width: 1.2; }}
  ]]></style>

  <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#bg)"/>
"""
    )

    # header
    out.append(
        f"""
  <g id="header">
    <rect x="{LEFT}" y="38" width="58" height="6" rx="3" fill="url(#rainbow)"/>
    <text class="title" x="{LEFT}" y="84">元素周期表</text>
    <text class="subtitle" x="{LEFT + 1}" y="106">PERIODIC TABLE OF THE ELEMENTS</text>
    <text class="meta" x="{WIDTH - RIGHT_MARGIN}" y="76" text-anchor="end">118 种元素</text>
    <text class="meta2" x="{WIDTH - RIGHT_MARGIN}" y="97" text-anchor="end">7 周期 · 18 族 · 原子序数 1–118</text>
  </g>
"""
    )

    # group numbers
    out.append('  <g id="group-numbers" class="axis">')
    for g in range(1, 19):
        out.append(
            f'    <text x="{x_of_group(g) + W / 2}" y="{TOP - 16}" text-anchor="middle">{g}</text>'
        )
    out.append("  </g>")

    # period numbers
    out.append('  <g id="period-numbers" class="axis">')
    for p in range(1, 8):
        out.append(
            f'    <text x="{LEFT - 22}" y="{y_of_period(p) + H / 2 + 4}" text-anchor="end">{p}</text>'
        )
    out.append("  </g>")

    # spacer cells in the main grid
    for p, rng, cat, label in (
        (6, "57–71", "lanthanide", "镧系"),
        (7, "89–103", "actinide", "锕系"),
    ):
        gx, gy = x_of_group(3), y_of_period(p)
        accent = CATEGORIES[cat][0]
        cx = gx + W / 2
        out.append(
            f'  <g class="spacer"><rect x="{gx}" y="{gy}" width="{W}" height="{H}" rx="9" '
            f'fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2" stroke-dasharray="4 3"/>'
            f'<text class="spacer-t" x="{cx}" y="{gy + 39}" fill="{accent}">{rng}</text>'
            f'<text class="spacer-s" x="{cx}" y="{gy + 55}">{label}</text></g>'
        )

    # f-block labels
    f_la = y_of_row(7) + 26
    f_ac = y_of_row(8) + 26
    out.append(
        f'  <text class="fb-label" x="{LEFT - 22}" y="{f_la}" fill="{CATEGORIES["lanthanide"][0]}">镧系</text>'
    )
    out.append(
        f'  <text class="fb-label" x="{LEFT - 22}" y="{f_ac}" fill="{CATEGORIES["actinide"][0]}">锕系</text>'
    )

    # element cells
    out.append('  <g id="elements">')
    for z, sym, zh, en, cat, group, period in ELEMENTS:
        if group == 0:  # f-block
            idx = z - (57 if cat == "lanthanide" else 89)
            gx = x_of_group(3 + idx)
            gy = y_of_row(7 if cat == "lanthanide" else 8)
        else:
            gx = x_of_group(group)
            gy = y_of_period(period)
        cat_zh = CATEGORIES[cat][2]
        title = f"{z} · {sym} · {zh} · {en} — {cat_zh}"
        out.append(cell_svg(z, sym, zh, en, cat, gx, gy, title))
    out.append("  </g>")

    # legend
    order = [
        "alkali", "alkaline", "transition", "post", "metalloid",
        "nonmetal", "halogen", "noble", "lanthanide", "actinide",
    ]
    item_w = GRID_W / 5
    out.append(
        f'  <g id="legend">\n'
        f'    <text class="legend-title" x="{LEFT}" y="{LEGEND_Y}">图例 LEGEND</text>'
    )
    for i, key in enumerate(order):
        accent, fill, zh, en, _ = CATEGORIES[key]
        col, row = i % 5, i // 5
        ix = LEFT + col * item_w
        iy = LEGEND_Y + 24 + row * 30
        out.append(
            f'    <g class="legend-item" data-category="{key}">'
            f'<rect class="chip" x="{ix}" y="{iy}" width="16" height="16" rx="4.5" fill="{fill}" stroke="{accent}" stroke-opacity="0.55"/>'
            f'<text class="legend-zh" x="{ix + 24}" y="{iy + 12.5}">{zh}'
            f'<tspan class="legend-en" dx="6">{escape(en)}</tspan></text></g>'
        )
    out.append("  </g>")

    # footer
    out.append(
        f'  <text class="note" x="{LEFT}" y="{HEIGHT - 26}">'
        "注：元素分类采用常见教学分类，部分元素（如 Po、At）的归类存在不同说法；英文名称以 IUPAC 为准。"
        "</text>"
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    svg = build()
    out_path = Path(__file__).with_name("periodic-table.svg")
    out_path.write_text(svg, encoding="utf-8")
    print(f"wrote {out_path} ({len(svg):,} bytes, {len(ELEMENTS)} elements)")
