"""Generates the animated SVGs for the APT-Lucky profile README.

Usage: python gen_anim.py <assets dir>
All animation is CSS inside the SVG (no script), so it runs in GitHub's <img>.
"""
import math, os, random, sys

OUT = sys.argv[1]
random.seed(1337)

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', 'Liberation Mono', monospace"
BG, BORDER, BAR = "#0d1117", "#30363d", "#161b22"
FG, DIM, PURPLE, BLUE, GREEN = "#c9d1d9", "#6e7681", "#a371f7", "#58a6ff", "#3fb950"
RED, YELLOW, CYAN = "#f85149", "#d29922", "#39c5cf"


def esc(s):
    # NBSP: renderers collapse normal spaces in SVG text even with xml:space, which breaks ASCII art
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" ", "\u00a0")


def xlist(x0, n, cw):
    return " ".join(f"{x0 + i * cw:.1f}" for i in range(n))


def pct(t, T):
    return f"{100 * t / T:.3f}%"


def keyframes(name, T, points, prop):
    """Discrete keyframes: each (t, value) holds until the next point (use with steps(1,end))."""
    body = "".join(f"{pct(t, T)}{{{prop}:{v}}}" for t, v in points)
    return f"@keyframes {name}{{{body}100%{{{prop}:{points[-1][1]}}}}}"


def typing_kf(name, T, t0, t1, n, dist):
    """Cover slides right in n steps between t0 and t1, holds, snaps back at loop end."""
    return (f"@keyframes {name}{{0%{{transform:translateX(0)}}"
            f"{pct(t0, T)}{{transform:translateX(0);animation-timing-function:steps({n},end)}}"
            f"{pct(t1, T)}{{transform:translateX({dist:.1f}px);animation-timing-function:steps(1,end)}}"
            f"100%{{transform:translateX({dist:.1f}px)}}}}")


def window(w, h, title, inner, css):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>{css}</style>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<path d="M0.5 36V10.5a10 10 0 0 1 10-10h{w - 21}a10 10 0 0 1 10 10V36z" fill="{BAR}"/>
<line x1="0.5" y1="36" x2="{w - 0.5}" y2="36" stroke="{BORDER}"/>
<circle cx="22" cy="18" r="6" fill="#ff5f57"/><circle cx="42" cy="18" r="6" fill="#febc2e"/><circle cx="62" cy="18" r="6" fill="#28c840"/>
<text x="{w / 2}" y="23" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{DIM}">{esc(title)}</text>
{inner}
</svg>
'''


# ---------------------------------------------------------------- header
LETTERS = {
    "L": ["██╗     ", "██║     ", "██║     ", "██║     ", "███████╗", "╚══════╝"],
    "U": ["██╗   ██╗", "██║   ██║", "██║   ██║", "██║   ██║", "╚██████╔╝", " ╚═════╝ "],
    "C": [" ██████╗", "██╔════╝", "██║     ", "██║     ", "╚██████╗", " ╚═════╝"],
    "K": ["██╗  ██╗", "██║ ██╔╝", "█████╔╝ ", "██╔═██╗ ", "██║  ██╗", "╚═╝  ╚═╝"],
    "Y": ["██╗   ██╗", "╚██╗ ██╔╝", " ╚████╔╝ ", "  ╚██╔╝  ", "   ██║   ", "   ╚═╝   "],
}
NAME = ["".join(LETTERS[c][r] for c in "LUCKY") for r in range(6)]
assert len({len(r) for r in NAME}) == 1


def header():
    W, H, T = 960, 330, 12.0
    fs, lh, cx, y0 = 30, 34, W / 2, 78
    glyphs = "█▓▒░#@$%&*+=<>/\\|01"
    dt, F = 0.09, 20
    css = [f".f{{visibility:hidden;animation:{T}s steps(1,end) infinite}}"]
    rows = []
    for f in range(F):
        css.append(keyframes(f"h{f}", T, [(0, "hidden"), (f * dt, "visible"), ((f + 1) * dt, "hidden")], "visibility"))
    css.append(keyframes("hfin", T, [(0, "hidden"), (F * dt, "visible"), (T - 0.3, "hidden")], "visibility"))
    for r, line in enumerate(NAME):
        y = y0 + r * lh
        done = [0.25 + r * 0.06 + random.random() * (F * dt - 0.4 - r * 0.06) for _ in line]
        for f in range(F):
            t = f * dt
            s = "".join(ch if ch == " " or done[i] <= t else random.choice(glyphs) for i, ch in enumerate(line))
            col = PURPLE if f < F - 1 else "url(#ng)"
            rows.append(f'<text class="f" style="animation-name:h{f}" x="{cx}" y="{y}" fill="{DIM if f < 4 else col}">{esc(s)}</text>')
    final = "".join(f'<text x="{cx}" y="{y0 + r * lh}">{esc(line)}</text>' for r, line in enumerate(NAME))
    # glitch: RGB split flashes and a small horizontal jolt
    g = [(0, 0), (5.2, 0.75), (5.27, 0), (5.4, 0.6), (5.44, 0), (9.1, 0.8), (9.16, 0)]
    css.append(keyframes("gl", T, g, "opacity"))
    css.append(keyframes("jolt", T, [(0, "translateX(0)"), (5.2, "translateX(-5px)"), (5.27, "translateX(3px)"),
                                     (5.32, "translateX(0)"), (9.1, "translateX(6px)"), (9.16, "translateX(0)")], "transform"))
    css.append(f".gl{{opacity:0;animation:gl {T}s steps(1,end) infinite}}")
    css.append(f".fin{{visibility:hidden;animation:hfin {T}s steps(1,end) infinite}}")
    css.append(f".jolt{{animation:jolt {T}s steps(1,end) infinite}}")
    # subtitle typed after the name resolves
    sub_pre, sub = "> ", "reverse engineering · cheat development · cyber security"
    sfs = 17
    scw = sfs * 0.6
    n_all = len(sub_pre) + len(sub)
    sx0 = cx - n_all * scw / 2
    sy = y0 + 6 * lh + 30
    t0 = F * dt + 0.5
    t1 = t0 + len(sub) * 0.035
    css.append(typing_kf("ty", T, t0, t1, len(sub), len(sub) * scw))
    css.append(f".ty{{animation:ty {T}s steps(1,end) infinite}}")
    css.append(f"@keyframes bl{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}.cur{{animation:bl 1s steps(1,end) infinite}}")
    css.append(f"@keyframes scan{{0%{{transform:translateY(-80px)}}100%{{transform:translateY({H}px)}}}}.scan{{animation:scan 4.5s linear infinite}}")
    sub_x = xlist(sx0 + len(sub_pre) * scw, len(sub), scw)
    cover_x = sx0 + len(sub_pre) * scw
    inner = f'''
