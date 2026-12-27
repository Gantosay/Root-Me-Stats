import os
import math
import html
import operator
import requests
import time

# Fetch credentials from GitHub Secrets
API_KEY = os.environ.get("ROOTME_API_KEY")
USER_ID = os.environ.get("ROOTME_USER_ID")

SVG_NS = "http://www.w3." + "org/2000/svg"

# All 11 Root-Me Categories (Verified IDs: (English Name, Approx Total))
RUBRIQUE_MAP = {
    "68": ("Web - Server", 97),
    "182": ("Network", 35),
    "18": ("Cryptanalysis", 75),
    "16": ("Web - Client", 42),
    "67": ("Steganography", 24),
    "189": ("App - Script", 33),
    "69": ("Cracking", 70),
    "17": ("Programming", 29),
    "208": ("Forensic", 48),
    "203": ("App - System", 93),
    "70": ("Realist", 62)
}

SVG_DEFS = """
<defs>
  <filter id="neon-cyan" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="3" result="blur" />
    <feMerge>
      <feMergeNode in="blur" />
      <feMergeNode in="SourceGraphic" />
    </feMerge>
  </filter>
  <filter id="neon-green" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="2.5" result="blur" />
    <feMerge>
      <feMergeNode in="blur" />
      <feMergeNode in="SourceGraphic" />
    </feMerge>
  </filter>
  <pattern id="hud-grid" width="32" height="32" patternUnits="userSpaceOnUse">
    <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#0d2238" stroke-width="0.8"/>
    <path d="M 14 16 L 18 16 M 16 14 L 16 18" stroke="#183b5e" stroke-width="1"/>
  </pattern>
  <linearGradient id="bar-grad-cyan" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#005f73" />
    <stop offset="100%" stop-color="#00f0ff" />
  </linearGradient>
  <linearGradient id="bar-grad-green" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#004b23" />
    <stop offset="100%" stop-color="#00ff41" />
  </linearGradient>
  <radialGradient id="radar-fill" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#00ff41" stop-opacity="0.45"/>
    <stop offset="100%" stop-color="#00f0ff" stop-opacity="0.12"/>
  </radialGradient>
</defs>
"""

def get_rootme_data():
    host = "api.www." + "root-me.org"
    url = "https://" + host + "/auteurs/" + str(USER_ID)
    cookies = {"api_key": API_KEY}
    headers = {"User-Agent": "RootMe-Stats-Dashboard/1.0"}

    for attempt in range(3):
        response = requests.get(url, cookies=cookies, headers=headers, timeout=15)
        if response.status_code == 200:
            return response.json()
        if response.status_code == 429:
            wait_time = (attempt + 1) * 15
            print(f"Rate limited (429). Waiting {wait_time}s before retry...")
            time.sleep(wait_time)
            continue
        raise Exception(f"Failed to fetch data from Root-Me API. Status Code: {response.status_code}")

    raise Exception("Failed to fetch data after 3 retries due to Rate Limit (429).")


def get_category_stats(data):
    solved_counts = {name: 0 for name, total in RUBRIQUE_MAP.values()}
    for val in data.get("validations", list()):
        rub_id = str(val.get("id_rubrique", ""))
        if rub_id in RUBRIQUE_MAP:
            cat_name, total = RUBRIQUE_MAP.get(rub_id)
            solved_counts[cat_name] += 1
    return solved_counts

