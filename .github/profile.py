"""Generate cohesive dual-theme editorial SVG assets for the SBF-2 GitHub profile."""
from html import escape
from pathlib import Path
from theme import MONO, SANS, SERIF, THEMES, section_header_elements

PROJECTS = [
    {
        "slug": "prmv2",
        "side": "left",
        "row": 0,
        "name": "PRMv2",
        "repo": "SBF-2/PRMv2",
        "tag": "Python",
        "accent": "terracotta",
        "desc": "PRM 第二版研究代码，使用 Python 实现。",
    },
    {
        "slug": "self-exp",
        "side": "right",
        "row": 0,
        "name": "Self_Exp",
        "repo": "SBF-2/Self_Exp",
        "tag": "Python",
        "accent": "teal",
        "desc": "个人研究与算法探索项目，使用 Python。",
    },
    {
        "slug": "code-gen",
        "side": "left",
        "row": 1,
        "name": "code-generation",
        "repo": "SBF-2/code-generation",
        "tag": "GPT API",
        "accent": "ochre",
        "desc": "使用 GPT API 生成代码的学习实践，附可执行程序。",
    },
    {
        "slug": "blog",
        "side": "right",
        "row": 1,
        "name": "个人博客",
        "repo": "SBF-2/SBF-2.github.io",
        "tag": "Jekyll",
        "accent": "indigo",
        "desc": "基于 Jekyll 的研究博客，记录技术、金融学习与生活。",
    },
]

BOOKMARKS = [
    {
        "slug": "minari",
        "side": "left",
        "row": 0,
        "name": "Minari",
        "owner": "Farama-Foundation",
        "tag": "Offline RL",
        "accent": "sage",
        "desc": "离线强化学习标准数据集库",
    },
    {
        "slug": "d4rl",
        "side": "right",
        "row": 0,
        "name": "D4RL",
        "owner": "Farama-Foundation",
        "tag": "Benchmark",
        "accent": "teal",
        "desc": "离线强化学习评测基准套件",
    },
    {
        "slug": "ai-scientist",
        "side": "left",
        "row": 1,
        "name": "AI Scientist v2",
        "owner": "SakanaAI",
        "tag": "AutoResearch",
        "accent": "indigo",
        "desc": "自动化科学研究探索框架",
    },
    {
        "slug": "quant-wiki",
        "side": "right",
        "row": 1,
        "name": "Quant Wiki",
        "owner": "LLMQuant",
        "tag": "Quant",
        "accent": "ochre",
        "desc": "量化金融与研究资料整理",
    },
]

FOOTER_LINKS = [
    {"slug": "repos", "label": "全部仓库", "sub": "Repositories", "accent": "terracotta"},
    {"slug": "stars", "label": "星标收藏", "sub": "Stars", "accent": "teal"},
    {"slug": "about", "label": "关于我", "sub": "About", "accent": "ochre"},
]

BASE_CSS = (
    f".kicker{{font-family:{MONO};font-size:10.5px;font-weight:700;letter-spacing:1.1px}}"
    f".kicker-sub{{font-family:{MONO};font-size:10.5px;letter-spacing:0.9px}}"
    f".sec-num{{font-family:{MONO};font-size:11.5px;font-weight:700;letter-spacing:0.5px}}"
    f".sec-title{{font-family:{SANS};font-size:13.5px;font-weight:700}}"
    f".sec-en{{font-family:{MONO};font-size:10.5px;letter-spacing:0.8px}}"
    f".sec-right{{font-family:{SANS};font-size:11px}}"
    f".sec-right-accent{{font-family:{MONO};font-size:11px;font-weight:600}}"
    f".hero-title{{font-family:{SANS};font-size:27px;font-weight:700;letter-spacing:-0.4px}}"
    f".body-strong{{font-family:{SANS};font-size:13.5px;font-weight:700}}"
    f".body{{font-family:{SANS};font-size:13px}}"
    f".email-mono{{font-family:{MONO};font-size:12.5px;font-weight:600}}"
    f".body-sm{{font-family:{SANS};font-size:12.5px}}"
    f".edu-main{{font-family:{SANS};font-size:12.5px;font-weight:600}}"
    f".edu-en{{font-family:{SERIF};font-size:12px;font-style:italic}}"
    f".pill{{font-family:{SANS};font-size:10.5px;font-weight:600}}"
    f".pill-mono{{font-family:{MONO};font-size:10px;font-weight:600}}"
    f".blog-title{{font-family:{SERIF};font-size:21px;font-weight:700}}"
    f".cta{{font-family:{SANS};font-size:11.5px;font-weight:700}}"
    f".card-title{{font-family:{SANS};font-size:15px;font-weight:700}}"
    f".repo-mono{{font-family:{MONO};font-size:10.5px}}"
    f".meta{{font-family:{SANS};font-size:11px}}"
    f".arrow{{font-family:{SANS};font-size:13px;font-weight:600}}"
)


