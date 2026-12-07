"""Reproduce the book's diagrams from their stated examples.

Run with a Python environment containing ReportLab. Optional positional names
restrict regeneration to a subset. Web illustrations use the same drawings.
"""

import argparse
import math

from reportlab.graphics.shapes import Drawing

from figure_style import (COPPER, GRID, INK, MINT, MUTED, PALE, PAPER, RULE, TEAL, WARM,
                          WHITE, Plot, area, arrow, dot, hatch, line, rect, save, swatches, text)

DASH = [5, 3]
DOTS = [1.4, 2.5]


def collective_sharing():
    d = Drawing(400, 171)
    for x, title, values in ((0, "After the loss", (60, 100)), (211, "After the transfer", (80, 80))):
        rect(d, x, 26, 189, 145, fill=PAPER, radius=5)
        text(d, x + 13, 148, title, bold=True, size=12)
        for y, label, value in zip((103, 55), ("Household with loss", "Other household"), values):
            text(d, x + 13, y + 22, label, color=MUTED, size=9)
            rect(d, x + 13, y, 131, 12, fill=GRID, radius=2)
            rect(d, x + 13, y, 1.31 * value, 12, fill=TEAL if x else INK, radius=2)
            text(d, x + 175, y + 1, value, bold=True, align="end")
    arrow(d, 193, 91, 207, 91)
    text(d, 200, 8, "Total resources in both allocations  160", bold=True, align="middle")
    return d


def pooling():
    plot = Plot((0, 3), (0, 12), [0, 1, 2, 3], [0, 3, 6, 9, 12],
                "Pool members (log scale)", "Standard deviation per member",
                x_labels=["1", "10", "100", "1,000"])
    xs = [n / 45 for n in range(136)]
    for rho, color, dash in [(0, TEAL, None), (0.01, INK, DASH), (0.1, COPPER, DOTS)]:
        plot.series([(x, 12 * math.sqrt(rho + (1 - rho) / 10**x)) for x in xs], color, dash=dash)
    swatches(plot.drawing, [(42, "Independent", TEAL, None),
                           (153, "Correlation 0.01", INK, DASH),
                           (267, "Correlation 0.10", COPPER, DOTS)])
    return plot.drawing


def promise_performance():
    d = Drawing(400, 163)
    x, unit = 137, 2.8
    boundary = x + 40 * unit
    line(d, boundary, 26, boundary, 140, color=MUTED, dash=DOTS)
    text(d, boundary, 148, "Assets 40", bold=True, align="middle")
    for y, label, paid, equity, missing in [
        (111, "No claims", 0, 40, 0), (74, "One claim", 40, 0, 0), (37, "Two claims", 40, 0, 40)
    ]:
        text(d, 10, y + 7, label, bold=True)
        if equity:
            rect(d, x, y, equity * unit, 20, fill=GRID)
            text(d, x + equity * unit / 2, y + 6, equity, align="middle", bold=True)
        if paid:
            rect(d, x, y, paid * unit, 20, fill=TEAL)
            text(d, x + paid * unit / 2, y + 6, paid, align="middle", bold=True, color=WHITE)
        if missing:
            hatch(d, boundary, y, missing * unit, 20)
            rect(d, boundary + 44, y + 2, 24, 16, fill=WARM)
            text(d, boundary + 56, y + 6, missing, align="middle", bold=True, color=COPPER)
    swatches(d, [(28, "Paid to claimants", TEAL, "box"),
                 (168, "Equity residual", GRID, "box"), (285, "Unpaid promise", COPPER, "hatch")])
    return d


def contract_shapes():
    plot = Plot((0, 60), (0, 60), [0, 20, 40, 60], [0, 20, 40, 60],
                "Loss", "Indemnity")
    plot.series([(0, 0), (10, 0), (60, 50)], INK)
    plot.series([(0, 0), (60, 42)], TEAL, dash=DASH)
    plot.series([(0, 0), (10, 0), (40, 30), (60, 30)], COPPER, dash=DOTS)
    swatches(plot.drawing, [(40, "Deductible 10", INK, None), (157, "70% cover", TEAL, DASH),
                           (270, "Limit 30", COPPER, DOTS)])
    return plot.drawing