def generate_hud_card(data):
    username = html.escape(str(data.get("nom", "Hacker")))
    score = data.get("score", 0)
    rank = data.get("position", "N/A")
    title = html.escape(str(data.get("rang", "Trainee")).upper())
    solved_count = len(data.get("validations", list()))
    total_challs = sum(total for name, total in RUBRIQUE_MAP.values())
    pct = round((solved_count / total_challs) * 100, 1)

    svg = f"""<svg xmlns="{SVG_NS}" viewBox="0 0 840 210" width="840" height="210">
  {SVG_DEFS}
  <rect width="840" height="210" rx="8" fill="#060c14"/>
  <rect width="840" height="210" rx="8" fill="url(#hud-grid)"/>
  <polygon points="18,10 822,10 830,18 830,192 822,200 18,200 10,192 10,18" fill="none" stroke="#00f0ff" stroke-width="1.5" stroke-opacity="0.7"/>
  <polyline points="10,45 10,18 18,10 65,10" fill="none" stroke="#00f0ff" stroke-width="3" filter="url(#neon-cyan)"/>
  <polyline points="775,200 822,200 830,192 830,165" fill="none" stroke="#00ff41" stroke-width="3" filter="url(#neon-green)"/>
  <rect x="26" y="22" width="788" height="30" fill="#0a192f" stroke="#183b5e" stroke-width="1"/>
  <circle cx="42" cy="37" r="4.5" fill="#00ff41" filter="url(#neon-green)"/>
  <text x="56" y="42" fill="#00ff41" font-family="monospace" font-size="14" font-weight="bold" letter-spacing="1">SYS.TARGET // {username} (RANK: {title})</text>
  <text x="802" y="42" fill="#00f0ff" font-family="monospace" font-size="12" text-anchor="end">STATUS: ONLINE</text>
  <g transform="translate(26, 68)">
    <polygon points="0,0 175,0 185,10 185,112 0,112" fill="#091526" stroke="#00f0ff" stroke-width="1" stroke-opacity="0.6"/>
    <text x="14" y="24" fill="#64748b" font-family="monospace" font-size="11" font-weight="bold">// TOTAL SCORE</text>
    <text x="14" y="68" fill="#00f0ff" font-family="monospace" font-size="28" font-weight="bold" filter="url(#neon-cyan)">{score}</text>
    <text x="14" y="96" fill="#00ff41" font-family="monospace" font-size="11">PTS ACCUMULATED</text>
    <g transform="translate(201, 0)">
      <polygon points="0,0 175,0 185,10 185,112 0,112" fill="#091526" stroke="#00ff41" stroke-width="1" stroke-opacity="0.6"/>
      <text x="14" y="24" fill="#64748b" font-family="monospace" font-size="11" font-weight="bold">// GLOBAL RANK</text>
      <text x="14" y="68" fill="#00ff41" font-family="monospace" font-size="28" font-weight="bold" filter="url(#neon-green)">#{rank}</text>
      <text x="14" y="96" fill="#00f0ff" font-family="monospace" font-size="11">WORLDWIDE POSITION</text>
    </g>
    <g transform="translate(402, 0)">
      <polygon points="0,0 175,0 185,10 185,112 0,112" fill="#091526" stroke="#00f0ff" stroke-width="1" stroke-opacity="0.6"/>
      <text x="14" y="24" fill="#64748b" font-family="monospace" font-size="11" font-weight="bold">// CHALLENGES</text>
      <text x="14" y="68" fill="#e2e8f0" font-family="monospace" font-size="28" font-weight="bold">{solved_count}<tspan font-size="16" fill="#64748b">/{total_challs}</tspan></text>
      <text x="14" y="96" fill="#00ff41" font-family="monospace" font-size="11">FLAGS CAPTURED</text>
    </g>
    <g transform="translate(603, 0)">
      <polygon points="0,0 175,0 185,10 185,112 0,112" fill="#091526" stroke="#00ff41" stroke-width="1" stroke-opacity="0.6"/>
      <text x="14" y="24" fill="#64748b" font-family="monospace" font-size="11" font-weight="bold">// COMPLETION</text>
      <text x="14" y="68" fill="#00f0ff" font-family="monospace" font-size="28" font-weight="bold" filter="url(#neon-cyan)">{pct}%</text>
      <text x="14" y="96" fill="#00ff41" font-family="monospace" font-size="11">SYSTEM BREACHED</text>
    </g>
  </g>
</svg>"""
    with open("card.svg", "w", encoding="utf-8") as f:
        f.write(svg)
