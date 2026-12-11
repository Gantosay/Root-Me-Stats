import os
import requests
import numpy as np
import matplotlib.pyplot as plt

# Fetch credentials from GitHub Secrets
API_KEY = os.environ.get("ROOTME_API_KEY")
USER_ID = os.environ.get("ROOTME_USER_ID")

# Hacker Theme Color Palette (Dark, Neon Green, Cyber Blue)
BG_COLOR = "#0D1117"       # GitHub Dark Background
GRID_COLOR = "#1F2937"     # Subtle Dark Grid
NEON_GREEN = "#00FF41"     # Matrix Neon Green
CYBER_BLUE = "#00F0FF"     # Cyber Cyan Blue
TEXT_COLOR = "#E5E7EB"     # Clean Light Gray Text

def get_rootme_data():
    host = "api.www." + "root-me.org"
    url = "https://" + host + "/auteurs/" + str(USER_ID)
    cookies = {"api_key": API_KEY}
    response = requests.get(url, cookies=cookies, timeout=15)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch data from Root-Me API. Status Code: {response.status_code}")
    return response.json()

def create_stats_card(data):
    username = data.get("nom", "Hacker")
    score = data.get("score", 0)
    rank = data.get("position", "N/A")
    title = str(data.get("rang", "Trainee")).capitalize()
    solved_count = len(data.get("validations", []))

    fig, ax = plt.subplots(figsize=(8.5, 2.6), facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.axis("off")

    # Outer Cyber Blue Border
    rect = plt.Rectangle((0.02, 0.05), 0.96, 0.9, fill=False, edgecolor=CYBER_BLUE, linewidth=2)
    ax.add_patch(rect)

    # Terminal Header
    ax.text(0.05, 0.78, f"root@root-me:~# ./whoami --user {username} [{title}]", color=NEON_GREEN, fontsize=11.5, fontweight="bold", family="monospace")

    # Main Metrics
    ax.text(0.07, 0.34, f"TOTAL SCORE\n{score} pts", color=TEXT_COLOR, fontsize=12, fontweight="bold", family="monospace")
    ax.text(0.41, 0.34, f"GLOBAL RANK\n#{rank}", color=CYBER_BLUE, fontsize=12, fontweight="bold", family="monospace")
    ax.text(0.72, 0.34, f"CHALLENGES\n{solved_count} Solved", color=NEON_GREEN, fontsize=12, fontweight="bold", family="monospace")

    plt.savefig("card.png", dpi=300, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()

def create_radar_chart(data):
    # Root-Me Category IDs (id_rubrique) mapped to English names & approximate totals
    rubrique_map = {
        "68": ("Web - Server", 97),
        "182": ("Network", 35),
        "18": ("Cryptanalysis", 75),
        "16": ("Web - Client", 42),
        "67": ("Steganography", 24),
        "189": ("App - Script", 33),
        "69": ("Cracking", 70),
        "208": ("Forensic", 48),
        "70": ("App - System", 93),
        "17": ("Programming", 29)
    }

    solved_counts = {info[0]: 0 for info in rubrique_map.values()}

    for val in data.get("validations", []):
        rub_id = str(val.get("id_rubrique", ""))
        if rub_id in rubrique_map:
            cat_name = rubrique_map[rub_id][0]
            solved_counts[cat_name] += 1

    labels = [info[0] for info in rubrique_map.values()]
    totals = [info[1] for info in rubrique_map.values()]
    
    # Calculate percentage (capped at 100%)
    values = [min((solved_counts[labels[i]] / totals[i]) * 100, 100) for i in range(len(labels))]

    # Close the radar chart loop
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    values += values[:1]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(6.8, 6.8), subplot_kw=dict(polar=True), facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    # Plot and fill area
    ax.plot(angles, values, color=NEON_GREEN, linewidth=2.2)
    ax.fill(angles, values, color=NEON_GREEN, alpha=0.28)
    ax.scatter(angles[:-1], values[:-1], color=CYBER_BLUE, s=35, zorder=5)

    # Style grid and labels
    ax.spines["polar"].set_color(CYBER_BLUE)
    ax.grid(color=GRID_COLOR, linestyle="--", linewidth=1)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, color=CYBER_BLUE, fontsize=9.5, fontweight="bold", family="monospace")
    ax.tick_params(axis="y", colors=TEXT_COLOR, labelsize=8)
    ax.set_ylim(0, 100)

    plt.title("SKILL MATRIX (%)", color=NEON_GREEN, fontsize=14, fontweight="bold", family="monospace", pad=24)
    plt.savefig("radar.png", dpi=300, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()

if __name__ == "__main__":
    user_data = get_rootme_data()
    create_stats_card(user_data)
    create_radar_chart(user_data)
    print("Hacker charts updated successfully!")

