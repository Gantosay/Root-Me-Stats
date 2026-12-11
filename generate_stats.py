import os
import requests
import numpy as np
import matplotlib.pyplot as plt
from collections import Counter

# Fetch credentials from GitHub Secrets
API_KEY = os.environ.get("ROOTME_API_KEY")
USER_ID = os.environ.get("ROOTME_USER_ID")

# Hacker Theme Color Palette
BG_COLOR = "#0D1117"       # GitHub Dark Background
TRACK_COLOR = "#161B22"    # Dark Bar Track
GRID_COLOR = "#1F2937"     # Subtle Grid
NEON_GREEN = "#00FF41"     # Matrix Neon Green
CYBER_BLUE = "#00F0FF"     # Cyber Cyan Blue
TEXT_COLOR = "#E5E7EB"     # Clean Light Gray Text

# All 11 Root-Me Categories (ID: (English Name, Approx Total))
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

def get_rootme_data():
    host = "api.www." + "root-me.org"
    url = "https://" + host + "/auteurs/" + str(USER_ID)
    cookies = {"api_key": API_KEY}
    response = requests.get(url, cookies=cookies, timeout=15)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch data from Root-Me API. Status Code: {response.status_code}")
    return response.json()

def get_category_stats(data):
    solved_counts = {info[0]: 0 for info in RUBRIQUE_MAP.values()}
    raw_counts = Counter()
    samples = {}

    for val in data.get("validations", []):
        rub_id = str(val.get("id_rubrique", ""))
        raw_counts[rub_id] += 1
        samples[rub_id] = val.get("titre", "")
        if rub_id in RUBRIQUE_MAP:
            cat_name = RUBRIQUE_MAP[rub_id][0]
            solved_counts[cat_name] += 1

    print("--- CATEGORY ID BREAKDOWN ---")
    for rid, cnt in raw_counts.most_common():
        print(f"ID: {rid} -> Count: {cnt} (Sample: {samples[rid]})")

    return solved_counts

def create_stats_card(data):
    username = data.get("nom", "Hacker")
    score = data.get("score", 0)
    rank = data.get("position", "N/A")
    title = str(data.get("rang", "Trainee")).capitalize()
    solved_count = len(data.get("validations", []))
    total_challs = sum(info[1] for info in RUBRIQUE_MAP.values())
    overall_pct = round((solved_count / total_challs) * 100, 1)

    fig, ax = plt.subplots(figsize=(8.5, 2.7), facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.axis("off")

    rect = plt.Rectangle((0.02, 0.05), 0.96, 0.9, fill=False, edgecolor=CYBER_BLUE, linewidth=2)
    ax.add_patch(rect)

    ax.text(0.05, 0.78, f"root@root-me:~# ./whoami --user {username} [{title}]", color=NEON_GREEN, fontsize=11.5, fontweight="bold", family="monospace")

    ax.text(0.06, 0.34, f"SCORE\n{score} pts", color=TEXT_COLOR, fontsize=11.5, fontweight="bold", family="monospace")
    ax.text(0.30, 0.34, f"GLOBAL RANK\n#{rank}", color=CYBER_BLUE, fontsize=11.5, fontweight="bold", family="monospace")
    ax.text(0.56, 0.34, f"SOLVED\n{solved_count}/{total_challs}", color=NEON_GREEN, fontsize=11.5, fontweight="bold", family="monospace")
    ax.text(0.80, 0.34, f"COMPLETION\n{overall_pct}%", color=CYBER_BLUE, fontsize=11.5, fontweight="bold", family="monospace")

    plt.savefig("card.png", dpi=300, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()

def create_radar_chart(solved_counts):
    labels = [info[0] for info in RUBRIQUE_MAP.values()]
    totals = [info[1] for info in RUBRIQUE_MAP.values()]
    values = [min((solved_counts[labels[i]] / totals[i]) * 100, 100) for i in range(len(labels))]

    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    values += values[:1]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(6.8, 6.8), subplot_kw=dict(polar=True), facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    ax.plot(angles, values, color=NEON_GREEN, linewidth=2.2)
    ax.fill(angles, values, color=NEON_GREEN, alpha=0.28)
    ax.scatter(angles[:-1], values[:-1], color=CYBER_BLUE, s=35, zorder=5)

    ax.spines["polar"].set_color(CYBER_BLUE)
    ax.grid(color=GRID_COLOR, linestyle="--", linewidth=1)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, color=CYBER_BLUE, fontsize=9, fontweight="bold", family="monospace")
    ax.tick_params(axis="y", colors=TEXT_COLOR, labelsize=8)
    ax.set_ylim(0, 100)

    plt.title("SKILL MATRIX (%)", color=NEON_GREEN, fontsize=14, fontweight="bold", family="monospace", pad=24)
    plt.savefig("radar.png", dpi=300, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()

def create_progress_bars(solved_counts):
    items = []
    for rub_id, (name, total) in RUBRIQUE_MAP.items():
        solved = solved_counts[name]
        pct = min((solved / total) * 100, 100)
        items.append((name, solved, total, pct))
    
    items.sort(key=lambda x: (x[3], x[1]), reverse=True)
    items.reverse()

    names = [x[0] for x in items]
    solved_list = [x[1] for x in items]
    totals_list = [x[2] for x in items]
    pcts = [x[3] for x in items]

    fig, ax = plt.subplots(figsize=(8.5, 5.5), facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    y_pos = np.arange(len(names))

    ax.barh(y_pos, [100] * len(names), color=TRACK_COLOR, edgecolor=GRID_COLOR, height=0.58)
    bar_colors = [NEON_GREEN if i % 2 == 0 else CYBER_BLUE for i in range(len(names))]
    ax.barh(y_pos, pcts, color=bar_colors, height=0.58, alpha=0.9)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(names, color=TEXT_COLOR, fontsize=10.5, fontweight="bold", family="monospace")
    ax.set_xlim(0, 128)
    ax.xaxis.set_visible(False)

    for spine in ["top", "right", "bottom", "left"]:
        ax.spines[spine].set_visible(False)

    for i, (solved, total, pct) in enumerate(zip(solved_list, totals_list, pcts)):
        stat_text = f"{solved:>2}/{total:<2} ({int(round(pct))}%)"
        text_col = NEON_GREEN if solved > 0 else "#6B7280"
        ax.text(102.5, y_pos[i], stat_text, va="center", ha="left", color=text_col, fontsize=10, fontweight="bold", family="monospace")

    plt.title("CATEGORY BREAKDOWN & PROGRESS", color=CYBER_BLUE, fontsize=13.5, fontweight="bold", family="monospace", pad=15)
    plt.savefig("bars.png", dpi=300, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()

if __name__ == "__main__":
    user_data = get_rootme_data()
    stats = get_category_stats(user_data)
    create_stats_card(user_data)
    create_radar_chart(stats)
    create_progress_bars(stats)
    print("All hacker charts generated successfully!")


