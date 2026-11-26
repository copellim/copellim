"""Builds the GitHub profile README and its header (python3 scripts/build.py, no
dependencies): a Gosper glider gun, the first Game of Life pattern
found to grow forever (1970). The gun sits top right and fires a glider every 30
generations down-left across the header; the name sits in the empty top-left corner.

The plane is unbounded: cells are simulated well beyond the visible window and only the
window is drawn. Once the stream has crossed the whole window, what is visible repeats
exactly every 30 generations, so 30 frames loop with no seam. The script checks that.
"""
import html
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent
SERIF = "Georgia,'Iowan Old Style','Palatino Linotype',serif"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
CELL, COLS, ROWS = 8, 107, 34
PERIOD_GENS, SECONDS_PER_GEN = 30, 0.11
MARGIN = 40  # cells simulated outside the window, so gliders leave cleanly

GUN = [
    (24, 0), (22, 1), (24, 1),
    (12, 2), (13, 2), (20, 2), (21, 2), (34, 2), (35, 2),
    (11, 3), (15, 3), (20, 3), (21, 3), (34, 3), (35, 3),
    (0, 4), (1, 4), (10, 4), (16, 4), (20, 4), (21, 4),
    (0, 5), (1, 5), (10, 5), (14, 5), (16, 5), (17, 5), (22, 5), (24, 5),
    (10, 6), (16, 6), (24, 6), (11, 7), (15, 7), (12, 8), (13, 8),
]
GUN_LEFT, GUN_TOP = COLS - 36 - 3, 2  # mirrored so the stream heads down-left

# (repo, description, stack, live URL or None)
PROJECTS = [
    ("hushfill", "Desktop PDF filler (Electron): forms, blank lines, signatures, fields recognised on-device.", "TypeScript · Electron", None),
    ("news-hub", "Personal reader for tech news and ML papers, with LLM summaries and paper screening.", "Next.js · Vercel · Claude", None),
    ("skirmish-grid", "Turn-based tactics on the 3.5 SRD: a pure deterministic engine, 689 tests citing each rule.", "TypeScript · Expo", None),
    ("sillabe", "An Italian reading game for children learning their letters: no scores, no penalties, help that fades as confidence grows.", "Next.js · TypeScript", "https://sillabe.michelecopelli.it"),
]
# The fifth card sits alone and centred under the grid. GitHub drops style attributes but
# keeps width on a cell. GitHub sizes cells as border-box, and on the desktop profile page
# (1280 px and wider) a grid card is 423 px; on narrower screens the grid shrinks and this
# card stays a little wider, and on a phone it takes the whole row.
EXTRA = ("droplet-game", "A calm educational game that follows a water droplet through the water cycle.", "Phaser 3 · TypeScript", "https://goccia.michelecopelli.it")
EXTRA_WIDTH = 423


def step(alive: set[tuple[int, int]]) -> set[tuple[int, int]]:
    counts: dict[tuple[int, int], int] = {}
    for x, y in alive:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx or dy:
                    counts[(x + dx, y + dy)] = counts.get((x + dx, y + dy), 0) + 1
    born = {k for k, c in counts.items() if c == 3 or (c == 2 and k in alive)}
    return {(x, y) for x, y in born if -MARGIN <= x < COLS + MARGIN and -MARGIN <= y < ROWS + MARGIN}


def visible(alive: set[tuple[int, int]]) -> frozenset[tuple[int, int]]:
    return frozenset((x, y) for x, y in alive if 0 <= x < COLS and 0 <= y < ROWS)


def steady_frames() -> list[frozenset[tuple[int, int]]]:
    alive = {(GUN_LEFT + 35 - x, GUN_TOP + y) for x, y in GUN}
    history = []
    for _ in range(600):
        history.append(visible(alive))
        alive = step(alive)
    start = len(history) - 2 * PERIOD_GENS
    loop = history[start:start + PERIOD_GENS]
    if loop[0] != history[start + PERIOD_GENS]:
        raise SystemExit("the visible window is not periodic yet: run longer or widen MARGIN")
    return loop


