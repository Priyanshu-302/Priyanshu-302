#!/usr/bin/env python3
"""Generate README cards (stats, streak, top languages, activity graph, quote)
directly from the GitHub API, matching the profile's purple/cyan/emerald
terminal card design system in both dark and light themes.

Env:
  GH_TOKEN  GitHub token (the Actions token is enough)
  GH_USER   GitHub username (default: Priyanshu-302)
"""
import datetime as dt
import json
import math
import os
import random
import urllib.request
from html import escape

USER = os.environ.get("GH_USER", "Priyanshu-302")
OUT = "assets"

FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

THEMES = {
    "dark": {
        "bg": "#030712",
        "panel": "#0F172A",
        "divider": "#334155",
        "g1": "#A78BFA",
        "g2": "#22D3EE",
        "g3": "#10B981",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "purple": "#A78BFA",
        "cyan": "#22D3EE",
        "emerald": "#10B981",
        "area_top": "0.28",
        "area_bot": "0.02",
        "grid_opacity": "0.45",
        "palette": [
            "#A78BFA", "#22D3EE", "#10B981", "#60A5FA",
            "#818CF8", "#2DD4BF", "#C084FC", "#38BDF8",
        ],
    },
    "light": {
        "bg": "#FFFFFF",
        "panel": "#EEF6FF",
        "divider": "#CBD5E1",
        "g1": "#2563EB",
        "g2": "#0E7490",
        "g3": "#047857",
        "text": "#0F172A",
        "muted": "#475569",
        "purple": "#2563EB",
        "cyan": "#0E7490",
        "emerald": "#047857",
        "area_top": "0.20",
        "area_bot": "0.02",
        "grid_opacity": "0.70",
        "palette": [
            "#2563EB", "#0E7490", "#047857", "#4F46E5",
            "#0284C7", "#0F766E", "#7C3AED", "#3B82F6",
        ],
    },
}

QUOTES = [
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    ("First, solve the problem. Then, write the code.", "John Johnson"),
    ("Make it work, make it right, make it fast.", "Kent Beck"),
    ("Simplicity is the soul of efficiency.", "Austin Freeman"),
    ("Code is like humor. When you have to explain it, it's bad.", "Cory House"),
    ("Programs must be written for people to read.", "Harold Abelson"),
    ("Premature optimization is the root of all evil.", "Donald Knuth"),
    ("Any fool can write code that a computer can understand.", "Martin Fowler"),
    ("Before software can be reusable it first has to be usable.", "Ralph Johnson"),
    ("The best way to predict the future is to invent it.", "Alan Kay"),
]


# ----------------------------------------------------------------- GitHub API
def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Authorization": "bearer " + os.environ["GH_TOKEN"],
            "Content-Type": "application/json",
            "User-Agent": "readme-cards",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    return data["data"]


Q_PROFILE = """
query($login:String!){
  user(login:$login){
    name
    login
    followers{totalCount}
    pullRequests(first:1){totalCount}
    issues(first:1){totalCount}
    repositoriesContributedTo(first:1,contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){totalCount}
    contributionsCollection{
      totalCommitContributions
      restrictedContributionsCount
      contributionYears
      contributionCalendar{weeks{contributionDays{date contributionCount}}}
    }
    repositories(ownerAffiliations:OWNER,isFork:false,first:100){
      nodes{
        stargazerCount
        languages(first:10,orderBy:{field:SIZE,direction:DESC}){
          edges{size node{name color}}
        }
      }
    }
  }
}
"""

Q_YEAR = """
query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){
    contributionsCollection(from:$from,to:$to){
      contributionCalendar{weeks{contributionDays{date contributionCount}}}
    }
  }
}
"""


def days_from_calendar(cal):
    out = {}
    for w in cal["weeks"]:
        for d in w["contributionDays"]:
            out[d["date"]] = d["contributionCount"]
    return out


