"""Render dual-theme GitHub activity donut charts from GraphQL JSON on stdin."""
import json
import math
import sys
from collections import Counter
from datetime import date, timedelta
from html import escape
from pathlib import Path

OWNER = "SBF-2"
WEEKDAYS_ZH = ("一", "二", "三", "四", "五", "六", "日")
MAX_SLICES = 5

THEMES = {
    "light": {
        "card_bg": "#fbfaf8",
        "card_border": "#e4e0d8",
        "divider": "#ece8e0",
        "ink": "#202427",
        "muted": "#6c7278",
        "subtle": "#94999f",
        "pill_bg": "#f2efe9",
        "pill_fg": "#5f5a52",
        "track": "#ebe7df",
        "ring_guide": "#d7d2c8",
        "bar_track": "#ebe7df",
        "accent": "#c85a3a",
        "slice_text": "#ffffff",
        "palette": [
            "#c85a3a",  # terracotta vermilion
            "#2f6f7e",  # academic teal
            "#c9842c",  # warm ochre
            "#52649b",  # slate indigo
            "#548562",  # botanical sage
            "#995c78",  # muted plum
        ],
        "other": "#8f8981",
    },
    "dark": {
        "card_bg": "#161b22",
        "card_border": "#30363d",
        "divider": "#262c35",
        "ink": "#e6edf3",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "pill_bg": "#21262d",
        "pill_fg": "#adbac7",
        "track": "#242a33",
        "ring_guide": "#333a44",
        "bar_track": "#242a33",
        "accent": "#e07353",
        "slice_text": "#ffffff",
        "palette": [
            "#e07353",  # luminous terracotta
            "#469db0",  # bright academic teal
            "#cf943a",  # warm amber
            "#748ac7",  # soft indigo
            "#67a378",  # fresh sage
            "#b57693",  # soft mauve
        ],
        "other": "#7d8590",
    },
}


def fmt_pct(value, total):
    if not total or not value:
        return "0%"
    ratio = value / total
    if ratio < 0.005:
        return "<1%"
    return f"{round(ratio * 100)}%"


def truncate(text, limit=16):
    return text if len(text) <= limit else text[: limit - 1] + "…"


def prepare_slices(entries, other_label):
    """Return active slices sorted descending, capped to MAX_SLICES with an Other bucket."""
    active = [(key, label, value) for key, label, value in entries if value > 0]
    active.sort(key=lambda item: (-item[2], item[0]))
    if len(active) <= MAX_SLICES:
        return [(key, label, value, False) for key, label, value in active]
    head = [(key, label, value, False) for key, label, value in active[: MAX_SLICES - 1]]
    tail = active[MAX_SLICES - 1 :]
    tail_total = sum(v for _, _, v in tail)
    head.append(("__other__", other_label.format(n=len(tail)), tail_total, True))
    return head


def donut_path(cx, cy, r_out, r_in, a0, a1):
    large = int((a1 - a0) > math.pi)
    x0_out, y0_out = cx + r_out * math.cos(a0), cy + r_out * math.sin(a0)
    x1_out, y1_out = cx + r_out * math.cos(a1), cy + r_out * math.sin(a1)
    x1_in, y1_in = cx + r_in * math.cos(a1), cy + r_in * math.sin(a1)
    x0_in, y0_in = cx + r_in * math.cos(a0), cy + r_in * math.sin(a0)
    return (
        f"M{x0_out:.2f} {y0_out:.2f} "
        f"A{r_out} {r_out} 0 {large} 1 {x1_out:.2f} {y1_out:.2f} "
        f"L{x1_in:.2f} {y1_in:.2f} "
        f"A{r_in} {r_in} 0 {large} 0 {x0_in:.2f} {y0_in:.2f} Z"
    )


