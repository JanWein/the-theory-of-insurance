"""Numerically cross-check Chapter 4 derivatives and constructed examples."""

import json
import math
from pathlib import Path


def finite_difference(function, point, step=1e-5):
    return (function(point+step)-function(point-step))/(2*step)


checks = []
rows = []
for effort in [0.2,0.7,1.3,2.0]:
    p = 0.2 * math.exp(-effort)
    c0, c1 = 100-2*effort, 60-2*effort
    analytic = p * (math.log(c0)-math.log(c1)) - 2*((1-p)/c0+p/c1)
    def objective(e):
        probability = 0.2*math.exp(-e)
        return (1-probability)*math.log(100-2*e)+probability*math.log(60-2*e)
    numerical = finite_difference(objective,effort)
    checks.append(abs(analytic-numerical)<1e-8)
    rows.append({"effort":effort,"probability_reduction_derivative_error":abs(analytic-numerical)})

    severity = 40*math.exp(-effort)
    c0,c1 = 100-effort,100-effort-severity
    analytic = 0.1*severity/c1-(0.9/c0+0.1/c1)
    numerical = finite_difference(lambda e:0.9*math.log(100-e)+0.1*math.log(100-e-40*math.exp(-e)),effort)
    checks.append(abs(analytic-numerical)<1e-8)
    rows[-1]["severity_reduction_derivative_error"] = abs(analytic-numerical)

optimal = math.log(4)
grid = [j/10000 for j in range(60001)]
grid_optimum = min(grid,key=lambda e:2*e+8*math.exp(-e))
checks.append(abs(grid_optimum-optimal)<0.0001)


def savings(risk):
    def derivative(s):
        return -1/(50-s)+0.5/(40+s-risk)+0.5/(40+s+risk)
    lo,hi=0.0,49.0
    for _ in range(100):
        mid=(lo+hi)/2
        if derivative(mid)>0:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2


safe_saving,risky_saving=savings(0),savings(10)
checks.extend([abs(safe_saving-5)<1e-10,risky_saving>safe_saving])
report={
    "derivative_checks":rows,
    "observable_prevention":{
        "effort_analytic":optimal,"effort_grid":grid_optimum,
        "probability":0.2*math.exp(-optimal),"prevention_cost":2*optimal,
        "premium":8*math.exp(-optimal),"total_cost":2*optimal+8*math.exp(-optimal),
    },
    "severity_reduction":{"effort":optimal,"severity":40*math.exp(-optimal),"total_cost":optimal+4*math.exp(-optimal)},
    "illustrative_precautionary_saving":{"safe_income_saving":safe_saving,"mean_zero_10_income_risk_saving":risky_saving},
    "verification":{"checks":len(checks),"passed":sum(checks),"all_passed":all(checks)},
    "scope":"Constructed Chapter 4 examples and derivatives, not a general theorem audit.",
}
Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
if not all(checks):
    raise SystemExit('A Chapter 4 numerical check failed.')
