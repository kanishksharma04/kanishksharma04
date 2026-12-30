#!/usr/bin/env python3
"""Draw the profile pictures in art/. Needs only Python itself.

    python scripts/render_art.py                 draw everything
    python scripts/render_art.py contributions   draw only the graph

Edit ROLE and FACTS below to change the card. Each picture is drawn four
times: wide and narrow (phones), dark and light.
"""
import base64
import json
import sys
import textwrap
from datetime import date
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

NAME = "kanishk"
USER = "kanishksharma04"
ROLE = "aspiring software engineer"
FACTS = [
    ("now", "FlexVault, a verified sneaker marketplace"),
    ("web", "TypeScript, React, Next.js, Tailwind CSS"),
    ("data", "PostgreSQL, Prisma, Redis"),
    ("ai", "Claude API, Gemini"),
    ("tests", "Vitest, Playwright"),
    ("also", "browser extensions, Tableau dashboards"),
    ("since", "on GitHub from November 2024"),
]
# The account's own GitHub avatar pattern, printed out of the username.
AVATAR = ["##.##", ".#.#.", "#.#.#", "##.##", "..#.."]

THEMES = {
    "dark": dict(bg="#10140f", ink="#e6eae3", dim="#8f998b", dot="#2f382c", green="#6ace5f",
                 ramp=["#1d231b", "#1f4a1b", "#2f7d28", "#4aa83f", "#6ace5f"]),
    "light": dict(bg="#f0f0f0", ink="#151a13", dim="#5b6457", dot="#c6cac3", green="#1f7419",
                  ramp=["#dcdedb", "#b0e2a8", "#6ace5f", "#35942c", "#17591a"]),
}
ADVANCE = 0.6  # width of one JetBrains Mono character, in ems


def font_css():
    out = []
    for weight in (400, 700):
        data = base64.b64encode((HERE / "font" / f"jetbrains-mono-{weight}.woff2").read_bytes()).decode()
        out.append(f"@font-face{{font-family:JB;font-weight:{weight};src:url(data:font/woff2;base64,{data})}}")
    return "".join(out)


def svg(w, h, t, css, body, label):
    # Every animation starts from hidden and ends at the normal state, so the
    # finished picture shows even where animation is off or unsupported.
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
        f"<title>{escape(label)}</title><style>{font_css()}"
        f"text{{font-family:JB,ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}}{css}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>{body}</svg>\n'
    )


def text(x, y, size, fill, s, extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}"{extra}>{escape(s)}</text>'


