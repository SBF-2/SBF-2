"""Render contribution distributions from GitHub GraphQL JSON on stdin."""
import json
import math
import sys
from collections import Counter
from datetime import date, timedelta
from html import escape
from pathlib import Path

COLORS = ["#638b78", "#b18a56", "#7e8dba", "#bb7971", "#92a36a", "#a687a5",
          "#638f9a", "#c0a36c", "#8a8276", "#b59a94", "#748b65", "#9a95ba"]


def chart(title, subtitle, items, unit):
    total = sum(v for _, v in items)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="440" height="570" viewBox="0 0 440 570" role="img" aria-label="{escape(title)}">',
           '<style>text{font-family:Georgia,"Noto Serif SC",serif;fill:#49443c}@media(prefers-color-scheme:dark){text{fill:#d9d1c3}}</style>',
           f'<title>{escape(title)} · {total} {unit}</title>',
           f'<text x="20" y="30" font-size="21" font-weight="bold">{escape(title)}</text>',
           f'<text x="20" y="55" font-size="12">{escape(subtitle)}</text>']
    angle = -math.pi / 2
    if not total:
        svg += ['<circle cx="220" cy="190" r="110" fill="#969086" opacity=".18"/>',
                '<text x="220" y="195" text-anchor="middle" font-size="16">暂无公开记录</text>']
    for i, (label, value) in enumerate(items):
        color = COLORS[i % len(COLORS)]
        if value and total:
            sweep = value / total * math.tau
            if value == total:
                shape = f'<circle cx="220" cy="190" r="110" fill="{color}">'
            else:
                x1, y1 = 220 + 110 * math.cos(angle), 190 + 110 * math.sin(angle)
                x2, y2 = 220 + 110 * math.cos(angle+sweep), 190 + 110 * math.sin(angle+sweep)
                shape = f'<path d="M220 190 L{x1:.3f} {y1:.3f} A110 110 0 {int(sweep > math.pi)} 1 {x2:.3f} {y2:.3f} Z" fill="{color}">'
            svg.append(shape + f'<title>{escape(label)} · {value} {unit} · {value/total:.1%}</title>' + ('</circle>' if value == total else '</path>'))
            angle += sweep
        y = 335 + i * 18
        svg += [f'<rect x="20" y="{y-10}" width="9" height="9" rx="2" fill="{color}"/>',
                f'<text x="38" y="{y}" font-size="12">{escape(label)}</text>',
                f'<text x="420" y="{y}" text-anchor="end" font-size="12">{value} · {(value/total if total else 0):.0%}</text>']
    svg.append('</svg>')
    return '\n'.join(svg) + '\n'


def render(data):
    collection = data["data"]["user"]["contributionsCollection"]
    days = [d for w in collection["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    end = max(date.fromisoformat(d["date"]) for d in days)
    start_month = end.year * 12 + end.month - 12
    months = [(start_month+i)//12 for i in range(12)]
    keys = [f"{months[i]:04d}-{(start_month+i)%12+1:02d}" for i in range(12)]
    monthly = Counter()
    daily = {d["date"]: int(d["contributionCount"]) for d in days}
    for d, value in daily.items():
        monthly[d[:7]] += value
    week = [(end-timedelta(days=i)).isoformat() for i in range(6,-1,-1)]
    repos = Counter()
    for entry in collection["commitContributionsByRepository"]:
        repo = entry["repository"]
        if not repo["isPrivate"]:
            repos[repo["nameWithOwner"]] += entry["contributions"]["totalCount"]
    ranked = repos.most_common()
    if len(ranked) > 8:
        ranked = ranked[:8] + [("其他公开项目", sum(v for _, v in ranked[8:]))]
    Path("assets").mkdir(exist_ok=True)
    values = {
        "activity-monthly.svg": chart("每月活跃度", f"{keys[0]} — {keys[-1]} · GitHub 贡献次数", [(k, monthly[k]) for k in keys], "次贡献"),
        "activity-weekly.svg": chart("每周活跃度", f"{week[0]} — {week[-1]} · 近七天每日贡献", [(k, daily.get(k, 0)) for k in week], "次贡献"),
        "activity-projects.svg": chart("主要活跃项目", f"近一年公开仓库提交 · 更新于 {end}", ranked, "次提交"),
    }
    for name, content in values.items():
        Path("assets", name).write_text(content, encoding="utf-8")


if __name__ == "__main__":
    render(json.load(sys.stdin))
