"""Writes assets/header.svg: a car drifts across, smoke rolls in, name and bio emerge.

All animation is SMIL on one 10 s loop (keyTimes are fractions of it), so every part stays in sync
and it plays inside a GitHub README <img>.
Usage: python tools/make_header.py assets/header.svg
"""
import random
import sys
import xml.dom.minidom as minidom
from pathlib import Path

T = 10  # seconds per loop
CROSS = 0.34  # the car crosses the screen in the first 34% of the loop
W, H = 1000, 260
NAME = "therealshai"
BIO = "Building MindBridge \U0001F9E0 | safety-first, on-device AI | Python · PyTorch · NLP for Indian languages"
ROAD = "M -200 200 C 200 205, 600 185, 1200 200"  # car origin (wheel contact) follows this
X0, X1 = -200, 1200
REAR, FRONT = -58, 60  # wheel centres, car-local x
FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

random.seed(7)


def kt(*times):
    return ";".join(f"{t:.4f}" for t in times)


def anim(attr, times, values):
    assert times[0] == 0 and times[-1] == 1 and all(a < b for a, b in zip(times, times[1:])), times
    return (f'<animate attributeName="{attr}" dur="{T}s" repeatCount="indefinite" '
            f'keyTimes="{kt(*times)}" values="{";".join(str(v) for v in values)}"/>')


def passes(x):
    """Loop fraction at which the rear wheel passes world x."""
    return CROSS * (x - REAR - X0) / (X1 - X0)


def road_y(x):
    # y of the cubic road at roughly this x (x is near-linear in t for this curve)
    t = (x - X0) / (X1 - X0)
    p = [200, 205, 185, 200]
    return (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t ** 2 * p[2] + t ** 3 * p[3]


def puffs():
    out = []
    for x in range(20, 990, 32):
        k = passes(x)
        central = 260 < x < 740
        life = 0.32 if central else 0.24
        for _ in range(4):
            cx = x + random.uniform(-16, 16)
            cy = road_y(x) - 12 + random.uniform(-5, 5)
            r_end = random.uniform(60, 95) if central else random.uniform(38, 60)
            rise = random.uniform(40, 90)
            peak = random.uniform(0.8, 0.95)
            t = [0, k, k + 0.012, k + life, 1]
            out.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="#e9e6f5" opacity="0">'
                + anim("opacity", t, [0, 0, peak, 0, 0])
                + anim("r", t, [4, 4, 8, f"{r_end:.1f}", 4])
                + anim("cy", t, [f"{cy:.1f}", f"{cy:.1f}", f"{cy:.1f}", f"{cy - rise:.1f}", f"{cy:.1f}"])
                + "</circle>")
    return "\n    ".join(out)


# Car, side view facing right. Origin = ground under the car's middle; y is negative upwards.
BODY = ("M96,-16 L97,-26 Q96,-33 88,-35 L46,-42 Q40,-43 36,-46 L14,-60 Q8,-63 -2,-63 L-30,-62 Q-38,-61 -44,-56 "
        "L-64,-45 L-88,-43 Q-95,-42 -96,-36 L-97,-22 Q-97,-16 -92,-15 L-81,-15 A23,23 0 0 1 -35,-15 "
        "L37,-15 A23,23 0 0 1 83,-15 L93,-15 Q96,-15 96,-16 Z")
WINDOW = "M33,-45 L14,-57 Q9,-59.5 1,-59.5 L-29,-58.8 Q-35,-58 -40,-54 L-57,-46 Z"
DARK = "#1d1f30"

CAR_DEFS = f"""
    <linearGradient id="paint" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/><stop offset="0.35" stop-color="#f1eff9"/>
      <stop offset="0.7" stop-color="#c9c4de"/><stop offset="1" stop-color="#8f8aac"/>
    </linearGradient>
    <linearGradient id="glass" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#3a3f66"/><stop offset="1" stop-color="#111325"/></linearGradient>
    <linearGradient id="rim" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#9aa0b8"/></linearGradient>
    <linearGradient id="underShade" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.28"/></linearGradient>
    <linearGradient id="flame" x1="1" x2="0" y1="0" y2="0"><stop offset="0" stop-color="#7dd3fc"/><stop offset="0.35" stop-color="#fde047"/><stop offset="1" stop-color="#f97316" stop-opacity="0"/></linearGradient>
    <clipPath id="bodyClip"><path d="{BODY}"/></clipPath>
    <clipPath id="windowClip"><path d="{WINDOW}"/></clipPath>
    <filter id="lamp" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="3"/></filter>
    <filter id="carShadow" x="-20%" y="-300%" width="140%" height="700%"><feGaussianBlur stdDeviation="2.5"/></filter>"""

