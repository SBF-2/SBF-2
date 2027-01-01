"""Generate cohesive dual-theme editorial SVG assets from profile.json."""
import json
from html import escape
from pathlib import Path
from theme import MONO, SANS, SERIF, THEMES, section_header_elements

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
    f".body-sm{{font-family:{SANS};font-size:12.5px}}"
    f".email-mono{{font-family:{MONO};font-size:12.5px;font-weight:600}}"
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


def approx_pill_width(label, mono=False):
    width = 0.0
    for ch in label:
        if ord(ch) > 127:
            width += 11.2
        elif mono:
            width += 6.3
        else:
            width += 6.6
    return max(38, round(width + 20))


def wrap_svg(width, height, label, body_lines):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">\n'
        f"<style>{BASE_CSS}</style>\n"
        + "\n".join(body_lines)
        + "\n</svg>\n"
    )


def render_hero(hero, theme):
    w = 900
    bio_lines = hero["bio"]
    bio_start_y = 136
    bio_pitch = 23
    divider_y = bio_start_y + len(bio_lines) * bio_pitch + 4
    footer_y = divider_y + 27
    card_h = footer_y + 24
    # Include 8px transparent bottom breathing room so the attached contact strip has a 12px bento gap
    h = card_h + 10

    tc, _ = theme["accents"]["terracotta"]
    tl, _ = theme["accents"]["teal"]
    oc, _ = theme["accents"]["ochre"]

    pill_svg = []
    px = w - 24
    for tag in reversed(hero["tags"]):
        fg, bg = theme["accents"][tag["accent"]]
        mono = tag.get("mono", False)
        pw = approx_pill_width(tag["label"], mono=mono)
        cls = "pill-mono" if mono else "pill"
        px -= pw
        pill_svg.append(f'<rect x="{px}" y="20" width="{pw}" height="22" rx="11" fill="{bg}"/>')
        pill_svg.append(
            f'<text x="{px + pw / 2:.1f}" y="34.5" text-anchor="middle" class="{cls}" fill="{fg}">{escape(tag["label"])}</text>'
        )
        px -= 7

    bio_svg = [
        f'<text x="24" y="{bio_start_y + idx * bio_pitch}" class="body" fill="{theme["body"]}">{escape(line)}</text>'
        for idx, line in enumerate(bio_lines)
    ]

    cy_motif = round(card_h * 0.56)
    lines = [
        "<defs>",
        f'<clipPath id="hero-clip"><rect x="1" y="1" width="{w - 2}" height="{card_h}" rx="14"/></clipPath>',
        "</defs>",
        f'<rect x="1" y="1" width="{w - 2}" height="{card_h}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        '<g clip-path="url(#hero-clip)" fill="none" stroke-linecap="round">',
        f'<circle cx="842" cy="{cy_motif}" r="112" stroke="{tc}" stroke-width="1.2" stroke-dasharray="3 5" opacity="0.20"/>',
        f'<path d="M 842 {cy_motif - 86} A 86 86 0 0 1 928 {cy_motif}" stroke="{tc}" stroke-width="10" opacity="0.16"/>',
        f'<path d="M 756 {cy_motif} A 86 86 0 0 1 842 {cy_motif - 86}" stroke="{tl}" stroke-width="10" opacity="0.14"/>',
        f'<path d="M 842 {cy_motif + 86} A 86 86 0 0 1 756 {cy_motif}" stroke="{oc}" stroke-width="10" opacity="0.14"/>',
        f'<circle cx="842" cy="{cy_motif}" r="54" stroke="{theme["ring_guide"]}" stroke-width="1" opacity="0.26"/>',
        "</g>",
        f'<rect x="24" y="1" width="54" height="3" rx="1.5" fill="{tc}"/>',
        f'<circle cx="28" cy="31" r="3.5" fill="{tc}"/>',
        f'<text x="39" y="34.5" class="kicker" fill="{theme["ink"]}">{escape(hero["kicker"])}</text>',
        f'<text x="122" y="34.5" class="kicker-sub" fill="{theme["muted"]}">· {escape(hero["kicker_sub"])}</text>',
        *pill_svg,
        f'<text x="24" y="79" class="hero-title" fill="{theme["ink"]}">{escape(hero["title"])}</text>',
        f'<text x="24" y="111" class="body-strong" fill="{theme["ink"]}">{escape(hero["greeting"])}</text>',
        *bio_svg,
        f'<line x1="24" y1="{divider_y}" x2="{w - 24}" y2="{divider_y}" stroke="{theme["divider"]}" stroke-width="1"/>',
        f'<rect x="24" y="{footer_y - 14}" width="60" height="21" rx="10.5" fill="{theme["pill_bg"]}"/>',
        f'<text x="54" y="{footer_y}" text-anchor="middle" class="pill" fill="{theme["pill_fg"]}">求学经历</text>',
        f'<text x="96" y="{footer_y + 0.5}" class="edu-main" fill="{theme["ink"]}">{escape(hero["education_zh"])}</text>',
        f'<text x="181" y="{footer_y + 0.5}" class="edu-en" fill="{theme["muted"]}">·  {escape(hero["education_en"])}</text>',
        f'<text x="{w - 24}" y="{footer_y}" text-anchor="end" class="repo-mono" fill="{theme["subtle"]}">{escape(hero["handle"])}</text>',
    ]
    return wrap_svg(w, h, hero["title"], lines)


