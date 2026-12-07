"""Independent finite-history, budget, choice and numerical welfare checks.

Chapters18--21 only. Original hypothetical examples, not empirical replication.
The welfare search complements the text's effort uniqueness/boundary analysis.
"""
from pathlib import Path
import itertools
import json
import math

checks={}
results={}
def check(name,condition): checks[name]=bool(condition)
def close(a,b,tol=1e-9): return abs(a-b)<=tol
def bisect(f,lo,hi):
    assert f(lo)*f(hi)<=0
    for _ in range(90):
        mid=(lo+hi)/2
        if f(mid)>0: hi=mid
        else: lo=mid
    return (lo+hi)/2
def beta_moment(a,b,k):
    return math.prod((a+j)/(a+b+j) for j in range(k))
def predictive_history_probability(a,b,history):
    q=1.
    for d in history:
        q*=(a if d else b)/(a+b)
        a+=d
        b+=1-d
    return q

# Enumerate the beta-mixture predictive distribution, not just its variance formula.
a,b=2,23
mu=a/(a+b)
vp=a*b/((a+b)**2*(a+b+1))
check('beta_quiet_mean',close(mu,.08))
check('beta_claim_mean',close(4/25,.16))
check('beta_credibility',close((1-.2)*.1+.2*.4,.16))
check('beta_long_zero_history_not_zero',close(2/120,1/60) and 2/120>0)
distribution={s:0. for s in range(11)}
for history in itertools.product((0,1),repeat=10):
    distribution[sum(history)]+=predictive_history_probability(a,b,history)
count_mean=sum(s*pr for s,pr in distribution.items())
count_var=sum((s-count_mean)**2*pr for s,pr in distribution.items())
check('predictive_probability_mass',close(sum(distribution.values()),1))
check('predictive_mean',close(count_mean,10*mu))
check('predictive_variance',close(count_var,10*mu*(1-mu)+90*vp))
check('predictive_variance_value',close(count_var,.9907692307692307))
single_var=(mu-mu**2-vp)+vp
check('single_binary_no_extra_variance',close(single_var,mu*(1-mu)))
check('pair_predictive_covariance',close(beta_moment(a,b,2)-mu**2,vp))
check('posterior_martingale',close(mu*(a+1)/(a+b+1)+(1-mu)*a/(a+b+1),mu))
check('linear_credibility',close(9/(9+36/4),.5))
mse=lambda z:(1-z)**2*9+z*z*36/4
check('credibility_global_quadratic',all(mse(.5)<=mse(j/1000)+1e-12 for j in range(1001)))
check('reporting_incentive',.95*120>100)
u0,u1,V0,V1,p0,p1,psi,beta=4,3.8,5,4.7,.2,.1,.04,.95
uh=(1-p1)*(u0+beta*V0)+p1*(u1+beta*V1)-psi
ul=(1-p0)*(u0+beta*V0)+p0*(u1+beta*V1)
check('dynamic_effort_exact_difference',close(uh-ul,(p0-p1)*(u0-u1+beta*(V0-V1))-psi))

# Dates, exit choices and alternative portability implementation.
spot=1.8*math.log(98)+.2*math.log(90)
gr=math.log(96.4)+math.log(98)
bilateral=2*math.log(97.2)
check('long_expected_claims',close(2+.8*2+.2*10,5.6))
check('renewal_budget',close(3.6+2,5.6))
check('renewal_prefunding',close(3.6-2,.2*(10-2)))
utility=lambda r:math.log(94.4+r)+math.log(100-r)
check('all_retained_global_optimum',all(utility(2)>=utility(j/10000) for j in range(20001)))
check('long_welfare_ranking',bilateral>gr>spot)
check('naive_level_gap',close(2+.2*10-2.8-.2*2.8,.64))
x=10/3
check('selective_level_budget',close(x+.2*x,2+.2*10))
check('selective_level_exit',2<x<10)
check('portable_transfer_cost',close(.2*8,1.6))
check('portable_net_cost_both_types',close(2-0,10-8))
check('payg_growth',close(1.01*1.02,1.0302) and close(.98*1.01,.9898))
results['dynamic_contracts']={'spot_utility':spot,'guaranteed_renewal_utility':gr,'bilateral_utility':bilateral,'selective_level_premium':x}

# CARA reservation utility is checked directly against the original expected utility.
p,L,aa,w=.1,40,.03,100
M=lambda x:1-p+p*math.exp(aa*x)
value=lambda cover:(math.log(M(L))-math.log(M(L-cover)))/aa
profit=lambda cover:value(cover)-p*cover
for cover in (0,10,20,30,40):
    eusold=-math.exp(-aa*(w-value(cover)))*M(L-cover)
    euoutside=-math.exp(-aa*w)*M(L)
    check('reservation_utility_'+str(cover),close(eusold,euoutside,1e-12))
check('monopoly_global_full',all(profit(L)>=profit(j/100)-1e-12 for j in range(4001)))
check('monopoly_value',close(value(L),6.954945184938546))
check('monopoly_max_service_cost',close(profit(L),2.954945184938546))
def mutual(P,losses):
    n=len(losses)
    A=n*P
    B=sum(losses)
    alpha=min(1,A/B) if B else 1
    refund=max(A-B,0)/n
    return [100-P-x+alpha*x+refund for x in losses],refund