def effort_coverage():
    plot = Plot((0, 40), (0, 55), [0, 10, 20, 30, 40], [0, 10, 20, 30, 40, 50],
                "Indemnity b", "Utility gain or cost (×1,000)")
    ratio = math.exp(0.05)
    crossing = (100 - 60 * ratio) / (0.1 + 0.9 * ratio)

    def gain(b):
        return 100 * math.log((100 - 0.1 * b) / (60 + 0.9 * b))

    implemented = [crossing * i / 90 for i in range(91)]
    counterfactual = [crossing + (40 - crossing) * i / 18 for i in range(19)]
    plot.series([(b, gain(b)) for b in implemented], TEAL)
    plot.series([(b, gain(b)) for b in counterfactual], MUTED, dash=DASH)
    plot.series([(0, 5), (40, 5)], COPPER, dash=DOTS)
    plot.marker(crossing, 5, COPPER)
    text(plot.drawing, plot.x(crossing) - 7, plot.y(5) + 10, "35.30", bold=True, align="end")
    swatches(plot.drawing, [(30, "Prevention gain", TEAL, None),
                           (157, "Counterfactual", MUTED, DASH), (290, "Effort cost", COPPER, DOTS)])
    return plot.drawing


def selection_costs():
    plot = Plot((0, 1), (0, 16), [0, 0.25, 0.5, 0.75, 1], [0, 4, 8, 12, 16],
                "Fraction insured", "Value or cost per policy")
    for values, color, dash in [((14, 6), INK, None), ((12, 8), TEAL, DASH),
                                 ((12, 4), COPPER, DOTS)]:
        plot.series([(0, values[0]), (1, values[1])], color, dash=dash)
    line(plot.drawing, plot.x(0.5), plot.y(0), plot.x(0.5), plot.y(10), color=MUTED, dash=DOTS)
    plot.marker(0.5, 10)
    text(plot.drawing, plot.x(0.5) + 6, plot.y(10) + 8, "E", bold=True)
    swatches(plot.drawing, [(42, "Willingness to pay", INK, None),
                           (180, "Average cost", TEAL, DASH), (291, "Marginal cost", COPPER, DOTS)])
    return plot.drawing


def screening_menu():
    plot = Plot((0, 40), (-2, 12), [0, 10, 20, 30, 40], [-2, 0, 2, 4, 6, 8, 10, 12],
                "Indemnity b", "Premium P", height=216, bottom=61)

    def utility(p, b, premium):
        return (1 - p) * math.log(100 - premium) + p * math.log(60 + b - premium)

    level_high = math.log(90)
    lo, hi = 0, 40
    for _ in range(50):
        middle = (lo + hi) / 2
        if utility(0.25, middle, 0.05 * middle) < level_high:
            lo = middle
        else:
            hi = middle
    b_low = (lo + hi) / 2
    level_low = utility(0.05, b_low, 0.05 * b_low)

    def premium_at(p, b, level):
        lower, upper = -5, 15
        for _ in range(48):
            middle = (lower + upper) / 2
            if utility(p, b, middle) > level:
                lower = middle
            else:
                upper = middle
        return (lower + upper) / 2

    for p, level, color in [(0.05, level_low, TEAL), (0.25, level_high, INK)]:
        plot.series([(b * 0.25, premium_at(p, b * 0.25, level)) for b in range(161)], color)
        plot.series([(0, 0), (40, 40 * p)], color, dash=DASH, width=1.15)
    plot.marker(b_low, 0.05 * b_low)
    plot.marker(40, 10, INK)
    text(plot.drawing, plot.x(b_low) + 7, plot.y(0.05 * b_low) - 11, "Low-risk contract",
         color=TEAL, size=9, bold=True)
    text(plot.drawing, plot.x(40) - 7, plot.y(10) + 9, "High-risk contract",
         color=INK, size=9, bold=True, align="end")
    swatches(plot.drawing, [(43, "Low-type indifference", TEAL, None),
                           (229, "High-type indifference", INK, None)], y=18)
    swatches(plot.drawing, [(43, "Low-risk fair price", TEAL, DASH),
                           (229, "High-risk fair price", INK, DASH)], y=5)
    return plot.drawing


