#!/usr/bin/env python3
"""Draws the metro-map artwork for my profile README.

    python3 tools/build_map.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

BG, CARD, TEXT, SOFT, RAIL = "#111522", "#181E2E", "#F4F1E8", "#9AA5BD", "#2B3348"
RED, BLUE, YELLOW = "#FF5D5D", "#46A6FF", "#FFC845"
FONT = "'Segoe UI',Helvetica,Arial,sans-serif"


def text(x, y, s, size=14, fill=TEXT, weight=500, anchor="start", space=0):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" letter-spacing="{space}">{escape(s)}</text>')


def track(d, color, width=8):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def train(d, secs, delay=0):
    return (f'<rect x="-13" y="-6" width="26" height="12" rx="6" fill="{TEXT}">'
            f'<animateMotion dur="{secs}s" begin="{delay}s" repeatCount="indefinite" rotate="auto" path="{d}"/></rect>')


def stop(x, y, color, r=8):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{BG}" stroke="{color}" stroke-width="4"/>'


def save(name, w, h, label, body):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(label)}" font-family="{FONT}">'
        f'<rect width="{w}" height="{h}" rx="18" fill="{BG}"/>{body}</svg>\n', encoding="utf-8")


def network_map():
    lines = [
        (RED, "AI LINE", "M64 270H500L560 330H720L780 270H1216",
         270, ["RAG", "QDRANT", "CHROMADB", "GROQ", "AGENTS", "BHASHINI"]),
        (BLUE, "BACKEND LINE", "M64 350H1216",
         350, ["NODE.JS", "EXPRESS", "GRAPHQL", "REDIS", "SOCKET.IO", "SSE"]),
        (YELLOW, "CORE LINE", "M64 430H500L560 370H720L780 430H1216",
         430, ["C++", "PYTHON", "JAVASCRIPT", "REACT", "MONGODB", "DOCKER"]),
    ]
    b = text(60, 112, "Priyanshu Das", 76, weight=800, space=-2)
    b += text(64, 156, "Backend engineer building AI systems that retrieve, reason and stream.", 22, SOFT)
    b += text(1216, 86, "1928+", 44, YELLOW, 800, "end")
    b += text(1216, 112, "LEETCODE CONTEST RATING", 13, SOFT, 700, "end", 2)
    b += text(1216, 146, "681 problems solved", 16, TEXT, 600, "end")
    b += f'<path d="M64 190H1216" stroke="{RAIL}" stroke-width="2"/>'
    for i, (color, name, d, y, stops) in enumerate(lines):
        b += track(d, color)
        for x, s in zip((130, 290, 450, 830, 990, 1150), stops):
            b += stop(x, y, color) + text(x, y - 20, s, 13, TEXT, 700, "middle", 1)
        b += train(d, 11 + i * 2, -i * 4)
        lx = 64 + i * 200
        b += f'<rect x="{lx}" y="478" width="26" height="8" rx="4" fill="{color}"/>'
        b += text(lx + 36, 487, name, 13, SOFT, 700, space=1.5)
    b += f'<rect x="608" y="310" width="64" height="80" rx="32" fill="{TEXT}"/>'
    b += text(640, 357, "PD", 22, BG, 800, "middle")
    b += text(640, 290, "YOU ARE HERE", 12, SOFT, 700, "middle", 2)
    b += text(1216, 487, "KOLKATA, INDIA", 13, SOFT, 700, "end", 2)
    save("map.svg", 1280, 516, "Priyanshu Das, backend engineer. A metro map of the tech stack: AI, backend and core lines.", b)


def signs():
    for slug, num, color, title, sub in [
        ("about", "1", RED, "About", "who is on board"),
        ("work", "2", BLUE, "Experience", "last stop: UnifyList"),
        ("projects", "3", YELLOW, "Projects", "routes I have built"),
        ("tools", "4", RED, "Toolkit", "rolling stock"),
        ("stats", "5", BLUE, "Stats", "ridership figures"),
        ("contact", "6", YELLOW, "Contact", "change here"),
    ]:
        b = f'<circle cx="46" cy="38" r="22" fill="{color}"/>' + text(46, 46, num, 22, BG, 800, "middle")
        b += text(84, 48, title, 30, weight=800) + text(1240, 45, sub, 17, SOFT, anchor="end")
        d = "M330 38H1030"
        b += track(d, color, 4) + stop(330, 38, color, 6) + stop(1030, 38, color, 6) + train(d, 8)
        save(f"sign-{slug}.svg", 1280, 76, f"{title}: {sub}", b)


def route(slug, color, title, tagline, stack, stops, loop=False):
    b = f'<rect x="0" y="24" width="8" height="212" rx="4" fill="{color}"/>'
    b += text(44, 70, title, 40, weight=800) + text(44, 102, tagline, 19, SOFT)
    b += text(1236, 66, stack, 14, color, 700, "end", 1)
    xs = [110 + i * (1060 / (len(stops) - 1)) for i in range(len(stops))]
    d = f"M{xs[0]} 168H{xs[-1]}"
    if loop:
        back = f"M{xs[3]} 168C{xs[3]} 112 {xs[2]} 112 {xs[2]} 168"
        b += f'<path d="{back}" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="6 7"/>'
        b += text((xs[2] + xs[3]) / 2, 117, "retry", 13, SOFT, anchor="middle")
    b += track(d, color)
    for x, s in zip(xs, stops):
        b += stop(x, 168, color, 11) + text(x, 208, s, 13, TEXT, 700, "middle", 1)
    b += train(d, 6)
    save(f"route-{slug}.svg", 1280, 260, f"{title}: {tagline}. " + " to ".join(stops), b)


def journey():
    b = text(44, 74, "30 min → 3 min", 48, YELLOW, 800)
    b += text(44, 108, "App setup, automated with an AI-driven Node.js service.", 19, SOFT)
    b += text(1236, 66, "APR 2026 – SEP 2026", 14, BLUE, 700, "end", 2)
    d = "M110 172H1170"
    b += track(d, BLUE)
    for x, s in zip((110, 375, 640, 905, 1170), ["APP DETAILS", "DUPLICATE CHECK", "GRAPHQL MUTATION", "LIVE SSE LOGS", "APP READY"]):
        b += stop(x, 172, BLUE, 11) + text(x, 212, s, 13, TEXT, 700, "middle", 1)
    b += train(d, 5)
    save("journey.svg", 1280, 250, "Internship at UnifyList: app setup cut from 30 minutes to 3 minutes.", b)


def terminus():
    d = "M0 120H640"
    b = track(d, RED) + train(d, 7)
    b += f'<rect x="640" y="90" width="14" height="60" rx="4" fill="{TEXT}"/>'
    b += text(700, 108, "End of the line.", 38, weight=800)
    b += text(700, 146, "Change here for email, LinkedIn or LeetCode.", 18, SOFT)
    save("terminus.svg", 1280, 220, "End of the line. Get in touch.", b)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    network_map(); signs(); journey(); terminus()
    route("ayur-ip", RED, "Ayur-IP", "AI LegalTech and patent intelligence", "REACT · NODE.JS · QDRANT · REDIS · GROQ",
          ["QUERY", "HYBRID RAG", "PRIOR ART", "LEGAL REASONING", "FILING FORMS"])
    route("devmesh", BLUE, "DevMesh", "Multi-agent code generation harness", "NODE.JS · CHROMADB · SOCKET.IO · GROQ",
          ["TASK", "ARCHITECT", "DEVELOPER", "QA", "CODE"], loop=True)
    route("securelink", YELLOW, "SecureLink", "Passcode-protected, expiring URLs", "REACT · NODE.JS · MONGODB · TAILWIND",
          ["SHORTEN", "PASSCODE", "VISIT", "ANALYTICS", "EXPIRE"])
    print("done")
