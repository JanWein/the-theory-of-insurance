"""Independent numerical checks of examples in English Chapters 1--3.

These computations validate specified examples and identities. They are not a
proof of all propositions or a completion check for the book.
"""

import json
import math
from pathlib import Path


def binomial(n, p):
    return [math.comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]


records = {}
sqrt_eu = 0.9 * math.sqrt(100) + 0.1 * math.sqrt(60)
log_eu = 0.9 * math.log(100) + 0.1 * math.log(60)
records["reservation_values"] = {
    "sqrt_ce": sqrt_eu**2,
    "sqrt_reservation": 100 - sqrt_eu**2,
    "sqrt_risk_premium": 96 - sqrt_eu**2,
    "log_expected_utility": log_eu,
    "log_ce": math.exp(log_eu),
    "log_reservation": 100 - math.exp(log_eu),
    "small_risk_sqrt_approximation": 144 / (4 * 96),
}
records["two_households"] = {
    "sqrt_expected_utility": 0.81 * 10 + 0.18 * math.sqrt(80) + 0.01 * math.sqrt(60),
    "log_expected_utility": 0.81 * math.log(100) + 0.18 * math.log(80) + 0.01 * math.log(60),
    "variance": sum(p * (c - 96)**2 for p, c in [(0.81,100),(0.18,80),(0.01,60)]),
}
probabilities = [0.7125, 0.275, 0.0125]
records["heterogeneous_members"] = {
    "uninsured_eu": [(1-p) * 10 + p * math.sqrt(60) for p in [0.05, 0.25]],
    "equal_sharing_eu": sum(p * math.sqrt(100 - 20*k) for k,p in enumerate(probabilities)),
    "balanced_eu": [sum(p * math.sqrt(100 - 20*k + d) for k,p in enumerate(probabilities)) for d in [4,-4]],
}
records["quantile_buffers"] = []
for n in [1, 10, 100]:
    weights = binomial(n, 0.1)
    cumulative = 0
    for k, weight in enumerate(weights):
        cumulative += weight
        if cumulative >= 0.99:
            break
    records["quantile_buffers"].append({
        "n": n, "claim_quantile": 40*k, "capital_total": 40*k-4*n,
        "capital_per_member": (40*k-4*n)/n,
        "actual_default_probability": sum(weights[k+1:]),
    })

records["equal_correlation_example"] = {
    "variance": 144 * (0.1 + 0.9/100),
    "standard_deviation": math.sqrt(144 * (0.1 + 0.9/100)),
    "effective_size": 100 / (1 + 99*0.1),
}
records["common_environment"] = [{"n":n,"variance":1600 * (0.08/n + 0.01)} for n in [1,10,100]]

checks = []
for n in [1,2,10,100]:
    weights = binomial(n, 0.1)
    mean = sum(weight * 40*k/n for k,weight in enumerate(weights))
    variance = sum(weight * (40*k/n-4)**2 for k,weight in enumerate(weights))
    checks.append(abs(mean-4) < 1e-10)
    checks.append(abs(variance-144/n) < 1e-10)
    # Enumerated equal sharing satisfies the resource identity in every state.
    checks.extend(abs(n*(100-40*k/n)-(100*n-40*k)) < 1e-9 for k in range(n+1))
checks.append(records["heterogeneous_members"]["balanced_eu"][0] < records["heterogeneous_members"]["uninsured_eu"][0])
checks.append(records["two_households"]["sqrt_expected_utility"] > sqrt_eu)
checks.append(records["two_households"]["log_expected_utility"] > log_eu)
checks.extend(row["actual_default_probability"] <= 0.01 + 1e-12 for row in records["quantile_buffers"])

records["verification"] = {"checks":len(checks),"passed":sum(checks),"all_passed":all(checks)}
Path(__file__).with_suffix(".json").write_text(json.dumps(records, indent=2), encoding="utf-8")
print(json.dumps(records, indent=2))
if not all(checks):
    raise SystemExit("A foundational numerical check failed.")
