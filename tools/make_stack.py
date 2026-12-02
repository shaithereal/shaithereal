"""Writes assets/stack.svg: the tech stack as floating 3D tiles (SMIL animation, plays in a README <img>).

Icon art: skillicons.dev (MIT, see assets/licenses) and, for Hugging Face and ONNX, Simple Icons (CC0).
Usage: python tools/make_stack.py <folder with skill_<id>.svg and si_<id>.svg> assets/stack.svg
"""
import re
import sys
import xml.dom.minidom as minidom
from pathlib import Path

# (source id, label, accent colour). "si:" = Simple Icons path drawn on a skillicons-style tile.
TILES = [
    ("python", "Python", "#3776AB"), ("pytorch", "PyTorch", "#EE4C2C"), ("si:huggingface", "Hugging Face", "#FFD21E"),
    ("fastapi", "FastAPI", "#009688"), ("si:onnx", "ONNX", "#7FB2FF"), ("js", "JavaScript", "#F7DF1E"),
    ("html", "HTML", "#E34F26"), ("css", "CSS", "#1572B6"), ("git", "Git", "#F05032"),
    ("github", "GitHub", "#FFFFFF"), ("vscode", "VS Code", "#007ACC"), ("windows", "Windows", "#0078D4"),
]
COLS, S, CELL_W, CELL_H, PAD_X, PAD_Y = 6, 84, 124, 160, 28, 30
W, H = PAD_X * 2 + COLS * CELL_W, PAD_Y + 2 * CELL_H + 6
DEPTH, R = 9, 20  # tile thickness and corner radius
FLOAT = 3.2  # seconds per bob
FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


def icon_svg(src: Path, ident: str, prefix: str) -> str:
    """The icon as a 256x256 <svg> fragment with its ids prefixed, so twelve icons can share one file."""
    if ident.startswith("si:"):
        name, colour = ident[3:], next(c for i, _, c in TILES if i == ident)
        path = re.search(r'<path d="([^"]+)"', (src / f"si_{name}.svg").read_text(encoding="utf-8")).group(1)
        return ('<svg viewBox="0 0 256 256"><rect width="256" height="256" fill="#242938" rx="60"/>'
                f'<path transform="translate(52 52) scale(6.3333)" fill="{colour}" d="{path}"/></svg>')
    doc = minidom.parseString((src / f"skill_{ident}.svg").read_text(encoding="utf-8").strip())
    inner = [e for e in doc.getElementsByTagName("svg") if e.getAttribute("width") == "256"]
    assert len(inner) == 1, f"{ident}: expected one 256px icon"
    xml = inner[0].toxml()
    assert "<script" not in xml.lower() and not re.search(r"\son\w+=", xml), f"{ident}: unexpected script"
    for old in set(re.findall(r'\bid="([^"]+)"', xml)):
        new = f"{prefix}-{old}"
        xml = xml.replace(f'id="{old}"', f'id="{new}"').replace(f"url(#{old})", f"url(#{new})")
        xml = xml.replace(f'href="#{old}"', f'href="#{new}"')
    return xml


def nest(fragment: str, x: float, y: float) -> str:
    """Place a 256x256 icon <svg> at (x, y), S px wide."""
    return re.sub(r"^<svg\b[^>]*>", f'<svg x="{x}" y="{y}" width="{S}" height="{S}" viewBox="0 0 256 256" fill="none">',
                  fragment, count=1)


def tile(i: int, src: Path) -> str:
    ident, label, accent = TILES[i]
    row, col = divmod(i, COLS)
    x = PAD_X + col * CELL_W + (CELL_W - S) / 2
    y = PAD_Y + row * CELL_H
    cx = x + S / 2
    phase = f"-{i * 0.27:.2f}s"  # a wave runs along the rows
    ease = 'calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"'
    bob = f'dur="{FLOAT}s" begin="{phase}" repeatCount="indefinite" {ease}'
    k = 0.05 + (i % COLS) * 0.035 + row * 0.02  # glare sweeps left to right, row by row
    glare_t = f"0;{k:.3f};{k + 0.16:.3f};1"
    return f"""
  <clipPath id="c{i}"><rect x="{x}" y="{y}" width="{S}" height="{S}" rx="{R}"/></clipPath>
  <ellipse cx="{cx}" cy="{y + S + DEPTH + 6}" rx="40" ry="11" fill="{accent}" opacity="0.32" filter="url(#b8)">
    <animate attributeName="opacity" values="0.32;0.14;0.32" {bob}/>
  </ellipse>
  <ellipse cx="{cx}" cy="{y + S + DEPTH + 10}" rx="33" ry="6" fill="#000" opacity="0.55" filter="url(#b4)">
    <animate attributeName="rx" values="33;26;33" {bob}/>
    <animate attributeName="opacity" values="0.55;0.3;0.55" {bob}/>
  </ellipse>
  <text x="{cx}" y="{y + S + DEPTH + 38}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="600" fill="#d6cff5">{label}</text>
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" {bob}/>
    <rect x="{x}" y="{y + DEPTH}" width="{S}" height="{S}" rx="{R}" fill="url(#side)"/>
    <rect x="{x + 0.75}" y="{y + DEPTH + 0.75}" width="{S - 1.5}" height="{S - 1.5}" rx="{R}" fill="none" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.5"/>
    {nest(icon_svg(src, ident, f"t{i}"), x, y)}
    <path clip-path="url(#c{i})" fill="url(#gloss)" d="M{x},{y + S * 0.5} L{x},{y} L{x + S},{y} L{x + S},{y + S * 0.42} Q{cx},{y + S * 0.58} {x},{y + S * 0.5} Z"/>
    <g clip-path="url(#c{i})">
      <polygon points="{x - 52},{y + S + 10} {x - 34},{y + S + 10} {x - 6},{y - 10} {x - 24},{y - 10}" fill="#fff" opacity="0.32">
        <animateTransform attributeName="transform" type="translate" dur="6s" repeatCount="indefinite"
          keyTimes="{glare_t}" values="0 0;0 0;{S + 70} 0;{S + 70} 0"/>
      </polygon>
    </g>
    <rect x="{x + 1}" y="{y + 1}" width="{S - 2}" height="{S - 2}" rx="{R - 1}" fill="none" stroke="url(#bevel)" stroke-width="2"/>
  </g>"""


def svg(src: Path) -> str:
    tiles = "".join(tile(i, src) for i in range(len(TILES)))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Tech stack: {', '.join(t[1] for t in TILES)}">
  <title>Tech stack</title>
  <!-- Icons: skillicons.dev (MIT, (c) 2022 tandpfun) and Simple Icons (CC0). Logos are trademarks of their owners. -->
  <defs>
    <linearGradient id="panel" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#1c2140"/><stop offset="1" stop-color="#151729"/></linearGradient>
    <linearGradient id="side" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2a2e45"/><stop offset="1" stop-color="#07080d"/></linearGradient>
    <linearGradient id="gloss" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.26"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <linearGradient id="bevel" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.5"/><stop offset="0.45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.45"/></linearGradient>
    <filter id="b4" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="4"/></filter>
    <filter id="b8" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="8"/></filter>
  </defs>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#panel)" stroke="#33395e"/>
  {tiles}
</svg>
"""


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.write_text(svg(src), encoding="utf-8", newline="\n")
    minidom.parse(str(out))  # fail loudly on broken XML
    print("wrote", out, out.stat().st_size, "bytes")