CAR = f"""
      <ellipse cx="0" cy="0" rx="100" ry="5" fill="#000" opacity="0.55" filter="url(#carShadow)"/>
      <path d="M{REAR - 22},-15 A22,22 0 0 1 {REAR + 22},-15 Z" fill="#07080d"/>
      <path d="M{FRONT - 22},-15 A22,22 0 0 1 {FRONT + 22},-15 Z" fill="#07080d"/>
      <path d="{BODY}" fill="url(#paint)"/>
      <g clip-path="url(#bodyClip)">
        <rect x="-100" y="-45" width="200" height="5" fill="#fff" opacity="0.55"/>
        <rect x="-100" y="-30" width="200" height="3.6" fill="#a855f7"/>
        <rect x="-100" y="-25.2" width="200" height="1.2" fill="#c084fc"/>
        <rect x="-100" y="-24" width="200" height="12" fill="url(#underShade)"/>
        <rect x="-35" y="-19.5" width="72" height="4.5" fill="#23253a"/>
        <g fill="none" stroke="#6f6a8c" stroke-width="1" opacity="0.75">
          <path d="M35,-44 Q33,-30 31,-17"/><path d="M-36,-50 Q-37,-33 -38,-17"/>
        </g>
      </g>
      <path d="{WINDOW}" fill="url(#glass)"/>
      <g clip-path="url(#windowClip)">
        <polygon points="-22,-60 -8,-60 -28,-44 -42,-44" fill="#fff" opacity="0.16"/>
        <polygon points="12,-60 19,-60 0,-44 -7,-44" fill="#fff" opacity="0.12"/>
      </g>
      <path d="M-7,-59.5 L-11,-45.5" stroke="#e3e0f0" stroke-width="4.5" stroke-linecap="round"/>
      <rect x="-31" y="-40" width="9" height="2.2" rx="1.1" fill="#8a86a3"/>
      <path d="M30,-47 Q33,-52 39,-50 L38,-46 Z" fill="{DARK}"/>
      <path d="M30,-30 L36,-30 L34,-24 L28,-24 Z" fill="#23253a"/>
      <rect x="-101" y="-53" width="24" height="3.2" rx="1.2" fill="{DARK}"/>
      <rect x="-90" y="-50" width="3" height="7" fill="{DARK}"/>
      <path d="M72,-15 L99,-15 L99,-12.5 L76,-12.5 Z" fill="{DARK}"/>
      <path d="M-96,-15 L-80,-15 L-82,-12.5 L-95,-12.5 Z" fill="{DARK}"/>
      <circle cx="95" cy="-30" r="6" fill="#ffe9a3" opacity="0.6" filter="url(#lamp)"/>
      <path d="M84,-33.5 L94.5,-31 L94,-27.5 L83,-30 Z" fill="#fffbe0"/>
      <circle cx="-98" cy="-32" r="5" fill="#ff2d55" opacity="0.55" filter="url(#lamp)"/>
      <path d="M-97.5,-34 L-91,-35.5 L-91,-30.5 L-97.5,-29.5 Z" fill="#ff2d55"/>
      <path d="M-98,-20.5 Q-110,-19 -120,-18 Q-110,-16.5 -98,-15.6 Z" fill="url(#flame)" opacity="0">
        <animate attributeName="opacity" values="0;0.95;0.1;0.8;0;0" dur="0.45s" repeatCount="indefinite"/>
      </path>
      <ellipse cx="-97" cy="-18" rx="2" ry="2.2" fill="#555a70"/>"""


def wheel(x):
    spokes = "".join(f'<rect x="-1.7" y="-11" width="3.4" height="8.5" rx="1.2" transform="rotate({a})"/>'
                     for a in range(0, 360, 72))
    return f"""
      <g transform="translate({x},-17)">
        <circle r="17" fill="#121319"/>
        <circle r="15.6" fill="none" stroke="#2b2d3b" stroke-width="2.2"/>
        <circle r="11.8" fill="#23253a"/>
        <rect x="-10" y="-4.5" width="4.2" height="9" rx="1.6" fill="#e11d48" transform="rotate(-40)"/>
        <g fill="url(#rim)">{spokes}
          <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="0.25s" repeatCount="indefinite"/>
        </g>
        <circle r="11.8" fill="none" stroke="#e6e8f2" stroke-width="1.6"/>
        <circle r="3.4" fill="#e6e8f2"/><circle r="1.4" fill="#5b5f78"/>
      </g>"""