def svg() -> str:
    frames = steady_frames()
    w, h = COLS * CELL, ROWS * CELL
    period = PERIOD_GENS * SECONDS_PER_GEN
    slot = 100 / PERIOD_GENS
    paths = []
    for i, alive in enumerate(frames):
        d = "".join(f"M{x * CELL + 1} {y * CELL + 1}h{CELL - 2}v{CELL - 2}h-{CELL - 2}z" for x, y in sorted(alive))
        paths.append(f'<path class="f" style="animation-delay:{i * SECONDS_PER_GEN:.2f}s" d="{d}"/>')
    dots = "".join(f'<circle cx="{x * CELL + CELL / 2}" cy="{y * CELL + CELL / 2}" r="0.8"/>' for x in range(COLS) for y in range(ROWS))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Michele Copelli, software engineer. A Gosper glider gun fires gliders across the header.">
<style>
.name{{font:600 46px {SERIF};fill:#1f2d22;letter-spacing:-.5px}}
.sub{{font:16px {SANS};fill:#4e6351}}
.note{{font:11px {MONO};fill:#7f9282}}
.dots{{fill:#d3dcd4}}.f{{fill:#4e6351;opacity:0;animation:show {period:.2f}s step-end infinite}}
@keyframes show{{0%{{opacity:1}}{slot:.3f}%{{opacity:0}}100%{{opacity:0}}}}
@media (prefers-color-scheme:dark){{.bg{{fill:#0f1712}}.name{{fill:#e8efe9}}.sub{{fill:#9fb7a3}}.dots{{fill:#223026}}.f{{fill:#7fae88}}.note{{fill:#5d7461}}}}
@media (prefers-reduced-motion:reduce){{.f{{animation:none}}.f:first-of-type{{opacity:1}}}}
</style>
<rect class="bg" width="{w}" height="{h}" rx="16" fill="#f4f7f3"/>
<g class="dots">{dots}</g>
{''.join(paths)}
<text class="name" x="34" y="74">Michele Copelli</text>
<text class="sub" x="36" y="106">Software engineer · AI-assisted development</text>
<text class="note" x="36" y="{h - 18}">Gosper glider gun, 1970 · grows forever</text>
</svg>'''


def readme() -> str:
    def cell(n: str, d: str, s: str, live: str | None, width: str) -> str:
        play = f' · <a href="{live}">play online</a>' if live else ""
        return f'<td width="{width}" valign="top"><a href="https://github.com/copellim/{n}"><b>{n}</b></a><br>{html.escape(d)}<br><sub><code>{s}</code>{play}</sub></td>'

    cells = [cell(*p, "50%") for p in PROJECTS]
    rows = "\n".join("<tr>" + "".join(cells[i:i + 2]) + "</tr>" for i in range(0, len(cells), 2))
    extra = cell(*EXTRA, str(EXTRA_WIDTH))
    return f'''<img src="./header.svg" alt="Michele Copelli, software engineer. A Gosper glider gun fires gliders across the header." width="100%">

Software engineer with more than ten years on .NET backends, Angular and React web apps and Flutter and React Native mobile apps. I now develop with AI coding agents inside a process I built for them: an independent agent checks each analysis, every review finding is verified before it is fixed, and changes are tested on emulators and in the browser.

<table>
{rows}
</table>

<div align="center">
<table>
<tr>{extra}</tr>
</table>
</div>

<sub>Client work stays private. More on <a href="https://michelecopelli.it/en/">michelecopelli.it</a> · <a href="https://www.linkedin.com/in/michele-copelli/">LinkedIn</a></sub>
'''


OUT.mkdir(exist_ok=True)
(OUT / "header.svg").write_text(svg())
(OUT / "README.md").write_text(readme())
print(f"{round((OUT / 'header.svg').stat().st_size / 1024)} KB")