def wrap_svg(width, height, label, body_lines):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">\n'
        f"<style>{BASE_CSS}</style>\n"
        + "\n".join(body_lines)
        + "\n</svg>\n"
    )


def render_hero(theme):
    w, h = 900, 258
    tc, tc_wash = theme["accents"]["terracotta"]
    tl, tl_wash = theme["accents"]["teal"]
    idg, idg_wash = theme["accents"]["indigo"]
    oc, oc_wash = theme["accents"]["ochre"]

    pills = [
        ("Multi-Agent", tc, tc_wash, 86, "pill-mono"),
        ("RL", tl, tl_wash, 38, "pill-mono"),
        ("World Model", idg, idg_wash, 88, "pill-mono"),
        ("金融量化", oc, oc_wash, 66, "pill"),
    ]
    pill_svg = []
    px = w - 24
    for text, fg, bg, pw, cls in reversed(pills):
        px -= pw
        pill_svg.append(f'<rect x="{px}" y="20" width="{pw}" height="22" rx="11" fill="{bg}"/>')
        pill_svg.append(
            f'<text x="{px + pw / 2:.1f}" y="34.5" text-anchor="middle" class="{cls}" fill="{fg}">{escape(text)}</text>'
        )
        px -= 7

    lines = [
        "<defs>",
        f'<clipPath id="hero-clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14"/></clipPath>',
        "</defs>",
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        '<g clip-path="url(#hero-clip)" fill="none" stroke-linecap="round">',
        f'<circle cx="842" cy="144" r="118" stroke="{tc}" stroke-width="1.2" stroke-dasharray="3 5" opacity="0.20"/>',
        f'<path d="M 842 54 A 90 90 0 0 1 932 144" stroke="{tc}" stroke-width="10" opacity="0.16"/>',
        f'<path d="M 752 144 A 90 90 0 0 1 842 54" stroke="{tl}" stroke-width="10" opacity="0.14"/>',
        f'<path d="M 842 234 A 90 90 0 0 1 752 144" stroke="{oc}" stroke-width="10" opacity="0.14"/>',
        f'<circle cx="842" cy="144" r="56" stroke="{theme["ring_guide"]}" stroke-width="1" opacity="0.26"/>',
        "</g>",
        f'<rect x="24" y="1" width="54" height="3" rx="1.5" fill="{tc}"/>',
        f'<circle cx="28" cy="31" r="3.5" fill="{tc}"/>',
        f'<text x="39" y="34.5" class="kicker" fill="{theme["ink"]}">SF / SBF-2</text>',
        f'<text x="122" y="34.5" class="kicker-sub" fill="{theme["muted"]}">· PERSONAL HOMEPAGE</text>',
        *pill_svg,
        f'<text x="24" y="79" class="hero-title" fill="{theme["ink"]}">SF 的主页</text>',
        f'<text x="24" y="111" class="body-strong" fill="{theme["ink"]}">欢迎来到我的主页 👏</text>',
        f'<text x="24" y="136" class="body" fill="{theme["body"]}">我的研究方向主要是多智能体长时序博弈以及博弈环境/对手表征建模 🎰</text>',
        f'<text x="24" y="159" class="body" fill="{theme["body"]}">我坚信，每一个问题都是回到数学上去寻找根源和解答方法 🧮</text>',
        f'<text x="24" y="182" class="body" fill="{theme["body"]}">对我的项目或者研究感兴趣或者有疑问的可以联系 📮：<tspan class="email-mono" fill="{tc}">song_fei_1@163.com</tspan></text>',
        f'<line x1="24" y1="205" x2="{w - 24}" y2="205" stroke="{theme["divider"]}" stroke-width="1"/>',
        f'<rect x="24" y="218" width="60" height="21" rx="10.5" fill="{theme["pill_bg"]}"/>',
        f'<text x="54" y="232" text-anchor="middle" class="pill" fill="{theme["pill_fg"]}">求学经历</text>',
        f'<text x="96" y="232.5" class="edu-main" fill="{theme["ink"]}">上海交通大学</text>',
        f'<text x="181" y="232.5" class="edu-en" fill="{theme["muted"]}">·  Shanghai Jiao Tong University</text>',
        f'<text x="{w - 24}" y="232" text-anchor="end" class="repo-mono" fill="{theme["subtle"]}">github.com/SBF-2</text>',
    ]
    return wrap_svg(w, h, "SF 的主页", lines)


