#!/usr/bin/env python3
"""Generate cohesive rounded metallic terminal pill-button SVGs for README.md
(dark and light themes), matching the profile's purple/cyan/emerald palette."""
import os
from html import escape

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

THEMES = {
    "dark": {
        "bg": "#0F172A",
        "bg_cta": "#161B33",
        "g1": "#A78BFA",
        "g2": "#22D3EE",
        "g3": "#10B981",
        "text": "#F8FAFC",
        "purple": "#A78BFA",
        "cyan": "#22D3EE",
        "emerald": "#10B981",
    },
    "light": {
        "bg": "#EEF6FF",
        "bg_cta": "#EEF2FF",
        "g1": "#2563EB",
        "g2": "#0E7490",
        "g3": "#047857",
        "text": "#0F172A",
        "purple": "#2563EB",
        "cyan": "#0E7490",
        "emerald": "#047857",
    },
}

# Crisp 24x24 icon SVG bodies (color substituted via {c})
ICONS = {
    # LinkedIn (official glyph)
    "linkedin": (
        '<path fill="{c}" d="M19 3A2 2 0 0 1 21 5v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5'
        'a2 2 0 0 1 2-2h14m-.5 15.5v-5.3a3.26 3.26 0 0 0-3.26-3.26c-.85 0-1.84.52'
        '-2.28 1.3v-1.11h-2.79v8.37h2.79v-4.93c0-.77.62-1.4 1.39-1.4a1.4 1.4 0 0 1'
        ' 1.4 1.4v4.93h2.75M6.88 8.56a1.68 1.68 0 0 0 1.68-1.68c0-.93-.75-1.69-1.68'
        '-1.69a1.69 1.69 0 0 0-1.69 1.69c0 .93.76 1.68 1.69 1.68m1.39 9.94v-8.37H5.5'
        'v8.37h2.77z"/>'
    ),
    # LeetCode (classic glyph)
    "leetcode": (
        '<path fill="{c}" d="M13.483 0a1.374 1.374 0 0 0-.961.438L7.116 6.226l-3.854 4.126'
        'a5.266 5.266 0 0 0-1.209 2.104 5.35 5.35 0 0 0-.125.513 5.527 5.527 0 0 0 .062 2.362'
        ' 5.83 5.83 0 0 0 .349 1.017 5.938 5.938 0 0 0 1.271 1.818l4.277 4.193.039.038'
        'c2.248 2.165 5.852 2.133 8.063-.074l2.396-2.392c.54-.54.54-1.414.003-1.955'
        'a1.378 1.378 0 0 0-1.951-.003l-2.396 2.392a3.021 3.021 0 0 1-4.205.038l-.02-.019'
        '-4.276-4.193c-.652-.64-.972-1.469-.948-2.263a2.68 2.68 0 0 1 .066-.523 2.545 2.545'
        ' 0 0 1 .619-1.164L9.13 8.114c1.058-1.134 3.204-1.27 4.43-.278l3.501 2.831'
        'c.593.48 1.461.387 1.94-.207a1.384 1.384 0 0 0-.207-1.943l-3.5-2.831'
        'c-.8-.647-1.766-1.045-2.774-1.202l2.015-2.158A1.384 1.384 0 0 0 13.483 0zm'
        '-2.866 12.815a1.38 1.38 0 0 0-1.38 1.382 1.38 1.38 0 0 0 1.38 1.382H20.79'
        'a1.38 1.38 0 0 0 1.38-1.382 1.38 1.38 0 0 0-1.38-1.382z"/>'
    ),
    # Mail envelope (Lucide-style)
    "email": (
        '<rect x="3" y="5" width="18" height="14" rx="2.5" fill="none" stroke="{c}" stroke-width="2"/>'
        '<path fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
        'd="m3.5 7 8.5 6 8.5-6"/>'
    ),
    # GitHub mark
    "source": (
        '<path fill="{c}" fill-rule="evenodd" clip-rule="evenodd" '
        'd="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217'
        '.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454'
        '-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 '
        '1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253'
        '-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098'
        '-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844c.85.004 1.705.115 '
        '2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64'
        '.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 '
        '1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0 0 '
        '22 12.017C22 6.484 17.522 2 12 2Z"/>'
    ),
    # External link / arrow-up-right
    "demo": (
        '<path fill="none" stroke="{c}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" '
        'd="M7 17 17 7M8.5 7H17v8.5"/>'
    ),
}

BUTTONS = [
    ("linkedin", "LinkedIn", "cyan", 136, False),
    ("leetcode", "LeetCode", "purple", 136, False),
    ("email", "Email", "emerald", 112, False),
    ("source", "Source code", "cyan", 156, False),
    ("demo", "Live demo", "purple", 142, True),
]


def render_btn(name, label, accent_key, width, is_cta, theme):
    h = 36
    accent = theme[accent_key]
    bg = theme["bg_cta"] if is_cta else theme["bg"]
    border_stroke = accent if is_cta else "url(#g)"
    border_width = "1.7" if is_cta else "1.4"
    icon_svg = ICONS[name].format(c=accent)
    # Center icon (17px) + gap (8px) + label (~8.1px/char in monospace 13px)
    icon_size = 17
    gap = 8
    text_w = len(label) * 8.0
    total_w = icon_size + gap + text_w
    start_x = (width - total_w) / 2.0
    icon_y = (h - icon_size) / 2.0
    text_x = start_x + icon_size + gap
    scale = icon_size / 24.0
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d" role="img" aria-label="%s" font-family="%s">\n'
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0">'
        '<stop stop-color="%s"/><stop offset=".5" stop-color="%s"/>'
        '<stop offset="1" stop-color="%s"/></linearGradient></defs>\n'
        '<rect x="1" y="1" width="%d" height="%d" rx="17" fill="%s" '
        'stroke="%s" stroke-width="%s"/>\n'
        '<g transform="translate(%.2f,%.2f) scale(%.4f)">%s</g>\n'
        '<text x="%.2f" y="22.5" font-size="13" font-weight="600" '
        'fill="%s" letter-spacing="0.2">%s</text>\n'
        '</svg>\n'
        % (
            width, h, width, h, escape(label), FONT,
            theme["g1"], theme["g2"], theme["g3"],
            width - 2, h - 2, bg,
            border_stroke, border_width,
            start_x, icon_y, scale, icon_svg,
            text_x, theme["text"], escape(label),
        )
    )


def main():
    os.makedirs(OUT, exist_ok=True)
    for mode, theme in THEMES.items():
        for name, label, accent_key, width, is_cta in BUTTONS:
            path = os.path.join(OUT, f"btn-{name}-{mode}.svg")
            with open(path, "w", encoding="utf-8") as f:
                f.write(render_btn(name, label, accent_key, width, is_cta, theme))
            print("wrote", path)


if __name__ == "__main__":
    main()
