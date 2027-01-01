"""Shared editorial color tokens and typography for SBF-2 GitHub profile SVGs."""

OWNER = "SBF-2"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei','Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace"
SERIF = "Georgia,'Times New Roman',serif"

THEMES = {
    "light": {
        "card_bg": "#fbfaf8",
        "card_border": "#e4e0d8",
        "divider": "#ece8e0",
        "ink": "#202427",
        "body": "#4b5156",
        "muted": "#6c7278",
        "subtle": "#94999f",
        "pill_bg": "#f2efe9",
        "pill_fg": "#5f5a52",
        "track": "#ebe7df",
        "ring_guide": "#d7d2c8",
        "bar_track": "#ebe7df",
        "accent": "#c85a3a",
        "slice_text": "#ffffff",
        "cta_text": "#ffffff",
        "accents": {
            "terracotta": ("#c85a3a", "#f9ece7"),
            "teal": ("#2f6f7e", "#e8f2f4"),
            "ochre": ("#c9842c", "#faf1e4"),
            "indigo": ("#52649b", "#edeff6"),
            "sage": ("#548562", "#ebf3ed"),
        },
        "email_border": "#e5bfb2",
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
        "body": "#b1bac4",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "pill_bg": "#21262d",
        "pill_fg": "#adbac7",
        "track": "#242a33",
        "ring_guide": "#333a44",
        "bar_track": "#242a33",
        "accent": "#e07353",
        "slice_text": "#ffffff",
        "cta_text": "#ffffff",
        "accents": {
            "terracotta": ("#e07353", "#2b1d19"),
            "teal": ("#469db0", "#17262b"),
            "ochre": ("#cf943a", "#292217"),
            "indigo": ("#748ac7", "#1c2130"),
            "sage": ("#67a378", "#19261e"),
        },
        "email_border": "#5e3326",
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


def section_header_elements(num, title_zh, title_en, right_text, accent_key, theme, width=900, right_accent=False):
    """Render a unified editorial section header strip (height ~30px)."""
    color, _ = theme["accents"][accent_key]
    right_fill = color if right_accent else theme["muted"]
    right_cls = "sec-right-accent" if right_accent else "sec-right"
    if right_text.endswith(" ↗"):
        base = right_text[:-2]
        right_markup = f'{base} <tspan font-family="{SANS}">↗</tspan>'
    else:
        right_markup = right_text
    return [
        f'<circle cx="8" cy="16.5" r="3.5" fill="{color}"/>',
        f'<text x="19" y="20" class="sec-num" fill="{color}">{num}</text>',
        f'<text x="41" y="20" class="sec-title" fill="{theme["ink"]}">{title_zh}</text>',
        f'<text x="{41 + _approx_cjk_px(title_zh) + 10}" y="20" class="sec-en" fill="{theme["muted"]}">· {title_en}</text>',
        f'<text x="{width - 4}" y="20" text-anchor="end" class="{right_cls}" fill="{right_fill}">{right_markup}</text>',
    ]


def _approx_cjk_px(text):
    """Approximate rendered width at 13.5px bold for clean inline header spacing."""
    total = 0.0
    for ch in text:
        if ch in ("\ufe0f", "\u200d"):
            continue
        if ord(ch) > 127:
            total += 14.0
        elif ch == " ":
            total += 4.2
        else:
            total += 8.2
    return round(total)
