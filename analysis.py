"""
The Tax Trap Hypothesis
=======================
Author: KM Mokoena | github.com/The-House-Of-Kgosi
Project: South African Fiscal Analysis Series

Hypothesis:
    South Africa's stacked direct and excise tax architecture suppresses
    consumer spending power, contracts the VAT base, and produces lower
    total revenue than a reformed system that shifts the burden from
    direct/excise taxes toward a broader consumption-based model.

    More direct tax ≠ more revenue.
    Less spending power → less VAT collected → fiscal deficit deepens.

Methodology:
    1. Decompose current tax burden by category (income, fuel, vehicle, VAT)
    2. Model effective spending power at multiple income levels
    3. Simulate fuel price with and without stacked levies
    4. Project revenue trajectories under current vs. reformed scenarios
    5. Estimate consumption multiplier effects on VAT yield
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib.ticker import FuncFormatter
import warnings
warnings.filterwarnings('ignore')

# ── Aesthetic constants ──────────────────────────────────────────────────────
DARK_BG    = "#0A0A0F"
PANEL_BG   = "#111118"
GOLD       = "#C9A84C"
GOLD_LIGHT = "#E8C97A"
CRIMSON    = "#C0392B"
MUTED_RED  = "#8B2020"
TEAL       = "#2AADA8"
TEAL_LIGHT = "#4DCFC9"
SLATE      = "#8892A4"
WHITE      = "#F0F0F0"
GRID_LINE  = "#1E1E2E"

plt.rcParams.update({
    'figure.facecolor':  DARK_BG,
    'axes.facecolor':    PANEL_BG,
    'axes.edgecolor':    GRID_LINE,
    'axes.labelcolor':   SLATE,
    'axes.titlecolor':   WHITE,
    'xtick.color':       SLATE,
    'ytick.color':       SLATE,
    'text.color':        WHITE,
    'grid.color':        GRID_LINE,
    'grid.linewidth':    0.6,
    'font.family':       'monospace',
    'axes.spines.top':   False,
    'axes.spines.right': False,
})

def billions(x, pos):
    return f'R{x/1e9:.0f}bn' if abs(x) >= 1e9 else f'R{x:.0f}'

def pct_fmt(x, pos):
    return f'{x:.0f}%'

def rand_fmt(x, pos):
    return f'R{x:,.0f}'


# ── 1. FUEL PRICE DECOMPOSITION ──────────────────────────────────────────────
def plot_fuel_decomposition():
    fuel = pd.read_csv("data/fuel_price_breakdown.csv")

    tax_mask  = fuel['category'] == 'Tax'
    cost_mask = fuel['category'] == 'Cost'

    tax_total  = fuel.loc[tax_mask,  'amount_cents'].sum()
    cost_total = fuel.loc[cost_mask, 'amount_cents'].sum()
    pump_price = fuel['amount_cents'].sum()

    fig, axes = plt.subplots(1, 2, figsize=(14, 7), facecolor=DARK_BG)
    fig.suptitle(
        "FUEL AT THE PUMP: WHERE YOUR MONEY GOES",
        fontsize=14, fontweight='bold', color=GOLD, y=0.97, fontfamily='monospace'
    )

    # Left: stacked bar
    ax = axes[0]
    labels   = fuel['component'].tolist()
    amounts  = fuel['amount_cents'].tolist()
    colors   = [CRIMSON if c == 'Tax' else TEAL for c in fuel['category']]

    bars = ax.barh(labels, amounts, color=colors, edgecolor=DARK_BG, linewidth=0.5)
    for bar, val in zip(bars, amounts):
        ax.text(val + 8, bar.get_y() + bar.get_height()/2,
                f'{val}c', va='center', fontsize=8, color=WHITE)

    ax.set_xlabel("Cents per litre", color=SLATE)
    ax.set_title("Component Breakdown (cents/litre)", color=WHITE, fontsize=11)
    ax.axvline(0, color=GRID_LINE)
    ax.grid(axis='x', alpha=0.3)

    tax_patch  = mpatches.Patch(color=CRIMSON, label=f'Tax & Levies: {tax_total}c')
    cost_patch = mpatches.Patch(color=TEAL,    label=f'Real Cost:    {cost_total}c')
    ax.legend(handles=[tax_patch, cost_patch], facecolor=PANEL_BG, edgecolor=GRID_LINE)

    # Right: pie chart
    ax2 = axes[1]
    sizes  = [tax_total, cost_total]
    clrs   = [CRIMSON, TEAL]
    explode = (0.05, 0)
    wedges, texts, autotexts = ax2.pie(
        sizes, labels=['Tax & Levies', 'Market Cost'],
        colors=clrs, autopct='%1.1f%%', startangle=90,
        explode=explode, pctdistance=0.75,
        wedgeprops=dict(edgecolor=DARK_BG, linewidth=2)
    )
    for t in texts:     t.set_color(WHITE)
    for at in autotexts: at.set_color(DARK_BG); at.set_fontweight('bold')

    ax2.set_title(
        f"Pump Price: {pump_price}c/litre\n{tax_total/pump_price*100:.1f}% is tax",
        color=WHITE, fontsize=11
    )

    note = (
        "General Fuel Levy + RAF Levy + Carbon Tax + Customs\n"
        "= 628c before VAT is applied on top.\n"
        "VAT then compounds the effective burden."
    )
    fig.text(0.5, 0.02, note, ha='center', fontsize=8, color=SLATE, style='italic')

    plt.tight_layout(rect=[0, 0.06, 1, 0.95])
    plt.savefig("outputs/fuel_decomposition.png", dpi=150, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close()
    print("✓ Saved: fuel_decomposition.png")


# ── 2. INCOME TAX SPENDING POWER EROSION ─────────────────────────────────────
def plot_income_tax_erosion():
    df = pd.read_csv("data/income_tax_erosion.csv")

    fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=DARK_BG)
    fig.suptitle(
        "THE INCOME TAX TRAP: EARNING MORE, KEEPING LESS",
        fontsize=14, fontweight='bold', color=GOLD, y=0.97
    )

    incomes = df['gross_income_zar']
    labels  = [f"R{int(x/1000)}k" for x in incomes]

    # Left: effective vs marginal rate
    ax = axes[0]
    ax.plot(labels, df['marginal_rate_pct'], color=CRIMSON,  lw=2.5, marker='o',
            markersize=5, label='Marginal Rate')
    ax.plot(labels, df['effective_rate_pct'], color=GOLD_LIGHT, lw=2.5, marker='s',
            markersize=5, label='Effective Rate')
    ax.fill_between(labels, df['effective_rate_pct'], df['marginal_rate_pct'],
                    alpha=0.15, color=CRIMSON, label='Bracket drag zone')
    ax.set_title("Marginal vs Effective Tax Rate", color=WHITE)
    ax.set_ylabel("Rate (%)", color=SLATE)
    ax.set_xlabel("Gross Annual Income", color=SLATE)
    ax.tick_params(axis='x', rotation=45)
    ax.yaxis.set_major_formatter(FuncFormatter(pct_fmt))
    ax.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE)
    ax.grid(True, alpha=0.3)

    # Right: gross vs disposable vs after-VAT
    ax2 = axes[1]
    x = np.arange(len(labels))
    w = 0.28
    ax2.bar(x - w, df['gross_income_zar']/1000,   width=w, color=SLATE,      label='Gross Income',       alpha=0.85)
    ax2.bar(x,     df['net_income_zar']/1000,      width=w, color=TEAL,       label='After Income Tax',   alpha=0.85)
    ax2.bar(x + w, df['disposable_after_vat_zar']/1000, width=w, color=GOLD, label='After Tax + VAT', alpha=0.85)

    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, rotation=45, fontsize=8)
    ax2.set_ylabel("ZAR (thousands)", color=SLATE)
    ax2.set_title("Spending Power Erosion (R thousands)", color=WHITE)
    ax2.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax2.grid(axis='y', alpha=0.3)

    note = "Disposable income already reduced by income tax. VAT at 15% then removes another 13%+ of remaining spending power."
    fig.text(0.5, 0.01, note, ha='center', fontsize=8, color=SLATE, style='italic')

    plt.tight_layout(rect=[0, 0.05, 1, 0.95])
    plt.savefig("outputs/income_tax_erosion.png", dpi=150, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close()
    print("✓ Saved: income_tax_erosion.png")


# ── 3. REVENUE SIMULATION: CURRENT vs REFORM ─────────────────────────────────
def plot_revenue_simulation():
    df = pd.read_csv("data/revenue_simulation.csv")

    current  = df[df['scenario'] == 'current'].reset_index(drop=True)
    moderate = df[(df['scenario'] == 'reform_moderate') & (df['year'] >= 2024)].reset_index(drop=True)
    aggress  = df[(df['scenario'] == 'reform_aggressive') & (df['year'] >= 2024)].reset_index(drop=True)

    # For bar charts use only the overlapping years
    reform_years = moderate['year'].tolist()
    current_bar  = df[(df['scenario'] == 'current') & (df['year'].isin(reform_years))].reset_index(drop=True)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10), facecolor=DARK_BG)
    fig.suptitle(
        "REVENUE SIMULATION: THE CASE FOR VAT-WEIGHTED REFORM",
        fontsize=13, fontweight='bold', color=GOLD, y=0.98
    )

    # Panel 1: Total revenue trajectories
    ax = axes[0, 0]
    ax.plot(current['year'],  current['total_revenue_bn'],  color=CRIMSON,
            lw=2.5, marker='o', label='Current Structure')
    ax.plot(moderate['year'], moderate['total_revenue_bn'], color=TEAL,
            lw=2.5, marker='s', linestyle='--', label='Reform (Moderate)')
    ax.plot(aggress['year'],  aggress['total_revenue_bn'],  color=GOLD,
            lw=2.5, marker='^', linestyle=':', label='Reform (Aggressive)')
    ax.set_title("Total Revenue (R Billions)", color=WHITE)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p: f'R{x:.0f}bn'))
    ax.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax.grid(True, alpha=0.3)

    # Panel 2: GDP growth comparison
    ax2 = axes[0, 1]
    x = np.arange(len(reform_years))
    w = 0.28
    ax2.bar(x - w, current_bar['gdp_growth_pct'],  width=w, color=CRIMSON, label='Current',    alpha=0.85)
    ax2.bar(x,     moderate['gdp_growth_pct'],     width=w, color=TEAL,    label='Moderate',   alpha=0.85)
    ax2.bar(x + w, aggress['gdp_growth_pct'],      width=w, color=GOLD,    label='Aggressive', alpha=0.85)
    ax2.set_xticks(x)
    ax2.set_xticklabels(reform_years)
    ax2.axhline(0, color=SLATE, linewidth=0.8)
    ax2.set_title("Projected GDP Growth (%)", color=WHITE)
    ax2.yaxis.set_major_formatter(FuncFormatter(pct_fmt))
    ax2.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax2.grid(axis='y', alpha=0.3)

    # Panel 3: VAT revenue under reform
    ax3 = axes[1, 0]
    ax3.fill_between(current['year'],  current['vat_revenue_bn'],
                     color=CRIMSON, alpha=0.4, label='VAT (Current)')
    ax3.fill_between(moderate['year'], moderate['vat_revenue_bn'],
                     color=TEAL, alpha=0.4, label='VAT (Moderate Reform)')
    ax3.fill_between(aggress['year'],  aggress['vat_revenue_bn'],
                     color=GOLD, alpha=0.4, label='VAT (Aggressive Reform)')
    ax3.plot(current['year'],  current['vat_revenue_bn'],  color=CRIMSON, lw=1.5)
    ax3.plot(moderate['year'], moderate['vat_revenue_bn'], color=TEAL,    lw=1.5)
    ax3.plot(aggress['year'],  aggress['vat_revenue_bn'],  color=GOLD,    lw=1.5)
    ax3.set_title("VAT Revenue Expansion Under Reform (Rbn)", color=WHITE)
    ax3.yaxis.set_major_formatter(FuncFormatter(lambda x,p: f'R{x:.0f}bn'))
    ax3.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax3.grid(True, alpha=0.3)

    # Panel 4: Consumption index
    ax4 = axes[1, 1]
    ax4.plot(current['year'],  current['consumption_index'],  color=CRIMSON,
             lw=2.5, marker='o', label='Current')
    ax4.plot(moderate['year'], moderate['consumption_index'], color=TEAL,
             lw=2.5, marker='s', linestyle='--', label='Moderate Reform')
    ax4.plot(aggress['year'],  aggress['consumption_index'],  color=GOLD,
             lw=2.5, marker='^', linestyle=':', label='Aggressive Reform')
    ax4.axhline(100, color=SLATE, linestyle=':', linewidth=0.8, label='2019 baseline')
    ax4.set_title("Consumer Spending Index (2019 = 100)", color=WHITE)
    ax4.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax4.grid(True, alpha=0.3)

    note = (
        "Reform scenario assumptions: reduce income tax rates by 15-20%, halve fuel levies, "
        "widen VAT base slightly.\n"
        "Revenue recovery modelled on consumption multiplier of 1.4× for every R1 of tax cut returned to consumers."
    )
    fig.text(0.5, 0.01, note, ha='center', fontsize=7.5, color=SLATE, style='italic')

    plt.tight_layout(rect=[0, 0.04, 1, 0.96])
    plt.savefig("outputs/revenue_simulation.png", dpi=150, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close()
    print("✓ Saved: revenue_simulation.png")


# ── 4. LAFFER CURVE INTUITION ─────────────────────────────────────────────────
def plot_laffer_curve():
    fig, ax = plt.subplots(figsize=(10, 6), facecolor=DARK_BG)
    fig.suptitle(
        "THE LAFFER PRINCIPLE: SA IS RIGHT OF OPTIMUM",
        fontsize=13, fontweight='bold', color=GOLD, y=0.97
    )

    t = np.linspace(0, 100, 300)
    revenue = t * (100 - t) * 0.04  # Parabolic Laffer approximation

    ax.plot(t, revenue, color=GOLD_LIGHT, lw=3)
    ax.fill_between(t, revenue, alpha=0.12, color=GOLD)

    # Optimal point
    t_opt = 50
    r_opt = t_opt * (100 - t_opt) * 0.04
    ax.axvline(t_opt, color=TEAL, linestyle='--', lw=1.5, label='Revenue-maximising rate')
    ax.scatter([t_opt], [r_opt], color=TEAL, s=80, zorder=5)

    # SA estimated position
    t_sa = 68
    r_sa = t_sa * (100 - t_sa) * 0.04
    ax.axvline(t_sa, color=CRIMSON, linestyle='--', lw=1.5, label='SA estimated position')
    ax.scatter([t_sa], [r_sa], color=CRIMSON, s=80, zorder=5)

    # Reform target
    t_ref = 55
    r_ref = t_ref * (100 - t_ref) * 0.04
    ax.axvline(t_ref, color=GOLD, linestyle=':', lw=1.5, label='Reform target zone')
    ax.scatter([t_ref], [r_ref], color=GOLD, s=80, zorder=5)

    ax.annotate('Revenue\nMaximum', xy=(t_opt, r_opt), xytext=(t_opt - 18, r_opt - 12),
                color=TEAL, fontsize=9,
                arrowprops=dict(arrowstyle='->', color=TEAL))
    ax.annotate('SA:\nOver-taxed,\nUnder-collecting', xy=(t_sa, r_sa),
                xytext=(t_sa + 3, r_sa + 15),
                color=CRIMSON, fontsize=9,
                arrowprops=dict(arrowstyle='->', color=CRIMSON))
    ax.annotate('Reform\nTarget', xy=(t_ref, r_ref), xytext=(t_ref - 20, r_ref + 10),
                color=GOLD_LIGHT, fontsize=9,
                arrowprops=dict(arrowstyle='->', color=GOLD_LIGHT))

    ax.fill_betweenx([0, 120], t_sa, 100, alpha=0.08, color=CRIMSON,
                     label='Revenue destruction zone')

    ax.set_xlabel("Combined Effective Tax Rate (%)", color=SLATE)
    ax.set_ylabel("Tax Revenue (index)", color=SLATE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 130)
    ax.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=9)
    ax.grid(True, alpha=0.3)

    note = (
        "SA's stacked direct taxes (income + fuel levies + excise) push the effective rate beyond "
        "the Laffer optimum.\nCutting rates expands the base — total revenue rises, not falls."
    )
    fig.text(0.5, 0.01, note, ha='center', fontsize=8, color=SLATE, style='italic')

    plt.tight_layout(rect=[0, 0.06, 1, 0.95])
    plt.savefig("outputs/laffer_curve.png", dpi=150, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close()
    print("✓ Saved: laffer_curve.png")


# ── 5. VEHICLE TAX CASCADE ────────────────────────────────────────────────────
def plot_vehicle_tax():
    fig, ax = plt.subplots(figsize=(10, 6), facecolor=DARK_BG)
    fig.suptitle(
        "THE CAR YOU CAN'T AFFORD: AD VALOREM + VAT STACKING",
        fontsize=13, fontweight='bold', color=GOLD, y=0.97
    )

    base_prices = np.array([80, 150, 250, 400, 600, 900, 1500])  # R thousands
    labels = [f"R{p}k" for p in base_prices]

    # Ad valorem rates (approximate SA schedule)
    ad_val_rates = np.array([0, 0.03, 0.07, 0.09, 0.11, 0.11, 0.11])

    ad_val_amount = base_prices * ad_val_rates
    subtotal = base_prices + ad_val_amount
    vat_amount = subtotal * 0.15
    total_price = subtotal + vat_amount
    tax_total = ad_val_amount + vat_amount
    effective_tax_rate = tax_total / base_prices * 100

    x = np.arange(len(labels))
    w = 0.28
    ax.bar(x,     base_prices,    width=w*3, color=TEAL,   alpha=0.6, label='Base (Pre-Tax) Price', bottom=0)
    ax.bar(x,     ad_val_amount,  width=w*3, color=CRIMSON, alpha=0.8, label='Ad Valorem Excise',    bottom=base_prices)
    ax.bar(x,     vat_amount,     width=w*3, color=GOLD,    alpha=0.8, label='VAT (on full+excise)', bottom=base_prices + ad_val_amount)

    for i, (base, total, rate) in enumerate(zip(base_prices, total_price, effective_tax_rate)):
        ax.text(i, total + 5, f'+{rate:.0f}%\nR{total:.0f}k',
                ha='center', fontsize=7.5, color=WHITE)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("R thousands", color=SLATE)
    ax.set_xlabel("Pre-Tax Vehicle Price", color=SLATE)
    ax.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=9)
    ax.grid(axis='y', alpha=0.3)

    note = "VAT compounds on top of excise — taxing the tax. A R600k vehicle carries ~26% effective tax load before registration, insurance, and fuel levies."
    fig.text(0.5, 0.01, note, ha='center', fontsize=8, color=SLATE, style='italic')

    plt.tight_layout(rect=[0, 0.05, 1, 0.95])
    plt.savefig("outputs/vehicle_tax_cascade.png", dpi=150, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close()
    print("✓ Saved: vehicle_tax_cascade.png")


# ── MAIN ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*60)
    print("  THE TAX TRAP HYPOTHESIS — KM Mokoena")
    print("  Generating analysis and visualisations...")
    print("="*60 + "\n")

    plot_fuel_decomposition()
    plot_income_tax_erosion()
    plot_revenue_simulation()
    plot_laffer_curve()
    plot_vehicle_tax()

    print("\n" + "="*60)
    print("  All outputs saved to /outputs/")
    print("  Run: open outputs/*.png")
    print("="*60 + "\n")

    # Summary stats
    df = pd.read_csv("data/revenue_simulation.csv")
    current_2027  = df[(df['scenario']=='current')          & (df['year']==2027)]['total_revenue_bn'].values
    moderate_2027 = df[(df['scenario']=='reform_moderate')  & (df['year']==2027)]['total_revenue_bn'].values
    aggress_2027  = df[(df['scenario']=='reform_aggressive') & (df['year']==2027)]['total_revenue_bn'].values

    if len(current_2027) and len(moderate_2027) and len(aggress_2027):
        diff_m = moderate_2027[0] - current_2027[0]
        diff_a = aggress_2027[0]  - current_2027[0]
        print(f"  Projected 2027 Revenue Difference:")
        print(f"  Moderate Reform:   +R{diff_m:.0f}bn vs current trajectory")
        print(f"  Aggressive Reform: +R{diff_a:.0f}bn vs current trajectory")
        print()