def render_contact_text(hero, theme):
    # 65% of 900 = 585px; right 7px transparent gutter pairs with email card's left 7px -> 14px exact gap.
    w, h = 585, 48
    lines = [
        f'<rect x="1" y="1" width="577" height="46" rx="12" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        f'<text x="22" y="28.5" class="body-sm" fill="{theme["body"]}">{escape(hero["contact_prefix"])}</text>',
        f'<text x="558" y="28" text-anchor="end" class="meta" fill="{theme["subtle"]}">→</text>',
    ]
    return wrap_svg(w, h, "联系方式说明", lines)


def render_contact_email(hero, theme):
    # 35% of 900 = 315px; left 7px transparent gutter -> flush right edge at x=899.
    w, h = 315, 48
    tc, tc_wash = theme["accents"]["terracotta"]
    lines = [
        f'<rect x="7" y="1" width="307" height="46" rx="12" fill="{tc_wash}" stroke="{theme["email_border"]}" stroke-width="1"/>',
        f'<circle cx="27" cy="24" r="3.5" fill="{tc}"/>',
        f'<text x="40" y="28.5" class="email-mono" fill="{tc}">{escape(hero["email"])}</text>',
        f'<text x="296" y="28" text-anchor="end" class="pill" fill="{tc}">发邮件 ↗</text>',
    ]
    return wrap_svg(w, h, f"发送邮件至 {hero['email']}", lines)


def render_blog(blog, theme):
    w, h = 900, 186
    tc, tc_wash = theme["accents"]["terracotta"]
    card_y, card_h = 34, 150

    topic_svg = []
    tx = 28
    for topic in blog["topics"]:
        fg, bg = theme["accents"][topic["accent"]]
        tw = approx_pill_width(topic["label"]) + 10
        topic_svg.append(f'<rect x="{tx}" y="{card_y + 114}" width="{tw}" height="21" rx="10.5" fill="{bg}"/>')
        topic_svg.append(f'<circle cx="{tx + 12}" cy="{card_y + 124.5}" r="2.8" fill="{fg}"/>')
        topic_svg.append(
            f'<text x="{tx + 20}" y="{card_y + 128}" class="pill" fill="{fg}">{escape(topic["label"])}</text>'
        )
        tx += tw + 8

    intro_svg = [
        f'<text x="28" y="{card_y + 68 + i * 21}" class="body-sm" fill="{theme["body"]}">{escape(line)}</text>'
        for i, line in enumerate(blog["lines"])
    ]

    lines = [
        "<defs>",
        f'<clipPath id="blog-clip"><rect x="1" y="{card_y}" width="{w - 2}" height="{card_h}" rx="14"/></clipPath>',
        "</defs>",
        *section_header_elements("01", "✍️ 个人博客", "BLOG", blog["domain"], "terracotta", theme, width=w, right_accent=True),
        f'<rect x="1" y="{card_y}" width="{w - 2}" height="{card_h}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        f'<rect x="1" y="{card_y}" width="5" height="{card_h}" fill="{tc}" clip-path="url(#blog-clip)"/>',
        f'<text x="28" y="{card_y + 38}" class="blog-title" fill="{theme["ink"]}">{escape(blog["title"])}</text>',
        f'<rect x="134" y="{card_y + 21}" width="84" height="20" rx="10" fill="{tc_wash}"/>',
        f'<text x="176" y="{card_y + 34.5}" text-anchor="middle" class="pill" fill="{tc}">{escape(blog["badge"])}</text>',
        f'<rect x="{w - 134}" y="{card_y + 19}" width="110" height="28" rx="14" fill="{tc}"/>',
        f'<text x="{w - 79}" y="{card_y + 37}" text-anchor="middle" class="cta" fill="{theme["cta_text"]}">{escape(blog["cta"])}</text>',
        *intro_svg,
        f'<line x1="28" y1="{card_y + 104}" x2="{w - 24}" y2="{card_y + 104}" stroke="{theme["divider"]}" stroke-width="1"/>',
        *topic_svg,
        f'<text x="{w - 24}" y="{card_y + 128}" text-anchor="end" class="meta" fill="{theme["subtle"]}">{escape(blog["hint"])}</text>',
    ]
    return wrap_svg(w, h, "01 个人博客 SF's Blog", lines)