def portrait(x, y, side, t):
    """5x5 avatar blocks, 8 characters by 4 lines each, typed line by line."""
    cols, rows = 40, 20
    size, line = side / cols / ADVANCE, side / rows
    out, n = [], 0
    for r in range(rows):
        on = off = ""
        for c in range(cols):
            if AVATAR[r // 4][c // 8] == "#":
                on += USER[n % len(USER)]
                off += " "
                n += 1
            else:
                on += " "
                off += "\u00b7" if c % 2 == r % 2 else " "
        top, base, delay = y + r * line, y + (r + 0.76) * line, r * 0.075
        d = f' style="animation-delay:{delay:.3f}s"'
        out.append(
            f'<clipPath id="r{r}"><rect class="wipe" x="{x:g}" y="{top:g}" width="{side:g}" height="{line + 1:g}"{d}/></clipPath>'
            f'<g clip-path="url(#r{r})">'
            + text(x, base, size, t["dot"], off)
            + text(x, base, size, t["green"], on, ' font-weight="700"')
            + "</g>"
            f'<rect class="cur" x="{x:g}" y="{top:g}" width="{side / cols:g}" height="{line:g}" fill="{t["green"]}" opacity="0"{d}/>'
        )
    css = (
        f".wipe{{transform-origin:{x:g}px 0;animation:wipe .6s steps(40) both}}@keyframes wipe{{from{{transform:scaleX(0)}}}}"
        f".cur{{animation:cur .6s steps(40)}}@keyframes cur{{from{{opacity:1;transform:none}}to{{opacity:1;transform:translateX({side:g}px)}}}}"
        ".ln{animation:ln .35s ease-out both}@keyframes ln{from{opacity:0;transform:translateX(-10px)}}"
    )
    return "".join(out), css


def whoami(narrow, t):
    pad = 28
    if narrow:
        w, side, x, y, size, step = 400, 344, pad, pad + 344 + 56, 14, 24
    else:
        w, side, x, y, size, step = 860, 296, 364, 62, 15, 28
    art, css = portrait(pad, pad, side, t)
    lines = [text(x, y, 40, t["ink"], NAME, ' font-weight="700" letter-spacing="-1"'),
             text(x, y + 30, size, t["dim"], ROLE)]
    y += 30 + step + 14
    key_w = 7 * size * ADVANCE
    room = int((w - pad - x - key_w) / (size * ADVANCE))
    for key, value in FACTS:
        parts = textwrap.wrap(value, room)
        row = text(x, y, size, t["green"], key)
        for i, part in enumerate(parts):
            row += text(x + key_w, y + i * (size + 5), size, t["ink"], part)
        lines.append(row)
        y += step + (len(parts) - 1) * (size + 5)
    h = max(round(y - step + pad), pad * 2 + side)
    body = "".join(f'<g class="ln" style="animation-delay:{0.25 + i * 0.13:.2f}s">{l}</g>' for i, l in enumerate(lines))
    return svg(w, h, t, css, art + body, f"{NAME}: {ROLE}")


def longest_streak(days):
    best = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        best = max(best, run)
    return best


def nice(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%b}"


def contributions(narrow, t):
    days = json.loads((ROOT / "data" / "contributions.json").read_text())["days"]
    first = date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7  # weeks start on Sunday
    weeks = (lead + len(days) + 6) // 7
    pad, bands = 28, 2 if narrow else 1
    w, labels = (400, 0) if narrow else (860, 38)
    per = -(-weeks // bands)
    step = (w - 2 * pad - labels) / per
    cell = step * 0.82
    total = sum(d["count"] for d in days)
    body = [text(pad, 62, 40, t["ink"], f"{total:,}", ' font-weight="700" letter-spacing="-1"')]
    after = pad + len(f"{total:,}") * 23 + 12
    body.append(text(after, 62, 12 if narrow else 15, t["dim"], "contributions in the last year"))
    top = 112
    band_h = 7 * step + 30
    seen = None
    for i, d in enumerate(days):
        week, dow = divmod(lead + i, 7)
        band, col = divmod(week, per)
        gx, gy = pad + labels + col * step, top + band * band_h + dow * step
        day = date.fromisoformat(d["date"])
        if day.month != seen and dow == 0 and day.day <= 7 and per - col > 2:
            seen = day.month
            body.append(text(gx, top + band * band_h - 9, 12, t["dim"], f"{day:%b}"))
        delay = week * 0.022 + dow * 0.03
        body.append(
            f'<rect class="c" x="{gx:.1f}" y="{gy:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
            f'fill="{t["ramp"][d["level"]]}" style="animation-delay:{delay:.2f}s"/>'
        )
    if not narrow:
        for dow, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            body.append(text(pad, top + dow * step + cell * 0.85, 12, t["dim"], name))
    y = top + bands * band_h - 30 + 34
    best = max(days, key=lambda d: d["count"])
    stats = [("longest streak", f"{longest_streak(days)} days"),
             ("busiest day", f"{best['count']} on {nice(best['date'])}"),
             ("active days", str(sum(1 for d in days if d["count"])))]
    last = date.fromisoformat(days[-1]["date"])
    updated = f"updated {last.day} {last:%b %Y}"
    if narrow:
        for k, v in stats:
            body.append(text(pad, y, 14, t["dim"], k) + text(pad + 17 * 8.4, y, 14, t["ink"], v, ' font-weight="700"'))
            y += 24
        body.append(text(pad, y, 12, t["dim"], updated))
        lx, ly = w - pad - 5 * 14 - 35, y - 10
    else:
        x = pad
        for k, v in stats:
            body.append(text(x, y, 14, t["dim"], k) + text(x + (len(k) + 1) * 8.4, y, 14, t["ink"], v, ' font-weight="700"'))
            x += (len(k) + len(v) + 4) * 8.4
        body.append(text(w - pad, y, 12, t["dim"], updated, ' text-anchor="end"'))
        lx, ly = w - pad - 5 * 14 - 35, 52
    body.append(text(lx - 38, ly + 10, 12, t["dim"], "less"))
    body += [f'<rect x="{lx + i * 14}" y="{ly}" width="11" height="11" fill="{c}"/>' for i, c in enumerate(t["ramp"])]
    body.append(text(lx + 76, ly + 10, 12, t["dim"], "more"))
    css = ".c{animation:c .4s ease-out both}@keyframes c{from{opacity:0;transform:translateY(-8px)}}"
    return svg(w, round(y + pad - 4), t, css, "".join(body), f"{total:,} contributions in the last year")


if __name__ == "__main__":
    draw = {"whoami": whoami, "contributions": contributions}
    for which in sys.argv[1:] or draw:
        for size in ("wide", "narrow"):
            for theme, colors in THEMES.items():
                out = ROOT / "art" / f"{which}-{size}-{theme}.svg"
                out.write_text(draw[which](size == "narrow", colors))
                print(out.relative_to(ROOT), out.stat().st_size)