def render_blog(theme):
    w, h = 900, 186
    tc, tc_wash = theme["accents"]["terracotta"]
    tl, tl_wash = theme["accents"]["teal"]
    oc, oc_wash = theme["accents"]["ochre"]

    card_y, card_h = 34, 150
    topics = [
        ("AI 技术", tc, tc_wash, 66),
        ("财政金融", tl, tl_wash, 72),
        ("公司拆解", oc, oc_wash, 72),
    ]
    topic_svg = []
    tx = 28
    for label, fg, bg, tw in topics:
        topic_svg.append(f'<rect x="{tx}" y="{card_y + 114}" width="{tw}" height="21" rx="10.5" fill="{bg}"/>')
        topic_svg.append(f'<circle cx="{tx + 12}" cy="{card_y + 124.5}" r="2.8" fill="{fg}"/>')
        topic_svg.append(
            f'<text x="{tx + 20}" y="{card_y + 128}" class="pill" fill="{fg}">{escape(label)}</text>'
        )
        tx += tw + 8

    lines = [
        "<defs>",
        f'<clipPath id="blog-clip"><rect x="1" y="{card_y}" width="{w - 2}" height="{card_h}" rx="14"/></clipPath>',
        "</defs>",
        *section_header_elements("01", "✍️ 个人博客", "BLOG", "sbf-2.github.io ↗", "terracotta", theme, width=w, right_accent=True),
        f'<rect x="1" y="{card_y}" width="{w - 2}" height="{card_h}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        f'<rect x="1" y="{card_y}" width="5" height="{card_h}" fill="{tc}" clip-path="url(#blog-clip)"/>',
        f'<text x="28" y="{card_y + 38}" class="blog-title" fill="{theme["ink"]}">SF’s Blog</text>',
        f'<rect x="134" y="{card_y + 21}" width="84" height="20" rx="10" fill="{tc_wash}"/>',
        f'<text x="176" y="{card_y + 34.5}" text-anchor="middle" class="pill" fill="{tc}">个人博客主页</text>',
        f'<rect x="{w - 134}" y="{card_y + 19}" width="110" height="28" rx="14" fill="{tc}"/>',
        f'<text x="{w - 79}" y="{card_y + 37}" text-anchor="middle" class="cta" fill="{theme["cta_text"]}">访问博客 ↗</text>',
        f'<text x="28" y="{card_y + 68}" class="body-sm" fill="{theme["body"]}">记录学习、思考与探索，分享政治经济、金融市场、AI 与多智能体算法及技术研究中的理解与收获。</text>',
        f'<text x="28" y="{card_y + 89}" class="body-sm" fill="{theme["body"]}">从具体问题出发，梳理概念与底层机理，在宏观与微观之间切换，将抽象理论逐步落实到实践。</text>',
        f'<line x1="28" y1="{card_y + 104}" x2="{w - 24}" y2="{card_y + 104}" stroke="{theme["divider"]}" stroke-width="1"/>',
        *topic_svg,
        f'<text x="{w - 24}" y="{card_y + 128}" text-anchor="end" class="meta" fill="{theme["subtle"]}">点击卡片直达博客主页</text>',
    ]
    return wrap_svg(w, h, "01 个人博客 SF's Blog", lines)