def fetch_data():
    u = gql(Q_PROFILE, {"login": USER})["user"]
    coll = u["contributionsCollection"]
    days = days_from_calendar(coll["contributionCalendar"])
    for y in coll["contributionYears"]:
        d = gql(Q_YEAR, {
            "login": USER,
            "from": "%d-01-01T00:00:00Z" % y,
            "to": "%d-12-31T23:59:59Z" % y,
        })["user"]["contributionsCollection"]["contributionCalendar"]
        days.update(days_from_calendar(d))

    stars = 0
    langs = {}
    for repo in u["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            cur = langs.get(n, {"size": 0, "color": e["node"]["color"]})
            cur["size"] += e["size"]
            langs[n] = cur

    return {
        "name": u["name"] or u["login"],
        "followers": u["followers"]["totalCount"],
        "stars": stars,
        "commits": coll["totalCommitContributions"] + coll["restrictedContributionsCount"],
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "contributed_to": u["repositoriesContributedTo"]["totalCount"],
        "langs": langs,
        "days": days,
    }


# ------------------------------------------------------------------- helpers
def terminal_svg(w, h, title, body, label, t, extra_defs=""):
    scan_w = min(160, max(96, int(w * 0.14)))
    scan_end = w - scan_w - 2
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d" role="img" aria-label="%s" font-family="%s">\n'
        '<defs>'
        '<linearGradient id="g" x1="0" y1="0" x2="1" y2="0">'
        '<stop stop-color="%s"/><stop offset=".5" stop-color="%s"/>'
        '<stop offset="1" stop-color="%s"/>'
        '</linearGradient>'
        '%s'
        '</defs>\n'
        '<rect x="2" y="2" width="%d" height="%d" rx="20" fill="%s" '
        'stroke="url(#g)" stroke-width="2"/>\n'
        '<path d="M2 54H%d" stroke="%s"/>'
        '<circle cx="32" cy="28" r="6" fill="#FF5F57"/>'
        '<circle cx="54" cy="28" r="6" fill="#FEBC2E"/>'
        '<circle cx="76" cy="28" r="6" fill="#28C840"/>\n'
        '<text x="104" y="34" font-size="16" fill="%s">%s</text>\n'
        '<rect x="2" y="53" width="%d" height="2" fill="url(#g)">'
        '<animate attributeName="x" values="2;%d;2" dur="9s" repeatCount="indefinite"/>'
        '</rect>\n'
        '%s'
        '</svg>\n'
        % (
            w, h, w, h, escape(label), FONT,
            t["g1"], t["g2"], t["g3"], extra_defs,
            w - 4, h - 4, t["bg"],
            w - 2, t["divider"],
            t["muted"], escape(title),
            scan_w, scan_end,
            body,
        )
    )


def text(x, y, s, size=16, fill="#F8FAFC", weight=400, anchor="start"):
    return (
        '<text x="%s" y="%s" font-size="%s" font-weight="%s" '
        'fill="%s" text-anchor="%s">%s</text>'
        % (x, y, size, weight, fill, anchor, escape(str(s)))
    )


def fmt_date(d, year=False):
    s = d.strftime("%b ") + str(d.day)
    return s + (d.strftime(", %Y") if year else "")