<defs>
  <linearGradient id="ng" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
  <linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <pattern id="crt" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity=".35"/></pattern>
  <clipPath id="clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10"/></clipPath>
</defs>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<text x="24" y="30" font-family="{MONO}" font-size="12" fill="{DIM}">APT-Lucky</text>
<text x="{W - 24}" y="30" text-anchor="end" font-family="{MONO}" font-size="12" fill="{DIM}">0x4C55434B59</text>
<g font-family="{MONO}" font-size="{fs}" text-anchor="middle" xml:space="preserve">
  {"".join(rows)}
  <g class="fin"><g class="jolt" fill="url(#ng)">{final}</g>
    <g class="gl" fill="{RED}" transform="translate(-4 1)">{final}</g>
    <g class="gl" fill="{CYAN}" transform="translate(4 -1)">{final}</g></g>
</g>
<g font-family="{MONO}" font-size="{sfs}" xml:space="preserve">
  <text x="{sx0:.1f}" y="{sy}" fill="{GREEN}">{esc(sub_pre)}</text>
  <text x="{sub_x}" y="{sy}" fill="{FG}">{esc(sub)}</text>
  <g class="ty"><rect x="{cover_x:.1f}" y="{sy - sfs}" width="{W}" height="{sfs + 8}" fill="{BG}"/>
    <rect class="cur" x="{cover_x:.1f}" y="{sy - sfs + 3}" width="{scw:.1f}" height="{sfs + 2}" fill="{GREEN}"/></g>