def render_card(ox, oy, spec, theme):
    w, h = 290, 368
    cx, cy = ox + w / 2, oy + 140
    r_out, r_in = 70, 40
    r_mid = (r_out + r_in) / 2
    thick = r_out - r_in

    slices = spec["slices"]
    total = sum(v for _, _, v, _ in slices)
    unit = spec["unit"]

    color_map = {}
    colored_slices = []
    palette = theme["palette"]
    p_idx = 0
    for key, label, value, is_other in slices:
        if is_other:
            color = theme["other"]
        else:
            color = palette[p_idx % len(palette)]
            p_idx += 1
        color_map[key] = color
        colored_slices.append((key, label, value, color, is_other))

    parts = [
        f'<g aria-label="{escape(spec["title"])}">',
        f'<rect x="{ox}" y="{oy}" width="{w}" height="{h}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}" stroke-width="1"/>',
        # Card header
        f'<text x="{ox + 20}" y="{oy + 29}" class="title" fill="{theme["ink"]}">{escape(spec["title"])}</text>',
        f'<rect x="{ox + w - 20 - spec["badge_w"]}" y="{oy + 14}" width="{spec["badge_w"]}" height="20" rx="10" fill="{theme["pill_bg"]}"/>',
        f'<text x="{ox + w - 20 - spec["badge_w"] / 2:.1f}" y="{oy + 27.5}" text-anchor="middle" class="pill" fill="{theme["pill_fg"]}">{escape(spec["badge"])}</text>',
        f'<text x="{ox + 20}" y="{oy + 47}" class="sub" fill="{theme["muted"]}">{escape(spec["subtitle"])}</text>',
        f'<line x1="{ox + 20}" y1="{oy + 59}" x2="{ox + w - 20}" y2="{oy + 59}" stroke="{theme["divider"]}" stroke-width="1"/>',
        # Decorative outer hairline guide + base track
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_out + 5}" fill="none" stroke="{theme["ring_guide"]}" stroke-width="1" stroke-dasharray="2 3"/>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_mid:.1f}" fill="none" stroke="{theme["track"]}" stroke-width="{thick}"/>',
    ]

    if total > 0:
        angle = -math.pi / 2
        boundaries = []
        pct_labels = []
        for key, label, value, color, _ in colored_slices:
            ratio = value / total
            sweep = ratio * math.tau
            tip = f"{escape(label)} · {value} {escape(unit)} · {ratio:.1%}"
            if len(colored_slices) == 1:
                parts.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_mid:.1f}" fill="none" stroke="{color}" stroke-width="{thick}">'
                    f"<title>{tip}</title></circle>"
                )
            else:
                d = donut_path(cx, cy, r_out, r_in, angle, angle + sweep)
                parts.append(f'<path d="{d}" fill="{color}"><title>{tip}</title></path>')
                boundaries.append(angle)
            if ratio >= 0.13:
                mid_a = angle + sweep / 2
                lx = cx + r_mid * math.cos(mid_a)
                ly = cy + r_mid * math.sin(mid_a) + 3.5
                pct_labels.append(
                    f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" class="slice-pct" fill="{theme["slice_text"]}">{fmt_pct(value, total)}</text>'
                )
            angle += sweep

        # Crisp parallel slice cuts drawn cleanly on top
        if len(boundaries) > 1:
            for b_angle in boundaries:
                x1 = cx + (r_in - 1) * math.cos(b_angle)
                y1 = cy + (r_in - 1) * math.sin(b_angle)
                x2 = cx + (r_out + 1) * math.cos(b_angle)
                y2 = cy + (r_out + 1) * math.sin(b_angle)
                parts.append(
                    f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{theme["card_bg"]}" stroke-width="2.2"/>'
                )
        parts.extend(pct_labels)

        # Center KPI readout
        num_size = 26 if total < 1000 else 21
        parts.append(
            f'<text x="{cx:.1f}" y="{cy + 5:.1f}" text-anchor="middle" class="kpi" font-size="{num_size}" fill="{theme["ink"]}">{total}</text>'
        )
        parts.append(
            f'<text x="{cx:.1f}" y="{cy + 21:.1f}" text-anchor="middle" class="kpi-unit" fill="{theme["muted"]}">{escape(unit)}</text>'
        )
    else:
        parts.append(
            f'<text x="{cx:.1f}" y="{cy + 4:.1f}" text-anchor="middle" class="kpi" font-size="24" fill="{theme["subtle"]}">0</text>'
        )
        parts.append(
            f'<text x="{cx:.1f}" y="{cy + 20:.1f}" text-anchor="middle" class="kpi-unit" fill="{theme["subtle"]}">暂无记录</text>'
        )

    # Legend rows (up to MAX_SLICES rows, cleanly spaced)
    legend_top = oy + 231
    row_pitch = 19.5
    bar_x = ox + 148
    bar_w = 50
    if colored_slices:
        for i, (key, label, value, color, _) in enumerate(colored_slices):
            ry = legend_top + i * row_pitch
            ratio = value / total if total else 0
            fill_w = max(4.0, bar_w * ratio)
            disp_label = truncate(label, 16)
            parts.extend([
                f'<rect x="{ox + 20}" y="{ry - 8.2:.1f}" width="8" height="8" rx="2.4" fill="{color}"/>',
                f'<text x="{ox + 34}" y="{ry:.1f}" class="row-label" fill="{theme["ink"]}">{escape(disp_label)}</text>',
                f'<rect x="{bar_x}" y="{ry - 6.3:.1f}" width="{bar_w}" height="4.5" rx="2.25" fill="{theme["bar_track"]}"/>',
                f'<rect x="{bar_x}" y="{ry - 6.3:.1f}" width="{fill_w:.1f}" height="4.5" rx="2.25" fill="{color}"/>',
                f'<text x="{ox + 232}" y="{ry:.1f}" text-anchor="end" class="row-val" fill="{theme["ink"]}">{value}</text>',
                f'<text x="{ox + w - 20}" y="{ry:.1f}" text-anchor="end" class="row-pct" fill="{theme["muted"]}">{fmt_pct(value, total)}</text>',
            ])
    else:
        parts.append(
            f'<text x="{cx:.1f}" y="{oy + 272}" text-anchor="middle" class="sub" fill="{theme["subtle"]}">该时段内暂无公开贡献记录</text>'
        )

    # Bottom rhythm strip / scope footer
    foot_y = oy + 322
    parts.append(
        f'<line x1="{ox + 20}" y1="{foot_y}" x2="{ox + w - 20}" y2="{foot_y}" stroke="{theme["divider"]}" stroke-width="1"/>'
    )
    footer = spec["footer"]
    if footer["kind"] == "strip":
        items = footer["items"]  # list of (key, short_label, value)
        n = len(items)
        inner_w = w - 40
        gap = 5 if n > 8 else 7
        cell_w = (inner_w - gap * (n - 1)) / n
        for idx, (k, short_lbl, val) in enumerate(items):
            bx = ox + 20 + idx * (cell_w + gap)
            if val > 0:
                c = color_map.get(k, theme["other"])
                lbl_fill = theme["ink"]
                lbl_cls = "strip-lbl-on"
            else:
                c = theme["track"]
                lbl_fill = theme["subtle"]
                lbl_cls = "strip-lbl"
            parts.append(
                f'<rect x="{bx:.2f}" y="{foot_y + 11}" width="{cell_w:.2f}" height="7" rx="3.5" fill="{c}">'
                f'<title>{escape(k)} · {val} {escape(unit)}</title></rect>'
            )
            parts.append(
                f'<text x="{bx + cell_w / 2:.2f}" y="{foot_y + 31}" text-anchor="middle" class="{lbl_cls}" fill="{lbl_fill}">{escape(short_lbl)}</text>'
            )
    else:
        parts.append(
            f'<circle cx="{ox + 24}" cy="{foot_y + 22.5}" r="3" fill="{theme["accent"]}" opacity="0.85"/>'
        )
        parts.append(
            f'<text x="{ox + 33}" y="{foot_y + 26}" class="foot-left" fill="{theme["muted"]}">{escape(footer["left"])}</text>'
        )
        parts.append(
            f'<text x="{ox + w - 20}" y="{foot_y + 26}" text-anchor="end" class="foot-right" fill="{theme["subtle"]}">{escape(footer["right"])}</text>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def build_svg(cards, total_year, updated_str, theme_name):
    theme = THEMES[theme_name]
    width, height = 900, 410
    css = (
        ".kicker{font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:10.5px;font-weight:600;letter-spacing:1.1px}"
        ".meta{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;font-size:11px}"
        ".title{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;font-size:15.5px;font-weight:700}"
        ".sub{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;font-size:11px}"
        ".pill{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;font-size:10px;font-weight:600}"
        ".kpi{font-family:Georgia,'Times New Roman',serif;font-weight:700}"
        ".kpi-unit{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;font-size:10.5px}"
        ".slice-pct{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-size:10px;font-weight:700}"
        ".row-label{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;font-size:11.5px;font-weight:500}"
        ".row-val{font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:11.5px;font-weight:600}"
        ".row-pct{font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:10.5px}"
        ".strip-lbl{font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,'PingFang SC',sans-serif;font-size:9px}"
        ".strip-lbl-on{font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,'PingFang SC',sans-serif;font-size:9px;font-weight:700}"
        ".foot-left{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;font-size:11px}"
        ".foot-right{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;font-size:10.5px}"
    )

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="GitHub 活跃度概览">',
        f"<style>{css}</style>",
        f"<title>GitHub 活跃度概览 · 近一年 {total_year} 次贡献 · 更新于 {escape(updated_str)}</title>",
        # Minimal editorial header strip
        f'<circle cx="8" cy="17.5" r="3.5" fill="{theme["accent"]}"/>',
        f'<text x="19" y="21" class="kicker" fill="{theme["ink"]}">ACTIVITY OVERVIEW</text>',
        f'<text x="150" y="21" class="meta" fill="{theme["muted"]}">· 每月 / 每周贡献与主要公开项目</text>',
        f'<text x="{width - 2}" y="21" text-anchor="end" class="meta" fill="{theme["muted"]}">近一年共 {total_year} 次贡献 · 更新于 {escape(updated_str)}</text>',
    ]

    xs = (1, 305, 609)
    for ox, card in zip(xs, cards):
        svg.append(render_card(ox, 38, card, theme))

    svg.append("</svg>")
    return "\n".join(svg) + "\n"


