"""
Run exploratory SQL & statistical analysis on the normalized World Bank
agri-water SQLite database and export publication-grade charts + ER schema
diagram to images/.

Author: N. Akshit Vinay
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "agri_water_analytics.db"
IMG_DIR = ROOT / "images"
OUT_DIR = ROOT / "data" / "processed"

plt.rcParams.update(
    {
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#F8FAFC",
        "axes.edgecolor": "#CBD5E1",
        "axes.grid": True,
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.linewidth": 0.7,
        "font.family": "DejaVu Sans",
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
    }
)


def draw_schema_diagram() -> None:
    """Create a clean relational ER diagram for the SQLite database."""
    fig, ax = plt.subplots(figsize=(12.2, 6.8), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.8)
    ax.axis("off")

    ax.text(
        6.1,
        6.45,
        "Relational Database Schema — agri_water_analytics.db",
        ha="center",
        va="center",
        fontsize=14,
        fontweight="bold",
        color="#0F172A",
    )
    ax.text(
        6.1,
        6.1,
        "Normalized SQLite schema joining country dimensions, annual agricultural-water panel metrics, and World Bank indicator metadata",
        ha="center",
        va="center",
        fontsize=9.5,
        color="#475569",
    )

    def draw_table(x: float, y: float, w: float, header: str, cols: list[tuple[str, str]], accent: str) -> None:
        row_h = 0.33
        header_h = 0.44
        total_h = header_h + len(cols) * row_h + 0.12
        rect = patches.FancyBboxPatch(
            (x, y - total_h),
            w,
            total_h,
            boxstyle="round,pad=0.04,rounding_size=0.12",
            linewidth=1.5,
            edgecolor=accent,
            facecolor="#F8FAFC",
        )
        ax.add_patch(rect)
        hdr = patches.FancyBboxPatch(
            (x, y - header_h),
            w,
            header_h,
            boxstyle="round,pad=0.04,rounding_size=0.1",
            linewidth=0,
            facecolor=accent,
        )
        ax.add_patch(hdr)
        ax.text(x + 0.18, y - header_h / 2, header, color="#FFFFFF", fontsize=10.5, fontweight="bold", va="center")

        for idx, (cname, ctype) in enumerate(cols):
            ry = y - header_h - 0.22 - idx * row_h
            weight = "bold" if ("PK" in cname or "FK" in cname) else "normal"
            color = "#0F172A" if weight == "bold" else "#334155"
            ax.text(x + 0.16, ry, cname, fontsize=8.7, fontweight=weight, color=color, va="center", family="monospace")
            ax.text(x + w - 0.14, ry, ctype, fontsize=8.1, color="#64748B", va="center", ha="right")

    draw_table(
        0.4,
        5.55,
        3.2,
        "countries",
        [
            ("PK  country_code", "TEXT"),
            ("    country_name", "TEXT"),
            ("    region", "TEXT"),
            ("    income_group", "TEXT"),
            ("    agro_climate_zone", "TEXT"),
        ],
        "#0F766E",
    )

    draw_table(
        4.35,
        5.65,
        3.55,
        "annual_metrics",
        [
            ("PK,FK country_code", "TEXT"),
            ("PK    year", "INTEGER"),
            ("      cereal_yield_kg_ha", "REAL"),
            ("      fertilizer_kg_ha", "REAL"),
            ("      agri_water_share_pct", "REAL"),
            ("      water_stress_pct", "REAL"),
            ("      irrigated_land_pct", "REAL"),
            ("      agri_gdp_pct", "REAL"),
            ("      arable_land_pct", "REAL"),
            ("      rural_pop_pct", "REAL"),
            ("      yield_per_kg_fertilizer", "REAL"),
        ],
        "#1D4ED8",
    )

    draw_table(
        0.4,
        2.75,
        3.2,
        "indicators",
        [
            ("PK  indicator_code", "TEXT"),
            ("    metric_column", "TEXT"),
            ("    indicator_name", "TEXT"),
            ("    unit", "TEXT"),
            ("    category", "TEXT"),
        ],
        "#7C3AED",
    )

    draw_table(
        8.65,
        4.65,
        3.15,
        "indicator_observations",
        [
            ("PK,FK country_code", "TEXT"),
            ("PK    year", "INTEGER"),
            ("PK,FK indicator_code", "TEXT"),
            ("      value", "REAL"),
        ],
        "#0369A1",
    )

    arrow_kw = dict(arrowstyle="-|>", lw=1.6, color="#0F766E", mutation_scale=13)
    ax.annotate("", xy=(4.3, 5.02), xytext=(3.66, 5.02), arrowprops=arrow_kw)
    ax.text(3.98, 5.2, "1 : N", fontsize=8.5, fontweight="bold", color="#0F766E", ha="center")

    ax.plot([2.0, 2.0, 10.22, 10.22], [5.6, 5.88, 5.88, 4.72], color="#0369A1", lw=1.4, ls="--")
    ax.annotate("", xy=(10.22, 4.70), xytext=(10.22, 4.82), arrowprops=dict(arrowstyle="-|>", lw=1.4, color="#0369A1", mutation_scale=12))
    ax.text(6.1, 5.95, "1 : N  (country_code)", fontsize=8.2, fontweight="bold", color="#0369A1", ha="center")

    ax.plot([2.0, 2.0, 10.22, 10.22], [0.54, 0.25, 0.25, 2.72], color="#7C3AED", lw=1.5)
    ax.annotate("", xy=(10.22, 2.76), xytext=(10.22, 2.64), arrowprops=dict(arrowstyle="-|>", lw=1.5, color="#7C3AED", mutation_scale=13))
    ax.text(6.1, 0.36, "1 : N  (indicator_code)", fontsize=8.5, fontweight="bold", color="#7C3AED", ha="center")

    fig.tight_layout()
    fig.savefig(IMG_DIR / "schema_diagram.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_india_yield_vs_stress(df: pd.DataFrame) -> None:
    ind = df[df["country_code"] == "IND"].sort_values("year")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 7.2), dpi=200, sharex=True)
    fig.suptitle(
        "India: Cereal Yield Rose 58.8% While Freshwater Stress Reached 66.5% (2000–2024)",
        fontsize=13.5,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )

    ax1.plot(ind["year"], ind["cereal_yield_kg_ha"], color="#0F766E", lw=2.5, marker="o", ms=4.5, label="Annual Cereal Yield (kg/ha)")
    roll = ind["cereal_yield_kg_ha"].rolling(5, min_periods=1).mean()
    ax1.plot(ind["year"], roll, color="#0284C7", lw=2.0, ls="--", label="5-Year Rolling Mean")
    ax1.set_ylabel("Cereal Yield (kg / ha)", color="#0F172A")
    ax1.set_title("A. Cereal Yield Trajectory & Monsoon-Shock Dips (2002, 2009)", loc="left", fontsize=11)
    ax1.legend(loc="upper left", frameon=True, facecolor="#FFFFFF")

    y2000 = ind.loc[ind["year"] == 2000, "cereal_yield_kg_ha"].values[0]
    y2002 = ind.loc[ind["year"] == 2002, "cereal_yield_kg_ha"].values[0]
    y2024 = ind.loc[ind["year"] == 2024, "cereal_yield_kg_ha"].values[0]
    ax1.annotate(
        f"2000: {y2000:,.0f}",
        xy=(2000, y2000),
        xytext=(1999.8, y2000 + 280),
        arrowprops=dict(arrowstyle="->", color="#0F766E", lw=1),
        fontsize=8.8,
        fontweight="bold",
        color="#0F766E",
    )
    ax1.annotate(
        f"2002 Drought: {y2002:,.0f}",
        xy=(2002, y2002),
        xytext=(2002.6, y2002 - 260),
        arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1),
        fontsize=8.8,
        fontweight="bold",
        color="#DC2626",
    )
    ax1.annotate(
        f"2024: {y2024:,.0f} kg/ha",
        xy=(2024, y2024),
        xytext=(2019.6, y2024 + 190),
        arrowprops=dict(arrowstyle="->", color="#0F766E", lw=1.2),
        fontsize=9,
        fontweight="bold",
        color="#0F766E",
    )
    ax1.set_ylim(1800, 4100)

    ind_w = ind.dropna(subset=["water_stress_pct"])
    ax2.plot(ind_w["year"], ind_w["water_stress_pct"], color="#DC2626", lw=2.5, marker="s", ms=4.5, label="Water Stress (% of renewable freshwater)")
    ax2.axhline(60, color="#F59E0B", ls=":", lw=1.4, label="High Stress Threshold (60%)")
    ax2.fill_between(ind_w["year"], ind_w["water_stress_pct"], 50, color="#FCA5A5", alpha=0.22)
    ax2.set_ylabel("Freshwater Stress (%)", color="#0F172A")
    ax2.set_xlabel("Year")
    ax2.set_title("B. National Freshwater Stress (Agriculture accounts for ~90.4% of withdrawals)", loc="left", fontsize=11)
    ax2.legend(loc="lower right", frameon=True, facecolor="#FFFFFF")

    ws_2000 = ind_w.loc[ind_w["year"] == 2000, "water_stress_pct"].values[0]
    ws_last_yr = int(ind_w["year"].max())
    ws_last = ind_w.loc[ind_w["year"] == ws_last_yr, "water_stress_pct"].values[0]
    ax2.annotate(
        f"2000: {ws_2000:.1f}%",
        xy=(2000, ws_2000),
        xytext=(2000.3, ws_2000 - 4.2),
        arrowprops=dict(arrowstyle="->", color="#B91C1C", lw=1),
        fontsize=8.8,
        fontweight="bold",
        color="#B91C1C",
    )
    ax2.annotate(
        f"{ws_last_yr}: {ws_last:.1f}%",
        xy=(ws_last_yr, ws_last),
        xytext=(ws_last_yr - 3.8, ws_last - 4.2),
        arrowprops=dict(arrowstyle="->", color="#B91C1C", lw=1.2),
        fontsize=9,
        fontweight="bold",
        color="#B91C1C",
    )
    ax2.set_ylim(50, 72)

    fig.text(
        0.01,
        0.005,
        "Source: World Bank Open Data (AG.YLD.CREL.KG, ER.H2O.FWST.ZS) | Water stress series reported through 2022.",
        fontsize=8.2,
        color="#64748B",
    )
    fig.tight_layout(rect=[0, 0.02, 1, 0.95])
    fig.savefig(IMG_DIR / "01_india_yield_vs_water_stress_2000_2024.png", dpi=200)
    plt.close(fig)


def plot_global_benchmark(df: pd.DataFrame, countries_df: pd.DataFrame) -> None:
    sub = df[df["year"] == 2022].merge(countries_df, on="country_code")
    sub["short_name"] = sub["country_name"].replace({"Egypt, Arab Rep.": "Egypt"})
    sub = sub.sort_values("cereal_yield_kg_ha", ascending=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.6), dpi=200, sharey=True)
    fig.suptitle(
        "Cross-Country Benchmark (2022): India Trails Peers in Yield & Fertilizer Efficiency",
        fontsize=13.5,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )

    colors = ["#DC2626" if c == "IND" else "#0284C7" for c in sub["country_code"]]
    bars1 = ax1.barh(sub["short_name"], sub["cereal_yield_kg_ha"], color=colors, height=0.66)
    ax1.set_title("A. Cereal Yield (kg / hectare)", loc="left", fontsize=11)
    ax1.set_xlabel("kg per hectare")
    ax1.set_xlim(0, sub["cereal_yield_kg_ha"].max() * 1.18)
    for bar in bars1:
        w = bar.get_width()
        ax1.text(w + 110, bar.get_y() + bar.get_height() / 2, f"{w:,.0f}", va="center", fontsize=8.8, fontweight="bold", color="#1E293B")

    colors2 = ["#DC2626" if c == "IND" else "#0F766E" for c in sub["country_code"]]
    bars2 = ax2.barh(sub["short_name"], sub["yield_per_kg_fertilizer"], color=colors2, height=0.66)
    ax2.set_title("B. Cereal Yield per kg Fertilizer (kg grain / kg NPK)", loc="left", fontsize=11)
    ax2.set_xlabel("kg cereal yield per kg fertilizer")
    ax2.set_xlim(0, sub["yield_per_kg_fertilizer"].max() * 1.18)
    for bar in bars2:
        w = bar.get_width()
        ax2.text(w + 1.0, bar.get_y() + bar.get_height() / 2, f"{w:.1f}", va="center", fontsize=8.8, fontweight="bold", color="#1E293B")

    fig.text(
        0.01,
        0.01,
        "Source: World Bank Open Data (2022 latest common year for water + yield + fertilizer). India highlighted in red.",
        fontsize=8.2,
        color="#64748B",
    )
    fig.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.savefig(IMG_DIR / "02_global_yield_benchmark_2022.png", dpi=200)
    plt.close(fig)


def plot_efficiency_quadrant(df: pd.DataFrame, countries_df: pd.DataFrame) -> None:
    sub = df[df["year"] == 2022].merge(countries_df, on="country_code").copy()
    sub["short_name"] = sub["country_name"].replace({"Egypt, Arab Rep.": "Egypt"})

    fig, ax = plt.subplots(figsize=(10.5, 6.4), dpi=200)
    sc = ax.scatter(
        sub["fertilizer_kg_ha"],
        sub["cereal_yield_kg_ha"],
        s=sub["agri_water_share_pct"] * 6.5,
        c=sub["water_stress_pct"],
        cmap="RdYlGn_r",
        vmin=0,
        vmax=100,
        alpha=0.88,
        edgecolors="#0F172A",
        linewidths=1.2,
    )
    cbar = fig.colorbar(sc, ax=ax, pad=0.02)
    cbar.set_label("Water Stress Level (% of renewable water)", fontsize=9.5)

    med_fert = sub["fertilizer_kg_ha"].median()
    med_yield = sub["cereal_yield_kg_ha"].median()
    ax.axvline(med_fert, color="#64748B", ls="--", lw=1.1)
    ax.axhline(med_yield, color="#64748B", ls="--", lw=1.1)

    offsets = {
        "United States": (14, -360),
        "China": (-70, 260),
        "Egypt": (-78, -420),
        "Viet Nam": (16, -240),
        "Brazil": (16, 200),
        "Indonesia": (-85, 220),
        "Bangladesh": (-92, -410),
        "India": (-8, 320),
        "Pakistan": (-55, -420),
        "Thailand": (16, -220),
    }
    for _, row in sub.iterrows():
        name = row["short_name"]
        dx, dy = offsets.get(name, (8, 8))
        weight = "bold" if name == "India" else "normal"
        color = "#B91C1C" if name == "India" else "#0F172A"
        ax.annotate(
            f"{name}\n({row['water_stress_pct']:.1f}% stress)",
            xy=(row["fertilizer_kg_ha"], row["cereal_yield_kg_ha"]),
            xytext=(row["fertilizer_kg_ha"] + dx, row["cereal_yield_kg_ha"] + dy),
            arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.7),
            fontsize=8.4,
            fontweight=weight,
            color=color,
        )

    ax.text(65, 8680, "HIGH EFFICIENCY\n(High Yield, Lower Input)", fontsize=8.5, fontweight="bold", color="#0F766E")
    ax.text(470, 8680, "HIGH INTENSITY\n(High Yield, Heavy Input)", fontsize=8.5, fontweight="bold", color="#B45309")

    ax.set_title("Input Intensity vs. Cereal Yield & Water Stress Risk (2022)", loc="left", pad=12)
    ax.set_xlabel("Fertilizer Consumption (kg per hectare of arable land)")
    ax.set_ylabel("Cereal Yield (kg per hectare)")
    ax.set_xlim(50, sub["fertilizer_kg_ha"].max() + 65)
    ax.set_ylim(2400, 9200)

    fig.text(
        0.01,
        0.01,
        "Bubble size = Agriculture share of total freshwater withdrawal (%) | Color = National water stress (%) | Source: World Bank (2022)",
        fontsize=8.2,
        color="#64748B",
    )
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(IMG_DIR / "03_fertilizer_vs_yield_quadrant_2022.png", dpi=200)
    plt.close(fig)


def plot_india_structural_shift(df: pd.DataFrame) -> None:
    ind = df[df["country_code"] == "IND"].sort_values("year")

    fig, axes = plt.subplots(2, 2, figsize=(11, 6.8), dpi=200, sharex=True)
    fig.suptitle(
        "India's Agricultural Structural Shift: Rising Irrigation, Declining GDP Share (2000–2024)",
        fontsize=13,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )

    panels = [
        (axes[0, 0], "irrigated_land_pct", "Irrigated Agricultural Land (%)", "#0284C7", "A. Irrigated Land Share (%)", (0.8, 1.8), (-4.8, 0.8)),
        (axes[0, 1], "fertilizer_kg_ha", "Fertilizer (kg / ha arable land)", "#7C3AED", "B. Fertilizer Intensity (kg/ha)", (0.8, 14), (-5.2, 6)),
        (axes[1, 0], "agri_gdp_pct", "Agriculture Value Added (% of GDP)", "#0F766E", "C. Agriculture Share of GDP (%)", (1.0, 0.4), (-4.2, -1.3)),
        (axes[1, 1], "rural_pop_pct", "Rural Population (% of total)", "#D97706", "D. Rural Population Share (%)", (1.0, 0.5), (-4.5, 0.9)),
    ]

    for ax, col, ylabel, color, title, off_first, off_last in panels:
        s = ind.dropna(subset=[col])
        ax.plot(s["year"], s[col], color=color, lw=2.4, marker="o", ms=3.8)
        vmin, vmax = s[col].min(), s[col].max()
        pad = (vmax - vmin) * 0.18
        ax.fill_between(s["year"], s[col], vmin - pad, color=color, alpha=0.1)
        ax.set_ylim(vmin - pad, vmax + pad * 1.15)
        ax.set_title(title, loc="left", fontsize=10.5)
        ax.set_ylabel(ylabel, fontsize=9.2)
        first_yr, last_yr = int(s["year"].iloc[0]), int(s["year"].iloc[-1])
        first_v, last_v = s[col].iloc[0], s[col].iloc[-1]
        ax.annotate(f"{first_yr}: {first_v:.1f}", xy=(first_yr, first_v), xytext=(first_yr + off_first[0], first_v + off_first[1]), fontsize=8.3, fontweight="bold", color=color)
        ax.annotate(f"{last_yr}: {last_v:.1f}", xy=(last_yr, last_v), xytext=(last_yr + off_last[0], last_v + off_last[1]), fontsize=8.3, fontweight="bold", color=color)

    axes[1, 0].set_xlabel("Year")
    axes[1, 1].set_xlabel("Year")

    fig.text(
        0.01,
        0.008,
        "Source: World Bank Open Data (AG.LND.IRIG.AG.ZS, AG.CON.FERT.ZS, NV.AGR.TOTL.ZS, SP.RUR.TOTL.ZS).",
        fontsize=8.2,
        color="#64748B",
    )
    fig.tight_layout(rect=[0, 0.025, 1, 0.94])
    fig.savefig(IMG_DIR / "04_india_structural_shift_2000_2024.png", dpi=200)
    plt.close(fig)


def main() -> None:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql("SELECT * FROM annual_metrics", conn)
        countries_df = pd.read_sql("SELECT * FROM countries", conn)

        ind = df[df["country_code"] == "IND"].sort_values("year")
        y0, y1 = ind.iloc[0]["cereal_yield_kg_ha"], ind.iloc[-1]["cereal_yield_kg_ha"]
        f0, f1 = ind.iloc[0]["fertilizer_kg_ha"], ind.iloc[-1]["fertilizer_kg_ha"]
        e0, e1 = ind.iloc[0]["yield_per_kg_fertilizer"], ind.iloc[-1]["yield_per_kg_fertilizer"]
        print(f"India yield 2000->2024: {y0:.1f} -> {y1:.1f} ({(y1-y0)/y0*100:.1f}%)")
        print(f"India fert  2000->2024: {f0:.1f} -> {f1:.1f} ({(f1-f0)/f0*100:.1f}%)")
        print(f"India eff   2000->2024: {e0:.2f} -> {e1:.2f} ({(e1-e0)/e0*100:.1f}%)")

        obs_count = conn.execute("SELECT COUNT(*) FROM indicator_observations").fetchone()[0]
        panel_count = conn.execute("SELECT COUNT(*) FROM annual_metrics").fetchone()[0]
        print(f"DB rows: indicator_observations={obs_count}, annual_metrics={panel_count}")

    draw_schema_diagram()
    plot_india_yield_vs_stress(df)
    plot_global_benchmark(df, countries_df)
    plot_efficiency_quadrant(df, countries_df)
    plot_india_structural_shift(df)
    print("Regenerated all visuals in:", IMG_DIR)


if __name__ == "__main__":
    main()
