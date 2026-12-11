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
    response = requests.get(url, cookies=cookies)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch data from Root-Me API. Status Code: {response.status_code}")
    
    # --- این چهار خط رو اینجا اضافه کن ---
    data = response.json()
    print("TOP KEYS:", list(data.keys()))
    if "validations" in data and len(data["validations"]) > 0:
        print("VALIDATION SAMPLE:", data["validations"][0])
    return data


def create_stats_card(data):
    username = data.get("nom", "Hacker")
    score = data.get("score", 0)
    rank = data.get("position", "N/A")
    solved_count = len(data.get("validations", []))

    fig, ax = plt.subplots(figsize=(8, 2.5), facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.axis("off")

    # Outer Cyber Blue Border
    rect = plt.Rectangle((0.02, 0.05), 0.96, 0.9, fill=False, edgecolor=CYBER_BLUE, linewidth=2)
    ax.add_patch(rect)

    # Terminal Header
    ax.text(0.06, 0.78, f"root@root-me:~# ./fetch_stats --user {username}", color=NEON_GREEN, fontsize=12, fontweight="bold", family="monospace")

    # Main Metrics
    ax.text(0.08, 0.35, f"TOTAL SCORE\n{score} pts", color=TEXT_COLOR, fontsize=12, fontweight="bold", family="monospace")
    ax.text(0.42, 0.35, f"GLOBAL RANK\n#{rank}", color=CYBER_BLUE, fontsize=12, fontweight="bold", family="monospace")
    ax.text(0.73, 0.35, f"CHALLENGES\n{solved_count} Solved", color=NEON_GREEN, fontsize=12, fontweight="bold", family="monospace")

    plt.savefig("card.png", dpi=300, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()

def create_radar_chart(data):
    # Main Root-Me Categories and Approximate Total Challenges
    categories_map = {
        "Web - Server": 97,
        "Network": 35,
        "Cryptanalysis": 75,
        "Web - Client": 42,
        "Steganography": 24,
        "App - Script": 33,
        "Cracking": 70,
        "Forensic": 48,
        "App - System": 93
    }

    # Count solved challenges per category
    solved_counts = {cat: 0 for cat in categories_map}
    for val in data.get("validations", []):
        rubrique = val.get("rubrique", "")
        if "Web - Serveur" in rubrique:
            solved_counts["Web - Server"] += 1
        elif "Réseau" in rubrique:
            solved_counts["Network"] += 1
        elif "Cryptanalyse" in rubrique:
            solved_counts["Cryptanalysis"] += 1
        elif "Web - Client" in rubrique:
            solved_counts["Web - Client"] += 1
        elif "Stéganographie" in rubrique:
            solved_counts["Steganography"] += 1
        elif "App - Script" in rubrique:
            solved_counts["App - Script"] += 1
        elif "Cracking" in rubrique:
            solved_counts["Cracking"] += 1
        elif "Forensic" in rubrique:
            solved_counts["Forensic"] += 1
        elif "App - Système" in rubrique:
            solved_counts["App - System"] += 1

    labels = list(categories_map.keys())
    values = [(solved_counts[cat] / categories_map[cat]) * 100 for cat in labels]

    # Close the radar chart loop
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    values += values[:1]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(6.5, 6.5), subplot_kw=dict(polar=True), facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    # Plot and fill area
    ax.plot(angles, values, color=NEON_GREEN, linewidth=2)
    ax.fill(angles, values, color=NEON_GREEN, alpha=0.25)

    # Style grid and labels
    ax.spines["polar"].set_color(CYBER_BLUE)
    ax.grid(color=GRID_COLOR, linestyle="--", linewidth=1)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, color=CYBER_BLUE, fontsize=10, fontweight="bold", family="monospace")
    ax.tick_params(axis="y", colors=TEXT_COLOR, labelsize=8)
    ax.set_ylim(0, 100)

    plt.title("SKILL MATRIX (%)", color=NEON_GREEN, fontsize=14, fontweight="bold", family="monospace", pad=22)
    plt.savefig("radar.png", dpi=300, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()

if __name__ == "__main__":
    user_data = get_rootme_data()
    create_stats_card(user_data)
    create_radar_chart(user_data)
    print("Hacker charts generated successfully!")