def display_repo(name_with_owner):
    prefix = f"{OWNER}/"
    if name_with_owner.startswith(prefix):
        return name_with_owner[len(prefix) :]
    return name_with_owner


def build_cards(data):
    collection = data["data"]["user"]["contributionsCollection"]
    cal = collection["contributionCalendar"]
    total_year = int(cal["totalContributions"])
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    end = max(date.fromisoformat(d["date"]) for d in days)

    daily = {d["date"]: int(d["contributionCount"]) for d in days}
    monthly = Counter()
    for day_str, val in daily.items():
        monthly[day_str[:7]] += val

    start_month = end.year * 12 + end.month - 12
    month_keys = [f"{(start_month + i) // 12:04d}-{(start_month + i) % 12 + 1:02d}" for i in range(12)]
    month_entries = [(k, k, monthly[k]) for k in month_keys]
    month_slices = prepare_slices(month_entries, "其余 {n} 个月")
    month_strip = [(k, k[5:], monthly[k]) for k in month_keys]

    week_dates = [end - timedelta(days=i) for i in range(6, -1, -1)]
    week_entries = [
        (d.isoformat(), f"{d.strftime('%m-%d')} 周{WEEKDAYS_ZH[d.weekday()]}", daily.get(d.isoformat(), 0))
        for d in week_dates
    ]
    week_slices = prepare_slices(week_entries, "其余 {n} 天")
    week_strip = [
        (d.isoformat(), f"周{WEEKDAYS_ZH[d.weekday()]}", daily.get(d.isoformat(), 0))
        for d in week_dates
    ]
    if week_dates[0].year == week_dates[-1].year:
        week_range = f"{week_dates[0].strftime('%Y-%m-%d')} — {week_dates[-1].strftime('%m-%d')}"
    else:
        week_range = f"{week_dates[0].strftime('%Y-%m-%d')} — {week_dates[-1].strftime('%Y-%m-%d')}"

    repos = Counter()
    for entry in collection["commitContributionsByRepository"]:
        repo = entry["repository"]
        if not repo["isPrivate"]:
            repos[repo["nameWithOwner"]] += int(entry["contributions"]["totalCount"])
    repo_entries = [(name, display_repo(name), cnt) for name, cnt in repos.items()]
    repo_slices = prepare_slices(repo_entries, "其他 {n} 个项目")
    active_repo_count = sum(1 for _, _, v in repo_entries if v > 0)

    cards = [
        {
            "title": "每月活跃度",
            "badge": "近 12 个月",
            "badge_w": 62,
            "subtitle": f"{month_keys[0]} — {month_keys[-1]}",
            "unit": "次贡献",
            "slices": month_slices,
            "footer": {"kind": "strip", "items": month_strip},
        },
        {
            "title": "每周活跃度",
            "badge": "近 7 天",
            "badge_w": 50,
            "subtitle": week_range,
            "unit": "次贡献",
            "slices": week_slices,
            "footer": {"kind": "strip", "items": week_strip},
        },
        {
            "title": "主要活跃项目",
            "badge": "公开仓库",
            "badge_w": 56,
            "subtitle": "近一年公开仓库提交分布",
            "unit": "次提交",
            "slices": repo_slices,
            "footer": {
                "kind": "summary",
                "left": f"覆盖 {active_repo_count} 个公开仓库" if active_repo_count else "暂无公开提交",
                "right": "按提交次数占比",
            },
        },
    ]
    return cards, total_year, end.isoformat()


def render(data, out_dir="assets"):
    cards, total_year, updated_str = build_cards(data)
    out = Path(out_dir)
    out.mkdir(exist_ok=True)
    for theme_name in ("light", "dark"):
        svg = build_svg(cards, total_year, updated_str, theme_name)
        (out / f"activity-{theme_name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    render(json.load(sys.stdin))