def generate_hud_radar(solved_counts):
    cx, cy = 340, 320
    max_r = 195
    cat_list = list(RUBRIQUE_MAP.values())
    n = len(cat_list)

    ticks_svg = ""
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        r1 = max_r + 12
        r2 = max_r + (22 if deg % 15 == 0 else 16)
        x1, y1 = cx + r1 * math.cos(rad), cy + r1 * math.sin(rad)
        x2, y2 = cx + r2 * math.cos(rad), cy + r2 * math.sin(rad)
        col = "#00f0ff" if deg % 15 == 0 else "#183b5e"
        ticks_svg += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="1.2"/>\n'

    rings_svg = ""
    for pct in (25, 50, 75, 100):
        r = max_r * (pct / 100)
        dash = 'stroke-dasharray="4,4"' if pct < 100 else ""
        rings_svg += f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="none" stroke="#183b5e" stroke-width="1" {dash}/>\n'

    axes_svg = ""
    poly_points = list()
    nodes_svg = ""
    labels_svg = ""

    for i, (cat_name, total) in enumerate(cat_list):
        angle = -math.pi / 2 + (2 * math.pi * i / n)
        ax_x = cx + max_r * math.cos(angle)
        ax_y = cy + max_r * math.sin(angle)
        axes_svg += f'<line x1="{cx}" y1="{cy}" x2="{ax_x:.1f}" y2="{ax_y:.1f}" stroke="#122b45" stroke-width="1"/>\n'

        val_pct = min((solved_counts[cat_name] / total), 1.0)
        r_val = max_r * max(val_pct, 0.04)
        px = cx + r_val * math.cos(angle)
        py = cy + r_val * math.sin(angle)
        poly_points.append(f"{px:.1f},{py:.1f}")
        nodes_svg += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="#00f0ff" stroke="#060c14" stroke-width="1.5" filter="url(#neon-cyan)"/>\n'

        lx = cx + (max_r + 48) * math.cos(angle)
        ly = cy + (max_r + 42) * math.sin(angle)
        anchor = "middle"
        if math.cos(angle) > 0.25:
            anchor = "start"
        elif math.cos(angle) < -0.25:
            anchor = "end"

        pct_display = int(round(val_pct * 100))
        labels_svg += f'<text x="{lx:.1f}" y="{ly:.1f}" fill="#e2e8f0" font-family="monospace" font-size="11.5" font-weight="bold" text-anchor="{anchor}">{cat_name}</text>\n'
        labels_svg += f'<text x="{lx:.1f}" y="{ly+14:.1f}" fill="#00ff41" font-family="monospace" font-size="10.5" text-anchor="{anchor}">({pct_display}%)</text>\n'

    points_str = " ".join(poly_points)

    svg = f"""<svg xmlns="{SVG_NS}" viewBox="0 0 680 620" width="680" height="620">
  {SVG_DEFS}
  <rect width="680" height="620" rx="8" fill="#060c14"/>
  <rect width="680" height="620" rx="8" fill="url(#hud-grid)"/>
  <polyline points="14,44 14,14 44,14" fill="none" stroke="#00f0ff" stroke-width="2.5" filter="url(#neon-cyan)"/>
  <polyline points="636,14 666,14 666,44" fill="none" stroke="#00f0ff" stroke-width="2.5" filter="url(#neon-cyan)"/>
  <polyline points="14,576 14,606 44,606" fill="none" stroke="#00ff41" stroke-width="2.5" filter="url(#neon-green)"/>
  <polyline points="636,606 666,606 666,576" fill="none" stroke="#00ff41" stroke-width="2.5" filter="url(#neon-green)"/>
  <text x="340" y="38" fill="#00ff41" font-family="monospace" font-size="15" font-weight="bold" text-anchor="middle" letter-spacing="2" filter="url(#neon-green)">// TACTICAL SKILL RADAR</text>
  <circle cx="{cx}" cy="{cy}" r="{max_r + 28}" fill="none" stroke="#00f0ff" stroke-width="1" stroke-opacity="0.35" stroke-dasharray="18,6,4,6"/>
  {ticks_svg}
  {rings_svg}
  {axes_svg}
  <polygon points="{points_str}" fill="url(#radar-fill)" stroke="#00ff41" stroke-width="2.2" filter="url(#neon-green)"/>
  {nodes_svg}
  {labels_svg}
</svg>"""
    with open("radar.svg", "w", encoding="utf-8") as f:
        f.write(svg)