</g>
<g clip-path="url(#clip)"><rect class="scan" width="{W}" height="80" fill="url(#sg)"/><rect width="{W}" height="{H}" fill="url(#crt)"/></g>
'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>{"".join(css)}</style>{inner}</svg>
'''


# ---------------------------------------------------------------- donut + neofetch
def donut_frame(A, B, W=80, H=22):
    out, zb = [" "] * (W * H), [0.0] * (W * H)
    j = 0.0
    while j < 6.28:
        i = 0.0
        while i < 6.28:
            c, d, e, f = math.sin(i), math.cos(j), math.sin(A), math.sin(j)
            g, h, l = math.cos(A), math.cos(j) + 2, math.cos(i)
            m, n = math.cos(B), math.sin(B)
            D = 1 / (c * h * e + f * g + 5)
            t = c * h * g - f * e
            x = int(40 + 30 * D * (l * h * m - t * n))
            y = int(12 + 15 * D * (l * h * n + t * m))
            o = x + W * y
            N = int(8 * ((f * e - c * d * g) * m - c * d * e - f * g - l * d * n))
            if 0 < y < H and 0 < x < W and D > zb[o]:
                zb[o] = D
                out[o] = ".,-~:;=!*#$@"[N if N > 0 else 0]
            i += 0.02
        j += 0.07
    return ["".join(out[r * W:(r + 1) * W]) for r in range(H)]


def neofetch():
    W, H = 960, 400
    N, T = 96, 6.4
    fs, lh = 13, 14
    cw = fs * 0.6
    c0, c1, r0, r1 = 16, 64, 1, 22  # crop of the 80x22 donut grid (donut spans cols 17-62)
    ox, oy = 34, 96
    frames = []
    for k in range(N):
        A = 4 * math.pi * k / N
        B = 2 * math.pi * k / N
        rows = donut_frame(A, B)[r0:r1]
        lines = "".join(f'<tspan x="{ox}" y="{oy + i * lh}">{esc(r[c0:c1])}</tspan>' for i, r in enumerate(rows))
        frames.append(f'<text class="d" style="animation-delay:{k * T / N - T:.3f}s">{lines}</text>')
    css = [f".d{{visibility:hidden;animation:dn {T}s steps(1,end) infinite}}",
           f"@keyframes dn{{0%{{visibility:visible}}{100 / N:.4f}%{{visibility:hidden}}100%{{visibility:hidden}}}}"]
    # info block, lines appear one after another
    info = [
        ("title", ""),
        ("rule", ""),
        ("Focus", "reverse engineering"),
        ("", "cheat development"),
        ("", "cyber security"),
        ("Also", "game modding, iOS and macOS apps"),
        ("Langs", "C++  C  C#  Python  Rust  Swift"),
        ("Tools", "IDA  Ghidra  x64dbg  Cheat Engine  dnSpy"),
        ("Engines", "Unity  Unreal Engine 5"),
        ("GitHub", "since 2024"),
    ]
    ix, iy, ilh = 470, 100, 25
    items = []
    for n, (k, v) in enumerate(info):
        y = iy + n * ilh
        delay = 0.4 + n * 0.18
        if k == "title":
            body = f'<tspan fill="{GREEN}">lucky</tspan><tspan fill="{FG}">@</tspan><tspan fill="{PURPLE}">APT-Lucky</tspan>'
        elif k == "rule":
            body = f'<tspan fill="{DIM}">{"-" * 15}</tspan>'
        else:
            body = f'<tspan fill="{PURPLE}">{esc(k.ljust(9))}</tspan><tspan fill="{FG}">{esc(v)}</tspan>'
        items.append(f'<text class="in" style="animation-delay:{delay:.2f}s" x="{ix}" y="{y}">{body}</text>')
    css.append("@keyframes in{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}"
               ".in{opacity:0;animation:in .35s ease-out forwards}")
    by = iy + len(info) * ilh + 12
    swatches = [RED, GREEN, YELLOW, BLUE, PURPLE, CYAN, FG, DIM]
    blocks = "".join(f'<rect class="in" style="animation-delay:{0.4 + len(info) * 0.18 + i * 0.05:.2f}s" x="{ix + i * 30}" y="{by}" width="26" height="16" fill="{c}"/>'
                     for i, c in enumerate(swatches))
    css.append(f"@keyframes bl{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}.cur{{animation:bl 1s steps(1,end) infinite}}")
    inner = f'''