def text_block():
    # The smoke cloud thickens as the car passes the middle, then thins while the text sharpens.
    cloud = []
    for _ in range(34):
        cx, cy, r = random.uniform(140, 860), random.uniform(92, 172), random.uniform(42, 78)
        k = passes(cx)  # billows in as the car passes
        t = [0, k, k + 0.04, 0.33, 0.47, 1]
        cloud.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.5:.1f}" fill="#e9e6f5" opacity="0">'
                     + anim("opacity", t, [0, 0, 0.78, 0.78, 0, 0])
                     + anim("r", t, [f"{r * 0.5:.1f}", f"{r * 0.5:.1f}", f"{r:.1f}", f"{r * 1.1:.1f}", f"{r * 1.25:.1f}", f"{r * 0.5:.1f}"])
                     + "</circle>")
    name_t = [0, 0.28, 0.42, 0.93, 0.985, 1]
    bio_t = [0, 0.36, 0.50, 0.93, 0.985, 1]
    blur = lambda ts: anim("stdDeviation", [0, ts[1], ts[2], 1], [16, 16, 0, 0])
    return f"""
  <filter id="nameBlur" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="16">{blur(name_t)}</feGaussianBlur></filter>
  <filter id="bioBlur" x="-20%" y="-100%" width="140%" height="300%"><feGaussianBlur stdDeviation="16">{blur(bio_t)}</feGaussianBlur></filter>
  <g filter="url(#soft)">
    {"".join(cloud)}
  </g>
  <g opacity="0">
    {anim("opacity", name_t, [0, 0, 1, 1, 0, 0])}
    <text x="500" y="122" text-anchor="middle" font-family="{FONT}" font-size="76" font-weight="800" fill="#a855f7" filter="url(#glow)">{NAME}</text>
    <text x="500" y="122" text-anchor="middle" font-family="{FONT}" font-size="76" font-weight="800" fill="#ffffff" filter="url(#nameBlur)">{NAME}</text>
  </g>
  <g opacity="0">
    {anim("opacity", bio_t, [0, 0, 1, 1, 0, 0])}
    <text x="500" y="160" text-anchor="middle" font-family="{FONT}" font-size="18" font-weight="600" fill="#e7defa" filter="url(#bioBlur)">{BIO}</text>
  </g>"""


def svg():
    # Side view can't show yaw directly: a small body roll plus a horizontal squeeze (the car turned
    # sideways, so it looks shorter) reads as sliding tail-out.
    keys = kt(0, 0.05, 0.12, 0.2, 0.28, CROSS, 1)
    roll = (f'<animateTransform attributeName="transform" type="rotate" dur="{T}s" repeatCount="indefinite" '
            f'keyTimes="{keys}" values="0 0 0;3 0 0;-2 0 0;3 0 0;-1 0 0;0 0 0;0 0 0"/>')
    yaw = (f'<animateTransform attributeName="transform" type="scale" dur="{T}s" repeatCount="indefinite" '
           f'keyTimes="{keys}" values="1 1;0.82 1;0.88 1;0.8 1;0.86 1;1 1;1 1"/>')
    skid = (f'<path d="M -200 202 C 200 207, 600 187, 1200 202" fill="none" stroke="#05060b" stroke-width="4" '
            f'stroke-linecap="round" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="100" opacity="0.7">'
            + anim("stroke-dashoffset", [0, CROSS, 1], [100, 0, 0])
            + anim("opacity", [0, 0.01, 0.8, 0.95, 1], [0.7, 0.7, 0.7, 0, 0]) + "</path>")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{NAME}: {BIO}">
  <title>{NAME}</title>
  <defs>
    <linearGradient id="sky" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" stop-color="#2e3f88"/><stop offset="0.5" stop-color="#4d3f8c"/><stop offset="1" stop-color="#7d4b7c"/>
    </linearGradient>
    <filter id="soft" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="6"/></filter>
    <filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>{CAR_DEFS}
  </defs>
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <path d="{ROAD} L 1200 {H} L -200 {H} Z" fill="#0d1117" opacity="0.85"/>
  {skid}
  <g filter="url(#soft)">
    {puffs()}
  </g>
  {text_block()}
  <g>
    <animateMotion dur="{T}s" repeatCount="indefinite" path="{ROAD}" rotate="auto" keyPoints="0;1;1" keyTimes="0;{CROSS};1" calcMode="linear"/>
    <g>
      {roll}
      <g>
        {yaw}{CAR}{wheel(REAR)}{wheel(FRONT)}
      </g>
    </g>
  </g>
</svg>
"""


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.write_text(svg(), encoding="utf-8", newline="\n")
    minidom.parse(str(out))  # fail loudly on broken XML
    print("wrote", out, out.stat().st_size, "bytes")