def generate_hud_bars(solved_counts):
    items = list()
    for rub_id, (name, total) in RUBRIQUE_MAP.items():
        solved = solved_counts[name]
        pct = min((solved / total) * 100, 100)
        items.append((name, solved, total, pct))

    items.sort(key=operator.itemgetter(3, 1), reverse=True)

    rows_svg = ""
    start_y = 68
    row_h = 38

    for i, (name, solved, total, pct) in enumerate(items):
        y = start_y + i * row_h
        bar_w = (pct / 100) * 440
        grad = "url(#bar-grad-green)" if i % 2 == 0 else "url(#bar-grad-cyan)"
        glow = "url(#neon-green)" if i % 2 == 0 else "url(#neon-cyan)"
        accent = "#00ff41" if i % 2 == 0 else "#00f0ff"

        seg_lines = ""
        for sx in range(200, 640, 22):
            seg_lines += f'<line x1="{sx}" y1="{y}" x2="{sx}" y2="{y+18}" stroke="#060c14" stroke-width="2"/>'

        rows_svg += f"""
  <g>
    <polygon points="24,{y+2} 32,{y+2} 36,{y+9} 32,{y+16} 24,{y+16}" fill="{accent}" filter="{glow}"/>
    <text x="46" y="{y+14}" fill="#e2e8f0" font-family="monospace" font-size="13" font-weight="bold">{name}</text>
    <rect x="200" y="{y}" width="440" height="18" rx="2" fill="#0a192f" stroke="#183b5e" stroke-width="1"/>
    <rect x="200" y="{y}" width="{bar_w:.1f}" height="18" rx="2" fill="{grad}" filter="{glow}"/>
    {seg_lines}
    <text x="656" y="{y+14}" fill="{accent}" font-family="monospace" font-size="13" font-weight="bold">{solved:>2}/{total:<2} ({int(round(pct)):>2}%)</text>
  </g>"""

    total_h = start_y + len(items) * row_h + 24

    svg = f"""<svg xmlns="{SVG_NS}" viewBox="0 0 780 {total_h}" width="780" height="{total_h}">
  {SVG_DEFS}
  <rect width="780" height="{total_h}" rx="8" fill="#060c14"/>
  <rect width="780" height="{total_h}" rx="8" fill="url(#hud-grid)"/>
  <polygon points="16,10 764,10 770,16 770,{total_h-16} 764,{total_h-10} 16,{total_h-10} 10,{total_h-16} 10,16" fill="none" stroke="#00f0ff" stroke-width="1.5" stroke-opacity="0.6"/>
  <text x="26" y="40" fill="#00f0ff" font-family="monospace" font-size="15" font-weight="bold" letter-spacing="1.5" filter="url(#neon-cyan)">// DOMAIN EXPLOITATION MATRIX</text>
  <line x1="26" y1="50" x2="754" y2="50" stroke="#183b5e" stroke-width="1"/>
  {rows_svg}
</svg>"""
    with open("bars.svg", "w", encoding="utf-8") as f:
        f.write(svg)

if __name__ == "__main__":
    user_data = get_rootme_data()
    stats = get_category_stats(user_data)
    generate_hud_card(user_data)
    generate_hud_radar(stats)
    generate_hud_bars(stats)
    print("Cyber HUD SVG charts generated successfully!")