def render_publications(theme):
    w, h = 900, 102
    tl, tl_wash = theme["accents"]["teal"]
    card_y, card_h = 34, 66
    lines = [
        *section_header_elements("02", "论文", "PUBLICATIONS", "Research Archive", "teal", theme, width=w),
        f'<rect x="1" y="{card_y}" width="{w - 2}" height="{card_h}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        f'<circle cx="29" cy="{card_y + 33}" r="5.5" fill="none" stroke="{tl}" stroke-width="1.8" stroke-dasharray="2 2"/>',
        f'<circle cx="29" cy="{card_y + 33}" r="2" fill="{tl}"/>',
        f'<text x="45" y="{card_y + 37.5}" class="body" font-weight="600" fill="{theme["ink"]}">论文目录整理中</text>',
        f'<text x="150" y="{card_y + 37.5}" class="meta" fill="{theme["muted"]}">·  Selected papers &amp; preprints will be archived here.</text>',
        f'<rect x="{w - 98}" y="{card_y + 22.5}" width="74" height="21" rx="10.5" fill="{tl_wash}"/>',
        f'<text x="{w - 61}" y="{card_y + 36.5}" text-anchor="middle" class="pill-mono" fill="{tl}">IN PROGRESS</text>',
    ]
    return wrap_svg(w, h, "02 论文 Publications", lines)


def render_section_bar(num, title_zh, title_en, right_text, accent_key, theme):
    w, h = 900, 32
    lines = section_header_elements(num, title_zh, title_en, right_text, accent_key, theme, width=w)
    return wrap_svg(w, h, f"{num} {title_zh}", lines)


def render_project_card(proj, theme):
    # Two 450px cards at 50%+50% -> exact 900px width, 14px center gap, x=1..899 flush outer edges.
    # Row 0 includes 9px bottom breathing room so row gap matches the 14px horizontal gutter.
    w = 450
    card_h = 112
    h = card_h + (11 if proj["row"] == 0 else 2)
    cx = 1 if proj["side"] == "left" else 7
    cw = 442
    color, wash = theme["accents"][proj["accent"]]
    tag_w = max(54, len(proj["tag"]) * 7 + 20)

    lines = [
        f'<rect x="{cx}" y="1" width="{cw}" height="{card_h}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        f'<circle cx="{cx + 22}" cy="28" r="4" fill="{color}"/>',
        f'<text x="{cx + 34}" y="33" class="card-title" fill="{theme["ink"]}">{escape(proj["name"])}</text>',
        f'<rect x="{cx + cw - 20 - tag_w}" y="17.5" width="{tag_w}" height="21" rx="10.5" fill="{wash}"/>',
        f'<text x="{cx + cw - 20 - tag_w / 2:.1f}" y="31.5" text-anchor="middle" class="pill-mono" fill="{color}">{escape(proj["tag"])}</text>',
        f'<text x="{cx + 20}" y="61" class="body-sm" fill="{theme["body"]}">{escape(proj["desc"])}</text>',
        f'<line x1="{cx + 20}" y1="78" x2="{cx + cw - 20}" y2="78" stroke="{theme["divider"]}" stroke-width="1"/>',
        f'<text x="{cx + 20}" y="97.5" class="repo-mono" fill="{theme["muted"]}">{escape(proj["repo"])}</text>',
        f'<text x="{cx + cw - 20}" y="97.5" text-anchor="end" class="meta" fill="{color}">查看仓库 ↗</text>',
    ]
    return wrap_svg(w, h, proj["name"], lines)