def claims_triangle():
    d = Drawing(400, 176)
    centers = [115, 177, 239, 309, 372]
    sizes = [49, 49, 49, 58, 52]
    text(d, 0, 145, "Cohort", color=MUTED, bold=True)
    text(d, 177, 165, "Development age", size=10, align="middle", bold=True)
    for x, value in zip(centers, ("1", "2", "3", "Ultimate", "Unpaid")):
        text(d, x, 145, value, color=MUTED, bold=True, align="middle")
    for row, values in enumerate(((40, 60, 72, 72, 0), (50, 75, 90, 90, 15),
                                  (60, 90, 108, 108, 48))):
        y = 110 - row * 32
        text(d, 0, y + 7, ("Oldest", "Middle", "Youngest")[row], color=INK, bold=True)
        for j, (x, w, value) in enumerate(zip(centers, sizes, values)):
            if j < 3 and j <= 2 - row:
                fill, border, dash = PALE, None, None
            elif j < 3:
                fill, border, dash = PAPER, MUTED, DASH
            else:
                fill, border, dash = (WARM if j == 4 else GRID), None, None
            rect(d, x - w / 2, y, w, 24, fill=fill, stroke=border, dash=dash, radius=2)
            text(d, x, y + 7, value, align="middle", bold=j >= 3, color=COPPER if j == 4 else INK)
    swatches(d, [(19, "Observed paid", PALE, "box"), (150, "Projected paid", MUTED, DASH),
                 (277, "Unpaid estimate", WARM, "box")])
    return d


def joint_states():
    d = Drawing(400, 207)
    for x, title, assets, short in [(0, "Assets match claims", (80, 120), 0),
                                     (207, "Assets fall as claims rise", (120, 80), 30)]:
        rect(d, x, 27, 193, 180, radius=5, fill=PAPER)
        text(d, x + 11, 188, title, bold=True, size=11)
        base, scale = 66, 0.83
        line(d, x + 13, base, x + 181, base, color=RULE)
        for j, b in enumerate((70, 110)):
            bar_x, a = x + 22 + j * 84, assets[j]
            rect(d, bar_x, base, 24, a * scale, fill=TEAL)
            rect(d, bar_x + 28, base, 24, b * scale, stroke=INK, dash=DASH)
            if j == 1 and short:
                hatch(d, bar_x + 28, base + a * scale, 24, short * scale)
            text(d, bar_x + 12, base + a * scale + 4, a, align="middle", size=9, color=TEAL)
            text(d, bar_x + 40, base + b * scale + 4, b, align="middle", size=9)
            text(d, bar_x + 26, 50, ["Low claims", "High claims"][j], align="middle", size=9)
        text(d, x + 11, 34, "Shortfall 30 in high state" if short else "No shortfall",
             size=9, color=COPPER if short else TEAL, bold=True)
    swatches(d, [(26, "Assets", TEAL, "box"), (145, "Claims promised", INK, DASH),
                 (281, "Shortfall", COPPER, "hatch")])
    return d


def assets_rates():
    plot = Plot((1, 5), (80, 125), [1, 2, 3, 4, 5], [80, 90, 100, 110, 120],
                "Continuous yield (%)", "Present value")
    rates = [1 + j / 50 for j in range(201)]
    plot.series([(x, 110 * math.exp(-2 * (x / 100 - 0.03))) for x in rates], TEAL)
    plot.series([(x, 100 * math.exp(-10 * (x / 100 - 0.03))) for x in rates], INK, dash=DASH)
    x = plot.x(3)
    line(plot.drawing, x, plot.y(100), x, plot.y(110), color=COPPER, width=1.3)
    text(plot.drawing, x + 5, plot.y(105) - 3, "10", color=COPPER, bold=True)
    swatches(plot.drawing, [(43, "Assets mature at year 2", TEAL, None),
                           (215, "Liability due at year 10", INK, DASH)])
    return plot.drawing