def render_publications(publications, theme):
    w = 900
    tl, tl_wash = theme["accents"]["teal"]
    card_y = 34
    if not publications:
        card_h = 66
        h = card_y + card_h + 2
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

    row_h = 56
    card_h = 24 + len(publications) * row_h
    h = card_y + card_h + 2
    rows_svg = []
    for idx, pub in enumerate(publications):
        ry = card_y + 28 + idx * row_h
        if idx > 0:
            rows_svg.append(
                f'<line x1="24" y1="{ry - 16}" x2="{w - 24}" y2="{ry - 16}" stroke="{theme["divider"]}" stroke-width="1"/>'
            )
        rows_svg.extend([
            f'<rect x="24" y="{ry - 10}" width="44" height="20" rx="10" fill="{tl_wash}"/>',
            f'<text x="46" y="{ry + 3.5}" text-anchor="middle" class="pill-mono" fill="{tl}">{escape(str(pub.get("year", "")))}</text>',
            f'<text x="80" y="{ry + 4}" class="body-strong" fill="{theme["ink"]}">{escape(pub.get("title", ""))}</text>',
            f'<text x="80" y="{ry + 24}" class="meta" fill="{theme["muted"]}">{escape(pub.get("meta", ""))}</text>',
        ])
    lines = [
        *section_header_elements("02", "论文", "PUBLICATIONS", f"{len(publications)} 篇论文", "teal", theme, width=w),
        f'<rect x="1" y="{card_y}" width="{w - 2}" height="{card_h}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        *rows_svg,
    ]
    return wrap_svg(w, h, "02 论文 Publications", lines)


def render_section_bar(num, title_zh, title_en, right_text, accent_key, theme):
    w, h = 900, 32
    lines = section_header_elements(num, title_zh, title_en, right_text, accent_key, theme, width=w)
    return wrap_svg(w, h, f"{num} {title_zh}", lines)


def render_project_card(proj, theme):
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


def generate_all(config_path="profile.json", out_dir="assets"):
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(exist_ok=True)
    for theme_name, theme in THEMES.items():
        files = {
            f"hero-{theme_name}.svg": render_hero(cfg["hero"], theme),
            f"hero-contact-text-{theme_name}.svg": render_contact_text(cfg["hero"], theme),
            f"hero-contact-email-{theme_name}.svg": render_contact_email(cfg["hero"], theme),
            f"blog-{theme_name}.svg": render_blog(cfg["blog"], theme),
            f"publications-{theme_name}.svg": render_publications(cfg["publications"], theme),
            f"sec-projects-{theme_name}.svg": render_section_bar(
                "03", "项目", "PROJECTS", f"{len(cfg['projects'])} 个公开项目 · 点击卡片查看仓库", "ochre", theme
            ),
            f"sec-bookmarks-{theme_name}.svg": render_section_bar(
                "05", "关注的仓库", "BOOKMARKS", "精选自我的 GitHub Stars", "sage", theme
            ),
        }
        for proj in cfg["projects"]:
            files[f"project-{proj['slug']}-{theme_name}.svg"] = render_project_card(proj, theme)
        for bm in cfg["bookmarks"]:
            files[f"bookmark-{bm['slug']}-{theme_name}.svg"] = render_bookmark_card(bm, theme)
        for item in cfg["footer"]:
            files[f"footer-{item['slug']}-{theme_name}.svg"] = render_footer_pill(item, theme)

        for filename, content in files.items():
            (out / filename).write_text(content, encoding="utf-8")


if __name__ == "__main__":
    generate_all()