def render_bookmark_card(bm, theme):
    w = 450
    card_h = 82
    h = card_h + (11 if bm["row"] == 0 else 2)
    cx = 1 if bm["side"] == "left" else 7
    cw = 442
    color, wash = theme["accents"][bm["accent"]]
    tag_w = max(58, len(bm["tag"]) * 6.8 + 18)

    lines = [
        f'<rect x="{cx}" y="1" width="{cw}" height="{card_h}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        f'<circle cx="{cx + 22}" cy="27" r="3.8" fill="{color}"/>',
        f'<text x="{cx + 33}" y="31.5" class="card-title" fill="{theme["ink"]}">{escape(bm["name"])}</text>',
        f'<rect x="{cx + cw - 36 - tag_w:.1f}" y="16.5" width="{tag_w:.1f}" height="20" rx="10" fill="{wash}"/>',
        f'<text x="{cx + cw - 36 - tag_w / 2:.1f}" y="30" text-anchor="middle" class="pill-mono" fill="{color}">{escape(bm["tag"])}</text>',
        f'<text x="{cx + cw - 18}" y="31" text-anchor="end" class="arrow" fill="{theme["muted"]}">↗</text>',
        f'<text x="{cx + 20}" y="61" class="body-sm" fill="{theme["body"]}">{escape(bm["desc"])}</text>',
        f'<text x="{cx + cw - 18}" y="61" text-anchor="end" class="repo-mono" fill="{theme["subtle"]}">{escape(bm["owner"])}</text>',
    ]
    return wrap_svg(w, h, bm["name"], lines)


def render_footer_pill(item, theme):
    w, h = 220, 40
    color, _ = theme["accents"][item["accent"]]
    lines = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        f'<circle cx="19" cy="20" r="3.2" fill="{color}"/>',
        f'<text x="30" y="24" class="edu-main" fill="{theme["ink"]}">{escape(item["label"])}</text>',
        f'<text x="202" y="23.5" text-anchor="end" class="repo-mono" fill="{theme["muted"]}">{escape(item["sub"])} <tspan font-family="{SANS}">↗</tspan></text>',
    ]
    return wrap_svg(w, h, item["label"], lines)


def generate_all(out_dir="assets"):
    out = Path(out_dir)
    out.mkdir(exist_ok=True)
    for theme_name, theme in THEMES.items():
        files = {
            f"hero-{theme_name}.svg": render_hero(theme),
            f"blog-{theme_name}.svg": render_blog(theme),
            f"publications-{theme_name}.svg": render_publications(theme),
            f"sec-projects-{theme_name}.svg": render_section_bar(
                "03", "项目", "PROJECTS", f"{len(PROJECTS)} 个公开项目 · 点击卡片查看仓库", "ochre", theme
            ),
            f"sec-bookmarks-{theme_name}.svg": render_section_bar(
                "05", "关注的仓库", "BOOKMARKS", "精选自我的 GitHub Stars", "sage", theme
            ),
        }
        for proj in PROJECTS:
            files[f"project-{proj['slug']}-{theme_name}.svg"] = render_project_card(proj, theme)
        for bm in BOOKMARKS:
            files[f"bookmark-{bm['slug']}-{theme_name}.svg"] = render_bookmark_card(bm, theme)
        for item in FOOTER_LINKS:
            files[f"footer-{item['slug']}-{theme_name}.svg"] = render_footer_pill(item, theme)

        for filename, content in files.items():
            (out / filename).write_text(content, encoding="utf-8")


if __name__ == "__main__":
    generate_all()