def floor_plot():
    plot = Plot((60, 140), (60, 140), [60, 80, 100, 120, 140], [60, 80, 100, 120, 140],
                "Investment account at maturity", "Promised benefit")
    area(plot.drawing, [(plot.x(x), plot.y(y)) for x, y in ((60, 60), (100, 100), (60, 100))], WARM)
    plot.series([(60, 60), (140, 140)], MUTED, dash=DASH)
    plot.series([(60, 100), (100, 100), (140, 140)], TEAL)
    x = plot.x(80)
    line(plot.drawing, x, plot.y(80), x, plot.y(100), color=COPPER, width=1.2)
    plot.marker(80, 100)
    text(plot.drawing, x + 5, plot.y(91) - 3, "Extra 20", color=COPPER, bold=True, size=9)
    swatches(plot.drawing, [(51, "Account only", MUTED, DASH), (204, "Account with guarantee", TEAL, None)])
    return plot.drawing


def ruin_paths():
    plot = Plot((0, 2), (-15, 45), [0, 1, 2], [-10, 0, 10, 20, 30, 40],
                "Payment date", "Cash after scheduled payments")
    plot.series([(0, 0), (2, 0)], MUTED, dash=DOTS, width=1.2)
    plot.series([(0, 15), (1, 35), (2, 15)], TEAL)
    plot.series([(0, 15), (1, -5)], COPPER)
    plot.series([(1, -5), (2, 15)], COPPER, dash=DASH)
    for x, y, color in [(0, 15, INK), (1, 35, TEAL), (1, -5, COPPER), (2, 15, INK)]:
        plot.marker(x, y, color)
    text(plot.drawing, plot.x(1) - 7, plot.y(-5) - 12, "First payment fails", size=9,
         color=COPPER, bold=True, align="end")
    text(plot.drawing, plot.x(2) - 6, plot.y(15) + 27, "Same terminal balance",
         size=9, bold=True, align="end")
    swatches(plot.drawing, [(32, "Quiet period first", TEAL, None),
                           (163, "Large claim first", COPPER, None),
                           (289, "After the breach", COPPER, DASH)])
    return plot.drawing


def treaties():
    plot = Plot((0, 300), (0, 200), [0, 100, 200, 300], [0, 50, 100, 150, 200],
                "Gross claims", "Promised ceded payment")
    plot.series([(0, 0), (300, 150)], INK)
    plot.series([(0, 0), (100, 0), (300, 200)], TEAL, dash=DASH)
    plot.series([(0, 0), (100, 0), (200, 100), (300, 100)], COPPER, dash=DOTS)
    swatches(plot.drawing, [(40, "50% share", INK, None), (164, "Above 100", TEAL, DASH),
                           (276, "Limit 100", COPPER, DOTS)])
    return plot.drawing


def learning():
    plot = Plot((0, 100), (0, 8), [0, 25, 50, 75, 100], [0, 2, 4, 6, 8],
                "Observed periods", "Next expected loss")
    for frequency, color, dash in [(0, INK, None), (0.1, TEAL, DASH), (0.2, COPPER, DOTS)]:
        plot.series([(t, 40 * (2 + frequency * t) / (20 + t)) for t in range(0, 101, 10)], color, dash=dash)
    swatches(plot.drawing, [(42, "0% frequency", INK, None), (161, "10% frequency", TEAL, DASH),
                           (277, "20% frequency", COPPER, DOTS)])
    return plot.drawing


def renewal():
    d = Drawing(400, 151)
    panels = [
        (0, 123, "Inception", "3.60", "Initial premium", "2.00 for expected claims"),
        (138, 113, "Held in assets", "1.60", "Prefunding", "For later coverage"),
        (266, 134, "Renewal", "2.00", "Common premium", "3.60 in expected claims"),
    ]
    for x, width, title, value, subtitle, note in panels:
        rect(d, x, 31, width, 105, fill=PALE if x == 138 else PAPER, radius=4)
        text(d, x + 10, 117, title, bold=True)
        text(d, x + 10, 86, value, color=TEAL, bold=True, size=23)
        text(d, x + 10, 68, subtitle, color=INK, size=10)
        text(d, x + 10, 46, note, color=MUTED, size=9)
    arrow(d, 124, 84, 136, 84)
    arrow(d, 252, 84, 264, 84)
    text(d, 200, 11, "Renewal funding gap   0.20 × (10 - 2) = 1.60", bold=True, align="middle")
    return d


