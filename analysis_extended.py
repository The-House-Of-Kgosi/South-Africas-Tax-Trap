"""
The Tax Trap Hypothesis — Extended Module
==========================================
New visualisations:
  6. Ad Valorem Luxury Tax — full goods landscape
  7. Property Transfer Duty — progressive bracket stacking
  8. First Home Buyer — total upfront cost decomposition
  9. The Threshold Trap — bracket creep on property threshold vs avg prices
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
from matplotlib.ticker import FuncFormatter
import warnings
warnings.filterwarnings('ignore')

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
AMBER      = "#D4A017"
PURPLE     = "#7B5EA7"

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

CAT_COLORS = {
    'Motor Vehicles': CRIMSON,
    'Electronics':    GOLD,
    'Cosmetics & Perfume': TEAL,
    'Other Excise':   SLATE,
}


# ── 6. AD VALOREM FULL LANDSCAPE ─────────────────────────────────────────────
def plot_luxury_goods_landscape():
    df = pd.read_csv("data/luxury_goods_full.csv")

    fig = plt.figure(figsize=(16, 9), facecolor=DARK_BG)
    fig.suptitle(
        "THE LUXURY TAX TRAP: WHAT COUNTS AS 'LUXURY' IN SOUTH AFRICA",
        fontsize=14, fontweight='bold', color=GOLD, y=0.97
    )

    gs = fig.add_gridspec(2, 2, hspace=0.45, wspace=0.35)

    # Panel A: Effective tax rate by good (horizontal bar)
    ax1 = fig.add_subplot(gs[0, :])
    df_sorted = df.sort_values('effective_tax_rate_pct', ascending=True)
    colors = [CAT_COLORS.get(c, SLATE) for c in df_sorted['category']]
    bars = ax1.barh(df_sorted['good'], df_sorted['effective_tax_rate_pct'],
                    color=colors, edgecolor=DARK_BG, linewidth=0.4, height=0.65)
    for bar, val, adv in zip(bars, df_sorted['effective_tax_rate_pct'],
                              df_sorted['ad_valorem_rate_pct']):
        ax1.text(val + 0.3, bar.get_y() + bar.get_height()/2,
                 f'{val:.1f}%  (ad val: {adv:.0f}%)',
                 va='center', fontsize=7.5, color=WHITE)
    ax1.set_xlabel("Effective Tax Rate on Consumer (Ad Valorem + VAT, %)", color=SLATE)
    ax1.set_title("Effective Tax Rate by Good (Ad Valorem + VAT combined)", color=WHITE, fontsize=10)
    ax1.axvline(15, color=TEAL, linestyle=':', lw=1, alpha=0.6, label='VAT-only baseline (15%)')
    ax1.set_xlim(0, 60)
    legend_patches = [mpatches.Patch(color=v, label=k) for k, v in CAT_COLORS.items()]
    legend_patches.append(mpatches.Patch(color=TEAL, label='VAT-only reference'))
    ax1.legend(handles=legend_patches, facecolor=PANEL_BG, edgecolor=GRID_LINE,
               fontsize=8, loc='lower right')
    ax1.grid(axis='x', alpha=0.25)

    # Panel B: Price impact — phones at different price points
    ax2 = fig.add_subplot(gs[1, 0])
    phones = df[df['category'] == 'Electronics'].copy()
    x = np.arange(len(phones))
    w = 0.35
    ax2.bar(x - w/2, phones['example_base_price_zar'], width=w, color=TEAL,
            alpha=0.8, label='Pre-tax Price')
    ax2.bar(x + w/2, phones['total_tax_zar'], width=w, color=GOLD,
            alpha=0.8, label='Total Tax (Ad Val + VAT)')
    ax2.set_xticks(x)
    ax2.set_xticklabels([g.replace(' (', '\n(') for g in phones['good']],
                         fontsize=7)
    ax2.set_title("Smartphone Tax: Ad Valorem + VAT (ZAR)", color=WHITE, fontsize=10)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'R{x:,.0f}'))
    ax2.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax2.grid(axis='y', alpha=0.25)

    note2 = "SARS collected R3.2bn from phones alone in 2023.\nA R1000 basic 4G phone carries R253 in tax — 25% of its price."
    ax2.text(0.5, -0.28, note2, transform=ax2.transAxes, ha='center',
             fontsize=7.5, color=SLATE, style='italic')

    # Panel C: Vehicle effective tax rate vs price
    ax3 = fig.add_subplot(gs[1, 1])
    vehicles = df[df['category'] == 'Motor Vehicles'].copy()
    prices  = vehicles['example_base_price_zar'] / 1000
    eff_tax = vehicles['effective_tax_rate_pct']
    tax_zar = vehicles['total_tax_zar'] / 1000

    ax3_twin = ax3.twinx()
    ax3.plot(prices, eff_tax, color=CRIMSON, lw=2.5, marker='o', markersize=6,
             label='Effective tax rate (%)')
    ax3_twin.bar(prices, tax_zar, width=55, alpha=0.25, color=GOLD, label='Total tax (Rk)')
    ax3.set_xlabel("Vehicle Pre-Tax Price (R thousands)", color=SLATE)
    ax3.set_ylabel("Effective Tax Rate (%)", color=CRIMSON)
    ax3_twin.set_ylabel("Total Tax Paid (R thousands)", color=GOLD)
    ax3.set_title("Vehicle Tax Burden Rises Steeply With Price", color=WHITE, fontsize=10)
    ax3.tick_params(axis='y', labelcolor=CRIMSON)
    ax3_twin.tick_params(axis='y', labelcolor=GOLD)
    ax3.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'{x:.0f}%'))
    ax3_twin.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'R{x:.0f}k'))
    ax3.grid(axis='y', alpha=0.2)

    note3 = "A R1.5m car: 49.5% of pre-tax price goes to the state.\nThat's before fuel levies, licensing, or insurance."
    ax3.text(0.5, -0.28, note3, transform=ax3.transAxes, ha='center',
             fontsize=7.5, color=SLATE, style='italic')

    plt.savefig("outputs/luxury_goods_landscape.png", dpi=150, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close()
    print("✓ Saved: luxury_goods_landscape.png")


# ── 7. PROPERTY TRANSFER DUTY BRACKETS ───────────────────────────────────────
def plot_transfer_duty():
    df = pd.read_csv("data/property_transfer_duty.csv")

    fig, axes = plt.subplots(1, 2, figsize=(14, 7), facecolor=DARK_BG)
    fig.suptitle(
        "THE HOME OWNERSHIP TAX: TRANSFER DUTY & TOTAL TRANSACTION COSTS",
        fontsize=13, fontweight='bold', color=GOLD, y=0.97
    )

    prices_m  = df['property_value_zar'] / 1e6
    td_zar    = df['transfer_duty_zar'] / 1000
    total_k   = df['total_transaction_costs_zar'] / 1000
    pct_price = df['pct_of_purchase_price']

    # Left: stacked bar — transfer duty vs other costs
    ax = axes[0]
    conv_k   = df['conveyancing_est_zar'] / 1000
    bond_k   = df['bond_registration_est_zar'] / 1000
    deeds_k  = df['deeds_office_est_zar'] / 1000

    labels = [f"R{p:.1f}m" for p in prices_m]
    x = np.arange(len(labels))

    ax.bar(x, td_zar,   label='Transfer Duty',     color=CRIMSON, alpha=0.9)
    ax.bar(x, conv_k,   label='Conveyancing Fees', color=GOLD,    alpha=0.85, bottom=td_zar)
    ax.bar(x, bond_k,   label='Bond Registration', color=TEAL,    alpha=0.85, bottom=td_zar + conv_k)
    ax.bar(x, deeds_k,  label='Deeds Office',      color=SLATE,   alpha=0.85, bottom=td_zar + conv_k + bond_k)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=45, fontsize=8)
    ax.set_ylabel("Transaction Costs (R thousands)", color=SLATE)
    ax.set_title("Total Upfront Costs to Buy (R thousands)", color=WHITE)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f'R{v:.0f}k'))
    ax.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax.grid(axis='y', alpha=0.3)

    # Right: effective cost-to-buy as % of purchase price
    ax2 = axes[1]
    ax2.fill_between(prices_m, pct_price, alpha=0.2, color=CRIMSON)
    ax2.plot(prices_m, pct_price, color=CRIMSON, lw=2.5, marker='o', markersize=6)

    # Annotate key points
    for i, (pm, pct, td) in enumerate(zip(prices_m, pct_price, td_zar)):
        if i % 3 == 0 or pm in [1.5, 5.0]:
            ax2.annotate(f'{pct:.1f}%\n(TD: R{td:.0f}k)',
                        xy=(pm, pct), xytext=(pm + 0.3, pct + 0.3),
                        fontsize=7, color=WHITE,
                        arrowprops=dict(arrowstyle='->', color=SLATE, lw=0.8))

    # Mark average first-home price
    ax2.axvline(1.5, color=GOLD, linestyle='--', lw=1.5, alpha=0.8,
                label='Avg first-home price (~R1.5m)')
    ax2.axvline(1.21, color=TEAL, linestyle=':', lw=1.5, alpha=0.8,
                label='Transfer duty threshold (R1.21m)')

    ax2.set_xlabel("Property Price (R millions)", color=SLATE)
    ax2.set_ylabel("Total Transaction Cost (% of purchase price)", color=SLATE)
    ax2.set_title("Cost-to-Buy as % of Property Value", color=WHITE)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f'{v:.1f}%'))
    ax2.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax2.grid(True, alpha=0.3)

    note = (
        "Transfer duty rates: 0% (≤R1.21m) → 3% → 6% → 8% → 11% → 13% (above R13.3m)  |  "
        "Conveyancing + bond registration + deeds office fees are additional and unavoidable.\n"
        "A first-time buyer at R1.5m pays R62k before they own a single brick."
    )
    fig.text(0.5, 0.01, note, ha='center', fontsize=7.5, color=SLATE, style='italic')

    plt.tight_layout(rect=[0, 0.06, 1, 0.95])
    plt.savefig("outputs/property_transfer_duty.png", dpi=150, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close()
    print("✓ Saved: property_transfer_duty.png")


# ── 8. FIRST HOME BUYER UPFRONT CASH REQUIRED ────────────────────────────────
def plot_first_home_barrier():
    df = pd.read_csv("data/first_home_cost.csv")

    fig, axes = plt.subplots(1, 2, figsize=(14, 7), facecolor=DARK_BG)
    fig.suptitle(
        "THE OWNERSHIP BARRIER: WHAT IT COSTS BEFORE YOU OWN ANYTHING",
        fontsize=13, fontweight='bold', color=GOLD, y=0.97
    )

    labels = [f"R{int(p/1e6*10)/10}m\n{b}" for p, b in
              zip(df['home_price_zar'], df['price_band'])]
    x = np.arange(len(labels))

    deposit     = df['deposit_10pct'] / 1000
    td          = df['transfer_duty_zar'] / 1000
    conv        = df['conveyancing_zar'] / 1000
    bond        = df['bond_registration_zar'] / 1000
    deeds       = df['deeds_zar'] / 1000
    total       = df['total_upfront_cash_zar'] / 1000
    months_inc  = df['months_gross_income_for_upfront']

    # Left: Stacked upfront cash requirement
    ax = axes[0]
    ax.bar(x, deposit, label='10% Deposit',       color=TEAL,    alpha=0.85)
    ax.bar(x, td,      label='Transfer Duty',      color=CRIMSON, alpha=0.9,  bottom=deposit)
    ax.bar(x, conv,    label='Conveyancing',       color=GOLD,    alpha=0.85, bottom=deposit + td)
    ax.bar(x, bond,    label='Bond Registration',  color=AMBER,   alpha=0.85, bottom=deposit + td + conv)
    ax.bar(x, deeds,   label='Deeds Office',       color=SLATE,   alpha=0.85, bottom=deposit + td + conv + bond)

    for i, (tot, ti) in enumerate(zip(total, td)):
        ax.text(i, tot + 2, f'R{tot:.0f}k\ntotal', ha='center', fontsize=7.5, color=WHITE)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Cash Required Upfront (R thousands)", color=SLATE)
    ax.set_title("Day-Zero Cash Requirement to Buy a Home", color=WHITE)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f'R{v:.0f}k'))
    ax.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax.grid(axis='y', alpha=0.3)

    # Right: Months of gross income required
    ax2 = axes[1]
    bar_colors = [TEAL if m < 5 else GOLD if m < 5.5 else CRIMSON for m in months_inc]
    bars = ax2.bar(x, months_inc, color=bar_colors, alpha=0.85, width=0.55)
    for bar, m in zip(bars, months_inc):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                 f'{m:.1f} months', ha='center', fontsize=8, color=WHITE)

    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=8)
    ax2.set_ylabel("Months of Gross Income for Upfront Costs", color=SLATE)
    ax2.set_title("Months of Income Needed Before Move-In Day", color=WHITE)
    ax2.set_ylim(0, 8)
    ax2.axhline(4, color=GOLD, linestyle='--', lw=1.2, alpha=0.7, label='4-month benchmark')
    ax2.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=8)
    ax2.grid(axis='y', alpha=0.3)

    note = (
        "Transfer duty must be paid in full before property registration proceeds — cash, not financed.\n"
        "Combined with a 10% deposit and legal fees, home ownership demands 4-6 months of gross income "
        "before a single monthly bond payment is made."
    )
    fig.text(0.5, 0.01, note, ha='center', fontsize=7.5, color=SLATE, style='italic')

    plt.tight_layout(rect=[0, 0.06, 1, 0.95])
    plt.savefig("outputs/first_home_barrier.png", dpi=150, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close()
    print("✓ Saved: first_home_barrier.png")


# ── 9. BRACKET CREEP: THRESHOLD vs AVERAGE HOME PRICE ─────────────────────────
def plot_threshold_bracket_creep():
    years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
    # Transfer duty thresholds (historical)
    thresholds = [600000, 750000, 750000, 900000, 900000, 1000000,
                  1000000, 1000000, 1100000, 1100000, 1210000]
    # Average residential property prices (approximate, StatsSA / FNB House Price Index)
    avg_prices = [870000, 940000, 1010000, 1080000, 1150000, 1150000,
                  1200000, 1320000, 1480000, 1560000, 1640000]
    # % of buyers above threshold (estimated from price distribution)
    pct_above = [35, 40, 45, 42, 44, 40, 44, 52, 58, 61, 58]

    fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=DARK_BG)
    fig.suptitle(
        "BRACKET CREEP: THE THRESHOLD THAT NEVER KEEPS UP WITH REALITY",
        fontsize=13, fontweight='bold', color=GOLD, y=0.97
    )

    ax = axes[0]
    thresh_m = [t / 1e6 for t in thresholds]
    avg_m    = [p / 1e6 for p in avg_prices]

    ax.plot(years, avg_m,    color=CRIMSON, lw=2.5, marker='o', markersize=5,
            label='Average Home Price')
    ax.plot(years, thresh_m, color=TEAL,    lw=2.5, marker='s', markersize=5,
            linestyle='--', label='Transfer Duty Threshold')
    ax.fill_between(years, thresh_m, avg_m, where=[a > t for a, t in zip(avg_m, thresh_m)],
                    alpha=0.15, color=CRIMSON, label='Buyers above threshold')

    ax.set_ylabel("Price / Threshold (R millions)", color=SLATE)
    ax.set_title("Average Home Price vs Transfer Duty Threshold", color=WHITE)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f'R{v:.1f}m'))
    ax.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=9)
    ax.grid(True, alpha=0.3)

    ax2 = axes[1]
    bar_colors = [GOLD if p < 50 else CRIMSON for p in pct_above]
    bars = ax2.bar(years, pct_above, color=bar_colors, alpha=0.85, width=0.7)
    for bar, p in zip(bars, pct_above):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                 f'{p}%', ha='center', fontsize=8, color=WHITE)

    ax2.axhline(50, color=SLATE, linestyle=':', lw=1.2, alpha=0.7,
                label='Majority threshold')
    ax2.set_ylabel("Est. % of Buyers Paying Transfer Duty", color=SLATE)
    ax2.set_title("Share of Buyers Exposed to Transfer Duty", color=WHITE)
    ax2.set_ylim(0, 80)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f'{v:.0f}%'))
    ax2.legend(facecolor=PANEL_BG, edgecolor=GRID_LINE, fontsize=9)
    ax2.grid(axis='y', alpha=0.3)

    note = (
        "The transfer duty threshold rose from R600k (2015) to R1.21m (2025) — a 102% increase over 10 years.\n"
        "Average home prices rose ~88% over the same period. But the gap in 2022-2024 exposed the majority "
        "of buyers to a tax designed as a check on the wealthy."
    )
    fig.text(0.5, 0.01, note, ha='center', fontsize=7.5, color=SLATE, style='italic')

    plt.tight_layout(rect=[0, 0.06, 1, 0.95])
    plt.savefig("outputs/threshold_bracket_creep.png", dpi=150, bbox_inches='tight',
                facecolor=DARK_BG)
    plt.close()
    print("✓ Saved: threshold_bracket_creep.png")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("  TAX TRAP — EXTENDED MODULE")
    print("  Luxury Goods + Property Analysis")
    print("="*60 + "\n")

    plot_luxury_goods_landscape()
    plot_transfer_duty()
    plot_first_home_barrier()
    plot_threshold_bracket_creep()

    print("\n" + "="*60)
    print("  4 new charts saved to /outputs/")
    print("="*60 + "\n")