<defs><linearGradient id="dg" gradientUnits="userSpaceOnUse" x1="{ox}" y1="{oy - 10}" x2="{ox + (c1 - c0) * cw}" y2="{oy + (r1 - r0) * lh}">
<stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient></defs>
<g font-family="{MONO}" font-size="15" xml:space="preserve">
<text x="24" y="66"><tspan fill="{GREEN}">lucky@APT-Lucky</tspan><tspan fill="{FG}">:</tspan><tspan fill="{BLUE}">~</tspan><tspan fill="{FG}">$ neofetch</tspan></text>
{"".join(items)}
{blocks}
<rect class="cur" x="{ix}" y="{by + 34}" width="9" height="17" fill="{GREEN}"/>
</g>
<g font-family="{MONO}" font-size="{fs}" fill="url(#dg)" xml:space="preserve">{"".join(frames)}</g>
'''
    return window(W, H, "lucky@APT-Lucky: ~", inner, "".join(css))


# ---------------------------------------------------------------- terminal session
def terminal():
    W, T = 960, 17.0
    fs, lh = 15, 25
    cw = fs * 0.6
    x0, y0 = 24, 66
    prompt = [("lucky@apt", GREEN), (":", FG), ("~", BLUE), ("$ ", FG)]
    plen = sum(len(s) for s, _ in prompt)
    script = [
        ("cmd", "scan --attach game.exe --type i32 --value 100"),
        ("out", [("[*] ", DIM), ("attached to game.exe (pid 7240)", FG)]),
        ("out", [("[*] ", DIM), ("first scan .......... ", FG), ("48 213 hits", YELLOW)]),
        ("cmd", "next --value 87"),
        ("out", [("[*] ", DIM), ("narrowing ........... ", FG), ("312 hits", YELLOW)]),
        ("cmd", "next --value 64"),
        ("out", [("[+] ", GREEN), ("1 hit  ", FG), ("0x1F4A2C3B9E8", PURPLE), ("  (health)", DIM)]),
        ("cmd", "freeze 0x1F4A2C3B9E8 100"),
        ("out", [("[+] ", GREEN), ("value locked. have fun.", FG)]),
        ("cmd", ""),
    ]
    H = y0 + len(script) * lh + 10
    css = [f"@keyframes bl{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}",
           ".cb{animation:bl 1s steps(1,end) infinite}"]
    parts = []
    t = 0.6
    for n, (kind, data) in enumerate(script):
        y = y0 + n * lh
        name = f"a{n}"
        if kind == "cmd":
            # prompt appears, command is typed behind a sliding cover that carries the cursor
            css.append(keyframes(name, T, [(0, 0), (t, 1), (T - 0.4, 0)], "opacity"))
            pr = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in prompt)
            cx = x0 + plen * cw
            typed = ""
            if data:
                t0, t1 = t + 0.25, t + 0.25 + len(data) * 0.045
                css.append(typing_kf(f"t{n}", T, t0, t1, len(data), len(data) * cw))
                typed = f'<text x="{xlist(cx, len(data), cw)}" y="{y}" fill="{FG}">{esc(data)}</text>'
                end_t = t1 + 0.35
            else:
                assert t < T - 1, t  # last prompt needs time on screen
                t0 = t1 = t
                end_t = T
            # cursor only shows while this line is the active one
            css.append(keyframes(f"c{n}", T, [(0, 0), (t, 1), (end_t, 0)], "opacity"))
            cover = (f'<g style="animation:t{n} {T}s steps(1,end) infinite">' if data else "<g>") + \
                    (f'<rect x="{cx:.1f}" y="{y - fs - 2}" width="{W}" height="{lh}" fill="{BG}"/>' if data else "") + \
                    f'<g style="opacity:0;animation:c{n} {T}s steps(1,end) infinite"><rect class="cb" x="{cx:.1f}" y="{y - fs + 2}" width="{cw:.1f}" height="{fs + 3}" fill="{GREEN}"/></g>' + "</g>"
            parts.append(f'<g style="opacity:0;animation:{name} {T}s steps(1,end) infinite">'
                         f'<text x="{xlist(x0, plen, cw)}" y="{y}">{pr}</text>{typed}{cover}</g>')
            t = end_t
        else:
            css.append(keyframes(name, T, [(0, 0), (t, 1), (T - 0.4, 0)], "opacity"))
            text = "".join(s for s, _ in data)
            spans = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in data)
            parts.append(f'<text style="opacity:0;animation:{name} {T}s steps(1,end) infinite" x="{xlist(x0, len(text), cw)}" y="{y}">{spans}</text>')
            t += 0.45
    inner = f'<g font-family="{MONO}" font-size="{fs}" xml:space="preserve">{"".join(parts)}</g>'
    return window(W, H, "lucky@apt: ~/scan", inner, "".join(css))


# ---------------------------------------------------------------- footer wave
def footer():
    W, H = 960, 64
    fs = 16
    cw = fs * 0.6
    unit = "·.¸¸.·´¯`"
    n = math.ceil(W / (len(unit) * cw)) + 2
    line = unit * n
    period = len(unit) * cw
    css = (f"@keyframes wv{{from{{transform:translateX(0)}}to{{transform:translateX(-{period:.1f}px)}}}}"
           f".wv{{animation:wv 1.6s linear infinite}}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>{css}</style>
<defs><linearGradient id="mg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
<stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m"><rect width="{W}" height="{H}" fill="url(#mg)"/></mask></defs>
<g mask="url(#m)"><text class="wv" x="{xlist(0, len(line), cw)}" y="38" font-family="{MONO}" font-size="{fs}" fill="{PURPLE}" xml:space="preserve">{esc(line)}</text></g>
</svg>
'''


files = {"header.svg": header(), "neofetch.svg": neofetch(), "terminal.svg": terminal(), "footer.svg": footer()}
for name, svg in files.items():
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(svg)
    print(name, len(svg.encode()) // 1024, "KB")