# --------------------------------------------------------------------- cards
def card_stats(d, t):
    w, h = 580, 304
    rows = [
        ("stars", "Total Stars Earned", "{:,}".format(d["stars"]), t["purple"]),
        ("commits", "Commits (last year)", "{:,}".format(d["commits"]), t["emerald"]),
        ("prs", "Total Pull Requests", "{:,}".format(d["prs"]), t["cyan"]),
        ("issues", "Issues Opened", "{:,}".format(d["issues"]), t["purple"]),
        ("repos", "Contributed To (1y)", "{:,}".format(d["contributed_to"]), t["cyan"]),
    ]
    b = text(32, 92, "GitHub Stats", 22, t["text"], 700)
    b += text(548, 92, "@" + USER, 14, t["purple"], 600, "end")
    b += '<path d="M32 108H548" stroke="%s" stroke-opacity=".5"/>' % t["divider"]
    for i, (key, label, val, accent) in enumerate(rows):
        y = 140 + i * 33
        b += (
            '<circle cx="38" cy="%d" r="4.5" fill="%s">'
            '<animate attributeName="opacity" values="1;.3;1" dur="3s" '
            'begin="%.1fs" repeatCount="indefinite"/></circle>'
            % (y - 5, t["cyan"], i * 0.4)
        )
        b += text(56, y, label, 15, t["text"], 400)
        b += (
            '<rect x="444" y="%d" width="104" height="24" rx="12" '
            'fill="%s" stroke="%s" stroke-opacity=".65"/>'
            % (y - 18, t["panel"], accent)
        )
        b += text(496, y, val, 14, accent, 700, "middle")
    return terminal_svg(w, h, "~/activity/stats.json", b, "GitHub stats", t)


def compute_streaks(days):
    today = dt.date.today()
    # The calendar also contains future days of the current year (always 0).
    # Keep up to tomorrow so users ahead of UTC (e.g. India) still count today.
    limit = today + dt.timedelta(days=1)
    items = sorted((dt.date.fromisoformat(k), v) for k, v in days.items()
                   if dt.date.fromisoformat(k) <= limit)
    total = sum(v for _, v in items)
    longest, run, run_start = (0, None, None), 0, None
    for date, v in items:
        if v > 0:
            if run == 0:
                run_start = date
            run += 1
            if run > longest[0]:
                longest = (run, run_start, date)
        else:
            run = 0
    cur = (0, None, None)
    idx = len(items) - 1
    # Today (and tomorrow) may still be empty without breaking the streak.
    while idx >= 0 and items[idx][0] >= today and items[idx][1] == 0:
        idx -= 1
    end = items[idx][0] if idx >= 0 else None
    n = 0
    start = None
    while idx >= 0 and items[idx][1] > 0:
        n += 1
        start = items[idx][0]
        idx -= 1
    if n:
        cur = (n, start, end)
    first = items[0][0] if items else None
    last = items[-1][0] if items else None
    return total, first, last, cur, longest


def card_streak(d, t):
    w, h = 580, 304
    total, first, last, cur, longest = compute_streaks(d["days"])
    b = text(32, 92, "Contribution Streak", 22, t["text"], 700)
    b += text(548, 92, "live", 14, t["emerald"], 600, "end")
    b += '<path d="M32 108H548" stroke="%s" stroke-opacity=".5"/>' % t["divider"]

    cols = [108, 290, 472]
    b += '<line x1="196" y1="130" x2="196" y2="270" stroke="%s" stroke-opacity=".6"/>' % t["divider"]
    b += '<line x1="384" y1="130" x2="384" y2="270" stroke="%s" stroke-opacity=".6"/>' % t["divider"]

    # Total contributions
    b += text(cols[0], 192, "{:,}".format(total), 30, t["text"], 700, "middle")
    b += text(cols[0], 224, "Total", 14, t["cyan"], 600, "middle")
    if first:
        b += text(cols[0], 248, "since %s" % fmt_date(first, True), 11, t["muted"], 400, "middle")

    # Current streak with glowing gradient ring
    b += (
        '<circle cx="%d" cy="182" r="44" fill="%s" stroke="%s" stroke-width="6"/>'
        % (cols[1], t["panel"], t["divider"])
    )
    b += (
        '<circle cx="%d" cy="182" r="44" fill="none" stroke="url(#g)" stroke-width="6">'
        '<animate attributeName="stroke-opacity" values="1;.55;1" dur="4s" repeatCount="indefinite"/>'
        '</circle>'
        % cols[1]
    )
    b += text(cols[1], 192, cur[0], 30, t["emerald"], 700, "middle")
    b += text(cols[1], 246, "Current Streak", 13, t["emerald"], 700, "middle")
    if cur[1]:
        b += text(cols[1], 266, "%s - %s" % (fmt_date(cur[1]), fmt_date(cur[2])), 11, t["muted"], 400, "middle")

    # Longest streak
    b += text(cols[2], 192, longest[0], 30, t["text"], 700, "middle")
    b += text(cols[2], 224, "Longest", 14, t["purple"], 600, "middle")
    if longest[1]:
        b += text(cols[2], 248, "%s - %s" % (fmt_date(longest[1]), fmt_date(longest[2])), 11, t["muted"], 400, "middle")
    return terminal_svg(w, h, "~/activity/streak.log", b, "Contribution streak", t)