def public_welfare():
    def welfare(benefit):
        low, high = 0, 0.3
        for _ in range(50):
            e = (low + high) / 2
            p = 0.3 - e
            c_employed = 100 - benefit * p / (1 - p)
            target = 2 * e - math.log(c_employed / (60 + benefit))
            if target < 0:
                low = e
            else:
                high = e
        e = (low + high) / 2
        p = 0.3 - e
        return (1 - p) * math.log(100 - benefit * p / (1 - p)) + p * math.log(60 + benefit) - e**2

    baseline = welfare(0)
    y = lambda b: 1000 * (welfare(b) - baseline)
    plot = Plot((0, 14), (-4, 2), [0, 2, 4, 6, 8, 10, 12, 14], [-4, -3, -2, -1, 0, 1, 2],
                "Unemployment benefit", "Welfare relative to no benefit (×1,000)")
    plot.series([(0, 0), (14, 0)], MUTED, dash=DOTS, width=0.9)
    plot.series([(i / 10, y(i / 10)) for i in range(141)], TEAL)
    b = 5.009258
    plot.marker(b, y(b), COPPER)
    text(plot.drawing, plot.x(b) + 8, plot.y(y(b)) + 7, "Maximum at 5.01", color=COPPER, size=9, bold=True)
    return plot.drawing


def care_floor():
    plot = Plot((0, 60), (40, 100), [0, 12.5, 30, 45, 60], [40, 60, 80, 100],
                "Private care indemnity", "Financial consumption")
    plot.series([(0, 100), (60, 88)], INK)
    plot.series([(0, 50), (12.5, 50), (60, 88)], TEAL, dash=DASH)
    swatches(plot.drawing, [(69, "Healthy", INK, None), (229, "Care needed", TEAL, DASH)])
    return plot.drawing


def participation():
    plot = Plot((60, 140), (60, 140), [60, 80, 100, 120, 140], [60, 80, 100, 120, 140],
                "Investment account at maturity", "Promised benefit")
    plot.series([(60, 60), (140, 140)], MUTED, dash=DASH)
    plot.series([(60, 100), (140, 100)], INK, dash=DOTS)
    plot.series([(60, 100), (100, 100), (140, 120)], TEAL)
    plot.marker(120, 110)
    text(plot.drawing, plot.x(120) + 10, plot.y(110) + 7, "110", color=TEAL, bold=True, size=9)
    swatches(plot.drawing, [(30, "Investment-linked", MUTED, DASH),
                           (169, "Fixed 100", INK, DOTS), (275, "50% participation", TEAL, None)])
    return plot.drawing


def credit_recovery():
    d = Drawing(400, 169)
    x, unit = 138, 2.48
    text(d, x + 100 * unit, 154, "Invoice 100", align="end", bold=True)
    for y, label, paid, unpaid in [(113, "Without cover", 0, 60),
                                    (76, "Credible cover", 48, 12), (39, "Limited backing", 30, 30)]:
        text(d, 7, y + 7, label, bold=True)
        rect(d, x, y, 40 * unit, 21, fill=INK)
        text(d, x + 20 * unit, y + 7, 40, align="middle", color=WHITE, bold=True)
        if paid:
            rect(d, x + 40 * unit, y, paid * unit, 21, fill=TEAL)
            text(d, x + (40 + paid / 2) * unit, y + 7, paid, align="middle", color=WHITE, bold=True)
        unpaid_x = x + (40 + paid) * unit
        hatch(d, unpaid_x, y, unpaid * unit, 21)
        center = unpaid_x + unpaid * unit / 2
        rect(d, center - 11, y + 3, 22, 15, fill=WARM)
        text(d, center, y + 7, unpaid, align="middle", color=COPPER, bold=True)
    swatches(d, [(10, "Debtor recovery", INK, "box"), (151, "Insurance paid", TEAL, "box"),
                 (281, "Retained loss", COPPER, "hatch")])
    return d


