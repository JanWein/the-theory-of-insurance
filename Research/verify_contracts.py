"""Independent numerical checks of constructed examples in Chapters 5--8.

Enumeration, constrained searches, and finite differences complement the
analytical arguments. They do not prove the unimplemented remainder of the book.
"""

from pathlib import Path
import json
import math

checks = []
results = {}

weights = [math.comb(10,k)*0.1**k*0.9**(10-k) for k in range(11)]
payout = sum(prob*min(40,40*k) for k,prob in enumerate(weights))
residual = sum(prob*max(40-40*k,0) for k,prob in enumerate(weights))
conditional_recovery = sum(math.comb(9,j)*0.1**j*0.9**(9-j)/(j+1) for j in range(10))
checks.extend([abs(payout+residual-40)<1e-11,abs(conditional_recovery-payout/40)<1e-11])
for k in range(11):
    checks.append(abs(min(400,40*k)+max(400-40*k,0)-400)<1e-12)
results['chapter5'] = {
    'default_probability':sum(weights[2:]),'expected_total_actual_payment':payout,
    'expected_equity_residual':residual,'conditional_default_probability':1-0.9**9,
    'expected_recovery_given_own_loss':conditional_recovery,
    'fully_backed_capital':360,'fully_backed_expected_equity':sum(prob*(400-40*k) for k,prob in enumerate(weights)),
}

probabilities,losses = [0.8,0.15,0.05],[0,20,60]
a,loading = 0.03,0.25
deductible = math.log(4/3)/a
def contract_value(indemnities):
    expected = sum(p*i for p,i in zip(probabilities,indemnities))
    premium = (1+loading)*expected
    utility = sum(p*-math.exp(-a*(100-premium-x+i)) for p,x,i in zip(probabilities,losses,indemnities))
    return utility,premium,expected

analytic_indemnities = [max(x-deductible,0) for x in losses]
u_ded,premium,indemnity_budget = contract_value(analytic_indemnities)
best_grid_d = max((j/1000 for j in range(60001)),key=lambda d:contract_value([max(x-d,0) for x in losses])[0])
gamma=indemnity_budget/6
u_coin = contract_value([gamma*x for x in losses])[0]
lower=max(0,(indemnity_budget-0.05*60)/0.15)
upper=min(20,indemnity_budget/0.15)
alternative_values=[]
for j in range(20001):
    i20=lower+(upper-lower)*j/20000
    i60=(indemnity_budget-0.15*i20)/0.05
    value,price,expected=contract_value([0,i20,i60])
    alternative_values.append(value)
    if j in [0,10000,20000]:
        checks.append(abs(expected-indemnity_budget)<1e-10)
checks.extend([abs(best_grid_d-deductible)<0.001,u_ded>=max(alternative_values)-1e-12,u_ded>u_coin])
binary_b=40-math.log(0.125*0.9/(0.1*0.875))/0.03
results['chapter6']={
    'deductible':deductible,'premium':premium,'expected_indemnity':indemnity_budget,
    'deductible_global_grid':best_grid_d,'same_budget_coinsurance':gamma,
    'deductible_utility':u_ded,'coinsurance_utility':u_coin,
    'best_other_fixed_budget_grid_utility':max(alternative_values),
    'binary_loaded_cara_coverage':binary_b,'binary_loaded_cara_premium':0.125*binary_b,
}

states=[(0.08,1,1),(0.02,1,0),(0.045,0,1),(0.855,0,0)]
def index_utility(b):
    return sum(p*math.sqrt(100-0.125*b-40*loss+b*z) for p,loss,z in states)
def index_derivative(b):
    return sum(p*(z-0.125)/(2*math.sqrt(100-0.125*b-40*loss+b*z)) for p,loss,z in states)
lo,hi=0.0,40.0
for _ in range(100):
    mid=(lo+hi)/2
    if index_derivative(mid)>0: lo=mid
    else: hi=mid
index_b=(lo+hi)/2
audit=(math.log(110)-math.log(100))/(math.log(110)-math.log(80))
audit_advantage=(1-audit)*math.log(110)+audit*math.log(80)-math.log(100)
checks.extend([abs(index_derivative(index_b))<1e-12,index_utility(index_b)>index_utility(0),index_utility(index_b)>index_utility(40),abs(audit_advantage)<1e-12])
for x in [25,40,60]:
    gain=lambda t:math.log(80)-math.log(100-t)-(t-20+2)/80
    numerical=(gain(x+1e-5)-gain(x-1e-5))/(2e-5)
    checks.append(abs(numerical-(1/(100-x)-1/80))<1e-8)
results['chapter7']={
    'audit_probability_log':audit,'audit_probability_riskneutral':1/3,
    'optimal_index_payment':index_b,'optimal_index_premium':0.125*index_b,
    'index_utility_at_optimum':index_utility(index_b),'index_utility_at_zero':index_utility(0),
    'index_utility_at_40':index_utility(40),
}

p0,p1,psi=0.2,0.1,0.005
ratio=math.exp(psi/(p0-p1))
c0=96/(0.9+0.1/ratio)
c1=c0/ratio
high_b=40+c1-c0
high_P=100-c0
high_u=0.9*math.log(c0)+0.1*math.log(c1)-psi
low_u=math.log(92)
outside=max(0.9*math.log(100)+0.1*math.log(60)-psi,0.8*math.log(100)+0.2*math.log(60))
checks.extend([abs(high_P-p1*high_b)<1e-12,abs(0.1*math.log(c0/c1)-psi)<1e-12,high_u>low_u,high_u>outside])
best=(-math.inf,None)
# P>20 cannot be better: b<=L implies consumption<=80 in both states,
# and thus utility<=log(80), below the analytical value.
for price_index in range(401):
    P=price_index/20
    for benefit_index in range(801):
        b=benefit_index/20
        good,bad=100-P,60-P+b
        u0=0.8*math.log(good)+0.2*math.log(bad)
        u1=0.9*math.log(good)+0.1*math.log(bad)-psi
        action=1 if u1>=u0 else 0
        probability=p1 if action else p0
        utility=u1 if action else u0
        if P+1e-12>=probability*b and utility>best[0]:
            best=(utility,{'premium':P,'benefit':b,'effort':action})
checks.extend([best[0]<=high_u+1e-10,high_u-best[0]<0.001,math.log(80)<high_u])
for mu in [0.1,0.3,0.7]:
    eta=1/96
    for f1,f0 in [(0.9,0.8),(0.1,0.2)]:
        c=(1+mu*(1-f0/f1))/eta
        residual=(f1+mu*(f1-f0))/c-eta*f1
        checks.append(abs(residual)<1e-12)
results['chapter8']={
    'ratio':ratio,'c0':c0,'c1':c1,'high_effort_benefit':high_b,'high_effort_premium':high_P,
    'high_effort_utility':high_u,'low_effort_full_coverage_utility':low_u,
    'outside_utility':outside,'first_best_utility':math.log(96)-psi,
    'best_feasible_two_dimensional_grid':{'utility':best[0],**best[1]},
    'conditional_use':{'efficient_m':4,'insured_m':9,'net_value_at_4':5*math.log(5)-4,'net_value_at_9':5*math.log(10)-9},
}
results['verification']={'checks':len(checks),'passed':sum(checks),'all_passed':all(checks)}
results['scope']='Specified Part II numerical examples and stationarity identities; not full-book completion.'
Path(__file__).with_suffix('.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
if not all(checks): raise SystemExit('A contract-design numerical check failed.')