def card_langs(d, t):
    w, h = 1180, 296
    items = sorted(d["langs"].items(), key=lambda kv: kv[1]["size"], reverse=True)[:8]
    total = sum(v["size"] for _, v in items) or 1

    b = text(40, 96, "Most Used Languages", 24, t["text"], 700)
    b += text(1140, 96, "%d languages" % len(items), 14, t["cyan"], 600, "end")

    # Left donut chart in matching metallic purple/blue/cyan/emerald palette
    cx, cy, r, sw = 165, 194, 68, 22
    circ = 2 * math.pi * r
    b += (
        '<circle cx="%d" cy="%d" r="%d" fill="%s" stroke="%s" stroke-width="%d"/>'
        % (cx, cy, r, t["panel"], t["divider"], sw)
    )
    off = 0.0
    for i, (name, v) in enumerate(items):
        color = t["palette"][i % len(t["palette"])]
        seg = v["size"] / total * circ
        b += (
            '<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="%d" '
            'stroke-dasharray="%.2f %.2f" stroke-dashoffset="%.2f" transform="rotate(-90 %d %d)"/>'
            % (cx, cy, r, color, sw, seg, circ - seg, -off, cx, cy)
        )
        off += seg
    if items:
        top_pct = items[0][1]["size"] / total * 100
        b += text(cx, cy - 2, "%.0f%%" % top_pct, 24, t["text"], 700, "middle")
        b += text(cx, cy + 18, items[0][0][:10], 11, t["muted"], 400, "middle")

    # Right 2-column progress bars
    col_x = [308, 738]
    bar_w = 390
    for i, (name, v) in enumerate(items):
        color = t["palette"][i % len(t["palette"])]
        pct = v["size"] / total * 100
        col = i // 4
        row = i % 4
        x = col_x[col]
        y = 136 + row * 38
        b += '<circle cx="%d" cy="%d" r="5" fill="%s"/>' % (x + 5, y - 5, color)
        b += text(x + 20, y, name, 14, t["text"], 600)
        b += text(x + bar_w, y, "%.1f%%" % pct, 13, t["muted"], 600, "end")
        fill_w = max(4.0, bar_w * pct / 100.0)
        b += '<rect x="%d" y="%d" width="%d" height="8" rx="4" fill="%s"/>' % (x, y + 7, bar_w, t["panel"])
        b += '<rect x="%d" y="%d" width="%.1f" height="8" rx="4" fill="%s"/>' % (x, y + 7, fill_w, color)
    return terminal_svg(w, h, "~/activity/languages.map", b, "Most used languages", t)


