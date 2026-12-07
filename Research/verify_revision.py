"""Verify the worked examples introduced in the revised edition."""

import itertools
import json
import math
from fractions import Fraction as F
from pathlib import Path


checks = {}


def check(name, actual, expected):
    checks[name] = actual == expected


def portfolio_moments(limit):
    """Enumerate independent exposure outcomes without a random-sum formula."""
    events = ((0, F(3, 4)), (50, F(1, 8)), (min(150, limit), F(1, 8)))
    mass = mean = second = F(0)
    for history in itertools.product(events, repeat=8):
        size = sum(event[0] for event in history)
        weight = math.prod(event[1] for event in history)
        mass += weight
        mean += weight * size
        second += weight * size**2
    return mass, mean, second - mean**2


full = portfolio_moments(150)
capped = portfolio_moments(100)
check("all_exposure_paths_sum_to_one", (full[0], capped[0]), (1, 1))
check("full_mean", full[1], 200)
check("full_variance", full[2], 20000)
check("capped_mean", capped[1], 150)
check("capped_variance", capped[2], F(19375, 2))
check("loss_cost_per_exposure", (full[1] / 8, capped[1] / 8), (25, F(75, 4)))

observed = ((40, 60, 72), (50, 75), (60,))
factors = []
for j in range(2):
    matched = [row for row in observed if len(row) > j + 1]
    factors.append(F(sum(row[j + 1] for row in matched), sum(row[j] for row in matched)))
check("matched_development_factors", factors, [F(3, 2), F(6, 5)])
ultimate = [row[-1] * math.prod(factors[len(row) - 1:]) for row in observed]
unpaid = [u - row[-1] for u, row in zip(ultimate, observed)]
check("cohort_ultimates", ultimate, [72, 90, 108])
check("cohort_unpaid", unpaid, [0, 15, 48])
check("total_unpaid", sum(unpaid), 63)
revised_ultimate = 99 * factors[1]
revised_unpaid = revised_ultimate - 99
check("revised_unpaid", revised_unpaid, F(99, 5))
check("incurred_revision", (99 - 60) + revised_unpaid - unpaid[-1], F(54, 5))
check("prior_unpaid_fraction", 1 - 1 / math.prod(factors), F(4, 9))

claims = (70, 110)
for label, assets, target in [("matched", (80, 120), (0, 0, 10)),
                              ("mismatched", (120, 80), (F(1, 2), 15, 10))]:
    surplus = [a - b for a, b in zip(assets, claims)]
    default = F(sum(s < 0 for s in surplus), 2)
    shortfall = F(sum(max(-s, 0) for s in surplus), 2)
    check(label + "_joint_states", (default, shortfall, F(sum(surplus), 2)), target)
    check(label + "_marginal_assets", sorted(assets), [80, 120])

histories = {}
for sequence in itertools.product((0, 40), repeat=2):
    balances = tuple(15 + 20 * t - sum(sequence[:t]) for t in (1, 2))
    probability = math.prod(F(1, 4) if loss else F(3, 4) for loss in sequence)
    histories[sequence] = (balances, probability)
check("reversed_claim_order_same_terminal", histories[(0, 40)][0][-1], histories[(40, 0)][0][-1])
check("path_crossing", sum(p for a, p in histories.values() if min(a) < 0), F(1, 4))
check("terminal_deficit", sum(p for a, p in histories.values() if a[-1] < 0), F(1, 16))
required_buffers = [max(0, *(sum(s[:t]) - 20 * t for t in (1, 2))) for s in histories]
check("all_path_buffer", max(required_buffers), 40)

for closing_reserve, target in [(50, (80, F(105, 100), 3)), (60, (90, F(115, 100), -7))]:
    incurred_claims = 60 + closing_reserve - 30
    check(f"underwriting_at_reserve_{closing_reserve}",
          (incurred_claims, F(incurred_claims + 25, 100), 100 - incurred_claims - 25 + 8), target)

assets = (80, 120)
promised = [100 + F(1, 2) * max(a - 100, 0) for a in assets]
check("participating_promises", promised, [100, 110])
paid = [min(a, b) for a, b in zip(assets, promised)]
check("participating_paid", paid, [80, 110])
check("participating_shortfall", [b - y for b, y in zip(promised, paid)], [20, 0])
check("participating_equity", [a - y for a, y in zip(assets, paid)], [0, 10])

bankruptcy_probability = F(1, 10)
invoice_loss = 100 - 40
credit_promise = F(4, 5) * invoice_loss
check("credit_expected_payment", bankruptcy_probability * credit_promise, F(24, 5))
check("credit_limited_expected_payment", bankruptcy_probability * 30, 3)
check("credit_retained_losses", (invoice_loss - credit_promise, invoice_loss - 30), (12, 30))

report = {
    "scope": "Exact arithmetic and complete path enumeration for the added worked examples.",
    "passed": sum(checks.values()),
    "total": len(checks),
    "checks": checks,
}
Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(f"{report['passed']}/{report['total']} revision checks passed.")
if not all(checks.values()):
    raise SystemExit("Failed: " + ", ".join(name for name, result in checks.items() if not result))
