"""
Humble Scan — Logo Generator (Session 5)
Vereist: pip install matplotlib pillow
"""

import os

PALETTE = {
    "mint":        "#B8E8D8",
    "blush":       "#F7C5C5",
    "cream":       "#FFF8F0",
    "lavender":    "#D9C5F0",
    "sky":         "#C5DFF0",
    "sage":        "#A8D5B5",
    "peach":       "#FFD4B8",
    "text_dark":   "#3D3D3D",
    "text_medium": "#6B6B6B",
    "accent":      "#E8A0B0",
}

BRANDING = """
╔══════════════════════════════════════════════════════╗
║           HUMBLE SCAN — BRANDING GUIDELINES          ║
╠══════════════════════════════════════════════════════╣
║  NAAM       : Humble Scan                            ║
║  TAGLINE    : Eerlijk voor jouw kleintje             ║
║  DOELGROEP  : Ouders van baby's & peuters (0–4 jaar) ║
╠══════════════════════════════════════════════════════╣
║  KLEUREN                                             ║
║  Primair    : Mint      #B8E8D8                      ║
║  Secundair  : Blush     #F7C5C5                      ║
║  Achtergrond: Cream     #FFF8F0                      ║
║  Accent     : Lavender  #D9C5F0                      ║
║  Tekst      : Dark      #3D3D3D                      ║
╠══════════════════════════════════════════════════════╣
║  TYPOGRAFIE                                          ║
║  Display    : Rounded / bubbly sans-serif            ║
║  Body       : Clean, leesbaar, vriendelijk           ║
╠══════════════════════════════════════════════════════╣
║  TONE OF VOICE                                       ║
║  - Warm, betrouwbaar, eerlijk                        ║
║  - Geen angst, wel bewustzijn                        ║
║  - Empowerend voor ouders                            ║
╠══════════════════════════════════════════════════════╣
║  NAAM CHECK (simulatie)                              ║
║  "Humble Scan" → Geen directe conflicten gevonden    ║
║  Controleer: KBO, Benelux Merkenbureau, USPTO        ║
╚══════════════════════════════════════════════════════╝
"""


def generate_logo(output_path: str = "humble_scan_logo.png"):
    try:
        import matplotlib.pyplot as plt
        import matplotlib.patches as patches
        from matplotlib.patches import FancyBboxPatch, Circle
        import numpy as np
    except ImportError:
        print("Installeer matplotlib: pip install matplotlib")
        return None

    fig, ax = plt.subplots(1, 1, figsize=(8, 4))
    fig.patch.set_facecolor(PALETTE["cream"])
    ax.set_facecolor(PALETTE["cream"])
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 4)
    ax.axis("off")

    # Achtergrond blob
    blob = FancyBboxPatch((0.3, 0.5), 3.2, 3.0,
                          boxstyle="round,pad=0.3",
                          facecolor=PALETTE["mint"],
                          edgecolor="none",
                          alpha=0.6)
    ax.add_patch(blob)

    # Blush cirkel decoratie
    c1 = Circle((1.5, 3.2), 0.35, color=PALETTE["blush"], alpha=0.7)
    ax.add_patch(c1)
    c2 = Circle((3.2, 0.8), 0.25, color=PALETTE["lavender"], alpha=0.6)
    ax.add_patch(c2)

    # Bladeren / scan lijnen (decoratief)
    for i, y in enumerate([1.6, 2.0, 2.4]):
        ax.plot([0.7, 2.9], [y, y],
                color=PALETTE["sage"], lw=2.5 - i * 0.3, alpha=0.5)

    # Scan-lijn accent
    ax.plot([0.7, 2.9], [2.0, 2.0],
            color=PALETTE["accent"], lw=3, alpha=0.8, linestyle="--")

    # Baby icoon (vereenvoudigd hoofd)
    head = Circle((1.85, 2.0), 0.55,
                  facecolor=PALETTE["peach"],
                  edgecolor=PALETTE["accent"],
                  lw=2)
    ax.add_patch(head)
    # Oogjes
    ax.plot([1.70, 1.70], [2.05, 2.05], 'o',
            color=PALETTE["text_dark"], ms=4)
    ax.plot([2.00, 2.00], [2.05, 2.05], 'o',
            color=PALETTE["text_dark"], ms=4)
    # Mondje
    theta = np.linspace(0, np.pi, 30)
    ax.plot(1.85 + 0.18 * np.cos(theta + np.pi),
            2.0 - 0.10 * np.sin(theta + np.pi),
            color=PALETTE["accent"], lw=2)

    # Naam tekst
    ax.text(4.1, 2.55, "Humble",
            fontsize=32, fontweight="bold",
            color=PALETTE["text_dark"],
            fontfamily="DejaVu Sans",
            ha="left", va="center")

    ax.text(4.1, 1.85, "Scan",
            fontsize=32, fontweight="bold",
            color=PALETTE["accent"],
            fontfamily="DejaVu Sans",
            ha="left", va="center")

    ax.text(4.1, 1.25, "Eerlijk voor jouw kleintje",
            fontsize=11,
            color=PALETTE["text_medium"],
            ha="left", va="center",
            style="italic")

    # Kleine hartjes
    for x, y in [(7.2, 3.5), (7.6, 3.2), (7.0, 3.0)]:
        ax.text(x, y, "♥",
                fontsize=10,
                color=PALETTE["blush"],
                ha="center", va="center",
                alpha=0.7)

    plt.tight_layout(pad=0.5)
    plt.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=PALETTE["cream"])
    plt.close()
    print(f"Logo opgeslagen: {output_path}")
    return output_path


def simulate_name_check(name: str) -> dict:
    import re
    common_words = ["scan", "check", "baby", "snack", "food", "health", "kid", "mini"]
    name_lower = name.lower()
    words = re.findall(r'\w+', name_lower)
    generic_count = sum(1 for w in words if w in common_words)

    if generic_count >= 2:
        risk = "Matig"
        opmerking = "Naam bevat meerdere generieke woorden. Controleer officieel."
    elif generic_count == 1:
        risk = "Laag"
        opmerking = "Naam lijkt onderscheidend genoeg. Formele check aanbevolen."
    else:
        risk = "Zeer laag"
        opmerking = "Naam is uniek en onderscheidend."

    return {
        "naam": name,
        "risico": risk,
        "opmerking": opmerking,
        "aanbeveling": "Controleer officieel via: https://www.boip.int (Benelux) of https://euipo.europa.eu",
    }


if __name__ == "__main__":
    print(BRANDING)
    result = simulate_name_check("Humble Scan")
    print(f"\nNAAMCHECK: {result}")
    generate_logo()