def card_activity(d, t):
    today = dt.date.today()
    series = []
    for i in range(30, -1, -1):
        day = today - dt.timedelta(days=i)
        series.append((day, d["days"].get(day.isoformat(), 0)))

    w, h = 1180, 340
    left, right, top, bottom = 78, 1134, 122, 280
    vmax = max(4, max(v for _, v in series))
    step = max(1, math.ceil(vmax / 4))
    vmax = step * 4

    def X(i):
        return left + i * (right - left) / (len(series) - 1)

    def Y(v):
        return bottom - v / vmax * (bottom - top)

    extra_defs = (
        '<linearGradient id="area" x1="0" y1="0" x2="0" y2="1">'
        '<stop stop-color="%s" stop-opacity="%s"/>'
        '<stop offset=".55" stop-color="%s" stop-opacity="%s"/>'
        '<stop offset="1" stop-color="%s" stop-opacity="%s"/>'
        '</linearGradient>'
        % (t["g1"], t["area_top"], t["g2"], t["area_top"], t["g3"], t["area_bot"])
    )

    total_31 = sum(v for _, v in series)
    b = text(40, 96, "%s's Contribution Graph" % USER, 24, t["text"], 700)
    b += text(1140, 96, "%d commits · last 31 days" % total_31, 14, t["cyan"], 600, "end")

    for k in range(5):
        v = k * step
        y = Y(v)
        b += (
            '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" '
            'stroke-opacity="%s" stroke-dasharray="4 6"/>'
            % (left, y, right, y, t["divider"], t["grid_opacity"])
        )
        b += text(left - 14, y + 5, v, 12, t["muted"], 400, "end")

    pts = " ".join("%.1f,%.1f" % (X(i), Y(v)) for i, (_, v) in enumerate(series))
    area = "%d,%d %s %d,%d" % (left, bottom, pts, right, bottom)
    b += '<polygon points="%s" fill="url(#area)"/>' % area
    b += (
        '<polyline points="%s" fill="none" stroke="url(#g)" '
        'stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
        % pts
    )

    peak_val = max(v for _, v in series)
    for i, (day, v) in enumerate(series):
        is_peak = peak_val > 0 and v == peak_val and i == max(
            j for j, (_, pv) in enumerate(series) if pv == peak_val
        )
        stroke = t["purple"] if is_peak else t["cyan"]
        radius = 5.5 if is_peak else 3.5
        b += (
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="2"/>'
            % (X(i), Y(v), radius, t["bg"], stroke)
        )
        if is_peak:
            lx = X(i) - 10 if i >= len(series) - 2 else X(i)
            anchor = "end" if i >= len(series) - 2 else "middle"
            b += text("%.1f" % lx, Y(v) - 12, "peak: %d" % v, 11, t["purple"], 700, anchor)
        if i % 3 == 0 or i == len(series) - 1:
            b += text("%.1f" % X(i), bottom + 22, day.day, 12, t["muted"], 400, "middle")
    b += text((left + right) / 2, 322, "days (last 31)", 12, t["muted"], 400, "middle")
    return terminal_svg(w, h, "~/activity/commits-31d.log", b, "Contribution graph", t, extra_defs)


def card_quote(_d, t):
    w, h = 1180, 148
    q, a = random.choice(QUOTES)
    b = text(590, 96, "\u201c" + q + "\u201d", 20, t["text"], 600, "middle")
    b += text(590, 126, "\u2014 " + a, 14, t["purple"], 400, "middle")
    return terminal_svg(w, h, "~/fortune", b, "Random dev quote", t)


# ---------------------------------------------------------------------- main
def build(d, out=OUT):
    os.makedirs(out, exist_ok=True)
    builders = {
        "stats": card_stats,
        "streak": card_streak,
        "top-langs": card_langs,
        "activity-graph": card_activity,
        "quote": card_quote,
    }
    for base, fn in builders.items():
        for mode, theme in THEMES.items():
            svg_text = fn(d, theme)
            path = os.path.join(out, "%s-%s.svg" % (base, mode))
            with open(path, "w", encoding="utf-8") as f:
                f.write(svg_text)
            print("wrote", path)
            # Keep legacy unsuffixed filenames updated with dark theme too
            if mode == "dark":
                legacy = os.path.join(out, "%s.svg" % base)
                with open(legacy, "w", encoding="utf-8") as f:
                    f.write(svg_text)
                print("wrote", legacy)
    with open(os.path.join(out, "stars.json"), "w", encoding="utf-8") as f:
        json.dump({"schemaVersion": 1, "label": "TOTAL STARS",
                   "message": str(d["stars"]), "color": "A78BFA"}, f)
        f.write("\n")
    print("wrote stars.json")


if __name__ == "__main__":
    build(fetch_data())