for losses in itertools.product((0,40),repeat=2):
    cs,refund=mutual(40,losses)
    check('mutual_full_'+str(losses),all(close(c,100-sum(losses)/2) for c in cs))
cs,refund=mutual(10,(0,40))
check('mutual_default_allocation',cs==[90,70] and refund==0)
check('mutual_resource_account',close(sum(cs),200-40))
check('compulsory_transfer_balance',close(.8*(-1.6)+.2*6.4,0))
results['markets']={'full_reservation_premium':value(L),'max_fixed_service_cost':profit(L)}

# Solve behavior from the individual problem and balanced tax at each benefit.
def equilibrium(benefit):
    if benefit>=28:
        effort=0.
    else:
        def F(e):
            pp=.3-e
            tau=pp*benefit/(1-pp)
            return 2*e-math.log((100-tau)/(60+benefit))
        effort=bisect(F,0,.3)
    pp=.3-effort
    tax=pp*benefit/(1-pp)
    ce,cu=100-tax,60+benefit
    welfare=(1-pp)*math.log(ce)+pp*math.log(cu)-effort**2
    if benefit<28:
        ppprime=(pp/((1-pp)*ce)+1/cu)/(2-benefit/((1-pp)**2*ce))
    else: ppprime=0.
    wp=pp*(1/cu-1/ce)-benefit*ppprime/((1-pp)*ce)
    return {'b':benefit,'e':effort,'p':pp,'tau':tax,'ce':ce,'cu':cu,'p_prime':ppprime,'welfare':welfare,'welfare_prime':wp}

# Derivative decreases through zero here; bisection sign convention reversed.
bstar=bisect(lambda bb:-equilibrium(bb)['welfare_prime'],0,28)
opt=equilibrium(bstar)
check('public_optimum_value',close(bstar,5.009258037242006,1e-8))
check('public_probability_value',close(opt['p'],.08707438003537543))
check('public_tax_value',close(opt['tau'],.47778047684429203))
check('public_effort_ic',close(2*opt['e'],math.log(opt['ce']/opt['cu'])))
check('public_budget',close((1-opt['p'])*opt['tau'],opt['p']*bstar))
check('public_envelope_stationarity',abs(opt['welfare_prime'])<1e-12)
for bb in (0,1,5,10,20,27):
    sol=equilibrium(bb)
    # Actual effort deviations at fixed tax, not a planner rebalancing tax for each deviation.
    individual=lambda e:(.7+e)*math.log(sol['ce'])+(.3-e)*math.log(sol['cu'])-e*e
    check('individual_global_effort_'+str(bb),all(individual(sol['e'])>=individual(j/10000)-1e-12 for j in range(3001)))
for bb in (1,5,10,20,27):
    sol=equilibrium(bb)
    h=1e-4
    fd=(equilibrium(bb+h)['welfare']-equilibrium(bb-h)['welfare'])/(2*h)
    fdp=(equilibrium(bb+h)['p']-equilibrium(bb-h)['p'])/(2*h)
    check('welfare_finite_difference_'+str(bb),close(fd,sol['welfare_prime'],2e-10))
    check('probability_finite_difference_'+str(bb),close(fdp,sol['p_prime'],2e-10))
grid=[equilibrium(j/1000) for j in range(28001)]
check('public_global_interior_grid',all(opt['welfare']>=s['welfare']-1e-12 for s in grid))
check('public_boundary_branch_decreasing',all(equilibrium(bb)['welfare_prime']<0 for bb in (29,40,100,200,230)))
check('public_zero_allocation',close(equilibrium(0)['e'],.25541281188299536))
check('public_full_equality_allocation',equilibrium(28)['e']==0 and close(equilibrium(28)['tau'],12))
check('public_welfare_comparisons',opt['welfare']>equilibrium(0)['welfare']>equilibrium(28)['welfare'])
check('public_effort_uniqueness_bound',2-28/(.7**2*88)>0)
results['public_optimum']=opt
results['public_zero']=equilibrium(0)
results['public_full_equality']=equilibrium(28)
e0=.5*math.log(5/3)
for effort in (0,.1,.2,e0):
    x=.7+effort
    z=math.exp(2*effort)
    HH=x*z+1-x
    HHprime=z*(1+2*x)-1
    HHsecond=4*z*(1+x)
    expression=HHsecond*HH-HHprime**2-2*HH**2
    expanded=6*z-(1+2*x*x)*z*z-1-2*(1-x)**2
    check('public_continuous_concavity_identity_'+str(effort),close(expression,expanded))
    check('public_continuous_concavity_bound_'+str(effort),expression>=73/150-1e-12)
    c_unemployed=(88+40*effort)/HH
    c_employed=z*c_unemployed
    direct=(.7+effort)*math.log(c_employed)+(.3-effort)*math.log(c_unemployed)-effort**2
    reparametrized=math.log(88+40*effort)-math.log(HH)+1.4*effort+effort**2
    check('public_welfare_reparametrization_'+str(effort),close(direct,reparametrized))
results['learning']={'ten_future_count_mean':count_mean,'ten_future_count_variance':count_var,'posterior_variance':vp}

report={'scope':__doc__.strip(),'passed':sum(checks.values()),'total':len(checks),'checks':checks,'results':results}
destination=Path(__file__).with_suffix('.json')
destination.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(f'{sum(checks.values())}/{len(checks)} checks passed; {destination.name}')
if not all(checks.values()): raise SystemExit([name for name,ok in checks.items() if not ok])