def network():
    plot = Plot((-0.5, 2.5), (0, 1), [0, 1, 2], [0, 0.2, 0.4, 0.6, 0.8, 1],
                "Affected organizations", "Probability")
    d = plot.drawing
    for j, (shared, solo) in enumerate(zip((0.81, 0.09, 0.10),
                                          (0.855**2, 2 * 0.145 * 0.855, 0.145**2))):
        x, y = plot.x(j), plot.y(0)
        rect(d, x - 27, y, 24, plot.y(shared) - y, fill=TEAL)
        rect(d, x + 3, y, 24, plot.y(solo) - y, fill=GRID, stroke=MUTED)
    swatches(d, [(45, "Connected network", TEAL, "box"), (207, "Independent benchmark", GRID, "box")])
    return d


def motif():
    """A cover graphic of individual observations, aggregation, and layers."""
    d = Drawing(400, 223)
    rect(d, 0, 0, 400, 223, fill=INK, radius=4)
    faint = TEAL
    for x in range(25, 380, 14):
        line(d, x, 25, x, 198, color=faint, width=0.28)
    for y in range(25, 199, 14):
        line(d, 25, y, 375, y, color=faint, width=0.28)
    for row in range(9):
        for col in range(7):
            x, y = 33 + 12 * col, 59 + 13 * row
            accent = (row * 7 + col) in {3, 12, 26, 42, 48, 56}
            dot(d, x, y, radius=2.8 if accent else 1.55,
                color=MINT if accent else RULE, stroke=None)
    for y in (61, 87, 113, 139, 165):
        line(d, 119, y, 172, 113, color=MINT, width=0.6)
    for radius in (49, 40, 31, 22, 13):
        dot(d, 203, 113, radius=radius, color=None, stroke=TEAL if radius >= 31 else MINT)
    dot(d, 203, 113, radius=5, color=MINT)
    for y, width, fill in [(64, 82, TEAL), (90, 66, MINT), (116, 49, RULE), (142, 31, COPPER)]:
        line(d, 247, 113, 283, y + 7, color=MINT, width=0.6)
        rect(d, 285, y, width, 14, fill=fill, radius=1)
    for x, word in [(33, "EXPOSURES"), (177, "COLLECTIVE"), (285, "PAYMENT LAYERS")]:
        text(d, x, 31, word, color=RULE, size=7.6, bold=True)
    return d


FIGURES = {
    "collective-sharing": collective_sharing,
    "pooling-diversification": pooling,
    "promise-performance": promise_performance,
    "contract-shapes": contract_shapes,
    "effort-coverage": effort_coverage,
    "selection-costs": selection_costs,
    "screening-menu": screening_menu,
    "claims-triangle": claims_triangle,
    "joint-asset-liability-states": joint_states,
    "asset-liability-rates": assets_rates,
    "guarantee-floor": floor_plot,
    "ruin-paths": ruin_paths,
    "reinsurance-treaties": treaties,
    "experience-premiums": learning,
    "renewal-funding": renewal,
    "public-benefit-tradeoff": public_welfare,
    "care-consumption-floor": care_floor,
    "participating-payoffs": participation,
    "credit-recovery": credit_recovery,
    "network-claim-counts": network,
    "insurance-motif": motif,
}

WEB_FIGURES = {"insurance-motif", "pooling-diversification", "joint-asset-liability-states", "guarantee-floor"}


def make(names):
    for name in names:
        save(name, FIGURES[name](), web=name in WEB_FIGURES)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="Generate only these named figures")
    options = parser.parse_args()
    unknown = set(options.names) - set(FIGURES)
    if unknown:
        parser.error("Unknown figure: " + ", ".join(sorted(unknown)))
    make(options.names or FIGURES)
    print(f"Generated {len(options.names or FIGURES)} vector drawings.")
