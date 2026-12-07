"""Independent checks of the original Chapter22--26 application examples.

Finite state enumeration, actual-choice comparisons, resource accounts,
global grids, and derivative checks complement the manuscript derivations.
No example is an empirical or legal-policy calibration.
"""
from pathlib import Path
import itertools
import json
import math

checks={}
results={}
def check(name,condition): checks[name]=bool(condition)
def close(a,b,tol=1e-9): return abs(a-b)<=tol
def mean(v,p): return sum(x*pr for x,pr in zip(v,p))
def variance(v,p):
    mu=mean(v,p)
    return mean([(x-mu)**2 for x in v],p)
def bisect_decreasing(f,lo,hi):
    assert f(lo)>=0 and f(hi)<=0
    for _ in range(90):
        mid=(lo+hi)/2
        if f(mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2

# Medical care: evaluate actual patient choice, supplier balance and planner objective.
health=lambda m:.08*m-.002*m*m
wf=lambda m:math.log(100-.1*m)+.1*health(m)
mstar=bisect_decreasing(lambda m:.08-.004*m-1/(100-.1*m),0,20)
check('medical_first_best_number',close(mstar,17.45558575900995))
check('medical_first_best_global',all(wf(mstar)>=wf(j/1000)-1e-12 for j in range(20001)))
check('medical_patient_full_cover_global',all(health(20)>=health(j/1000)-1e-12 for j in range(20001)))
check('medical_budget_actual_use',close(.9*98+.1*(98+20),100))
check('medical_optimal_resource_account',close((100-.1*mstar)+.1*mstar,100))
check('medical_contractible_vs_autonomous',wf(mstar)>math.log(98)+.1*health(20))
check('medical_contractible_utility',close(wf(mstar),4.66626564629603))
fd=(wf(mstar+1e-4)-wf(mstar-1e-4))/(2e-4)
check('medical_derivative_finite_difference',abs(fd)<1e-10)
results['medical']={'prescribed_treatment':mstar,'consumption':100-.1*mstar,'welfare':wf(mstar),'autonomous_full_cover_welfare':math.log(98)+.1*health(20)}

def care(I):
    P=.2*I
    before_aid=100-P-60+I
    aid=max(50-before_aid,0)
    ch,cc=100-P,before_aid+aid
    return ch,cc,aid,.8*math.log(ch)+.2*math.log(cc)
for I in (0,5,12.5,20,60):
    ch,cc,aid,u=care(I)
    check('care_resource_account_'+str(I),close(.8*ch+.2*cc,100-.2*60+.2*aid))
check('care_small_no_improvement',care(5)[1]==care(0)[1] and care(5)[3]<care(0)[3])
check('care_threshold',care(12.5)[2]==0 and care(12.49)[2]>0)
check('care_full_allocation',close(care(60)[0],88) and close(care(60)[1],88) and care(60)[2]==0)
check('care_full_globally_preferred',all(care(60)[3]>=care(j/100)[3]-1e-12 for j in range(6001)))
check('care_public_only_utility',close(care(0)[3],4.466540749876103))
results['care']={'public_only':care(0),'small_I5':care(5),'full':care(60)}

# Household life cover: objective evaluated from states, not just its FOC.
life_utility=lambda b:.9*math.log(100-.1*b)+.1*math.log(60+.9*b)
check('life_full_global',all(life_utility(40)>=life_utility(j/100)-1e-12 for j in range(8001)))
check('life_equal_consumption',100-.1*40==60+.9*40==96)
check('life_household_expected_budget',close(.9*96+.1*96,.9*100+.1*60))

# Annuity saving: compare a complete feasible grid of current consumption/bond shares.
q,beta,R=.8,1.,1.
c0=100/(1+beta*q)
a=100-c0
c1=R*a/q
uopt=math.log(c0)+beta*q*math.log(c1)
check('annuity_allocation',close(c0,55.55555555555556) and close(a,44.44444444444444) and close(c1,c0))
check('annuity_expected_funding',close(q*c1,R*a))
def allocation_utility(current,bond_fraction):
    saved=100-current
    return math.log(current)+beta*q*math.log(R*saved*(bond_fraction+(1-bond_fraction)/q))
check('annuity_global_bond_grid',all(uopt>=allocation_utility(current,j/100)-1e-12 for current in range(1,100) for j in range(101)))
check('annuity_vs_bond_same_saving',c1>R*a and uopt>math.log(c0)+q*math.log(R*a))
check('annuity_positive_current_consumption',c0>0 and a<100)
survival=[.9,.9*.8]
deaths=[1-.9,.9-.9*.8]
check('survival_event_mass',close(sum(deaths)+survival[-1],1))
check('annuity_two_period_value',close(sum(10*x for x in survival),16.2))
check('death_two_period_value',close(sum(10*x for x in deaths),2.8))

# Directly enumerate a common-Q survivor mixture for a small finite pool.
counts=[]
probs=[]
for Q,weight in ((.6,.5),(.9,.5)):
    for indicators in itertools.product((0,1),repeat=5):
        n=sum(indicators)
        counts.append(n/5)
        probs.append(weight*Q**n*(1-Q)**(5-n))
v_enumerated=variance(counts,probs)
v_formula=(.5*.6*.4+.5*.9*.1)/5+variance([.6,.9],[.5,.5])
check('longevity_mixture_probability_mass',close(sum(probs),1))
check('longevity_variance_enumerated',close(v_enumerated,v_formula))
check('longevity_common_limit_positive',variance([.6,.9],[.5,.5])>0)
check('mortality_complement_all_states',all(sum(ds)+sum(1-d for d in ds)==5 for ds in itertools.product((0,1),repeat=5)))
results['annuity']={'current_consumption':c0,'contribution':a,'survivor_consumption':c1,'five_member_average_survival_variance':v_enumerated}

# Liability: compare actual deviations under the same quoted premium.
check('liability_high_care_social',2+.1*40<.2*40)
check('liability_full_fixed_no_care',0<2)
check('liability_deductible_implementation',2+1.5+.1*25<1.5+.2*25)
check('liability_quoted_budget',close(1.5,.1*(40-25)))
check('liability_negligence_comparison',2<.2*40)
check('liability_recovery_gaps',80-(40+20)==20 and 100-(40+20)==40)
check('liability_defense_inside_limit',100-30==70)

def enterprise(b,expense=0):
    premium=.2*b+expense
    cash=[50-premium,10-premium+b]
    invest=[x>=30-1e-12 for x in cash]
    terminal=[x+(10 if yes else 0) for x,yes in zip(cash,invest)]
    return {'b':b,'expense':expense,'premium':premium,'cash':cash,'invest':invest,'terminal':terminal,'mean_terminal':mean(terminal,[.8,.2])}
uninsured=enterprise(0)
insured=enterprise(25)
check('enterprise_uninsured_terminal',uninsured['terminal']==[60,10] and close(uninsured['mean_terminal'],50))
check('enterprise_insured_terminal',insured['terminal']==[55,40] and close(insured['mean_terminal'],52))
check('enterprise_threshold',all(enterprise(b)['invest'][1]==(b>=25) for b in (0,10,24.99,25,30,40)))
check('enterprise_grid_expected_gain',all(close(enterprise(j/100)['mean_terminal'],50 if j<2500 else 52) for j in range(4001)))
expense_case=enterprise(26.25,1)
check('enterprise_expense_threshold',close(expense_case['cash'][1],30) and all(expense_case['invest']))
check('enterprise_expense_terminal',expense_case['terminal']==[53.75,40] and close(expense_case['mean_terminal'],51))
check('enterprise_delay_no_current_project',10-insured['premium']<30)
results['enterprise']={'uninsured':uninsured,'insured':insured,'expense1':expense_case}

# Enumerate primitive independent attacks and transmission draws.
def network(q1,q2,t):
    distribution={(0,0):0.,(1,0):0.,(0,1):0.,(1,1):0.}
    for a1,a2,tr1,tr2 in itertools.product((0,1),repeat=4):
        probability=math.prod(x if d else 1-x for d,x in zip((a1,a2,tr1,tr2),(q1,q2,t,t)))
        final=(int(a1 or (a2 and tr2)),int(a2 or (a1 and tr1)))
        distribution[final]+=probability
    return distribution
def infection_moments(q1,q2,t):
    dist=network(q1,q2,t)
    p1=sum(pr*d[0] for d,pr in dist.items())
    p2=sum(pr*d[1] for d,pr in dist.items())
    joint=dist[(1,1)]
    var=variance([sum(d) for d in dist],list(dist.values()))
    return dist,p1,p2,joint,joint-p1*p2,var
dist,p1,p2,joint,cov,var=infection_moments(.1,.1,.5)
check('network_outcome_distribution',all(close(dist[state],p) for state,p in {(0,0):.81,(1,0):.045,(0,1):.045,(1,1):.1}.items()))
check('network_marginals',close(p1,.145) and close(p2,.145))
check('network_joint',close(joint,.1))
check('network_covariance',close(cov,.078975))
check('network_count_variance',close(var,.4059))
check('network_same_marginal_independent_variance',close(2*p1*(1-p1),.24795) and var>2*p1*(1-p1))
for qi,qj,t in ((.1,.1,0),(.1,.1,1),(.2,.3,.7),(.8,.4,.5)):
    d,pi,pj,j,c,v=infection_moments(qi,qj,t)
    tag=str((qi,qj,t))
    check('network_probability_mass_'+tag,close(sum(d.values()),1))
    check('network_formula_'+tag,close(pi,qi+(1-qi)*t*qj) and close(j,qi*qj+t*(qi*(1-qj)+(1-qi)*qj)))
check('network_no_transmission_independent',abs(infection_moments(.1,.1,0)[4])<1e-12)
check('network_full_transmission_equal',all(close(infection_moments(.1,.1,1)[i],.19) for i in (1,2,3)))
h=1e-5
up=infection_moments(.1+h,.1,.5)
down=infection_moments(.1-h,.1,.5)
check('network_own_prevention_derivative',close((up[1]-down[1])/(2*h),.95))
check('network_other_prevention_derivative',close((up[2]-down[2])/(2*h),.45))
results['network']={'none':dist[(0,0)],'only1':dist[(1,0)],'only2':dist[(0,1)],'both':joint,'p1':p1,'p2':p2,'covariance':cov,'count_variance':var}

# Robust quantile: direct tail probabilities under several candidate discrete laws.
values=[0,100,300]
laws=[[.9,.09,.01],[.8,.1,.1]]
def quantile(values,probabilities,q):
    cumulative=0
    for value,probability in zip(values,probabilities):
        cumulative+=probability
        if cumulative>=q-1e-13:return value
    raise ValueError('Insufficient probability mass')
A=max(quantile(values,law,.95) for law in laws)
check('robust_quantile_tail_all_laws',all(sum(pr for loss,pr in zip(values,law) if loss>A)<=.05 for law in laws))
check('robust_quantile_stricter_candidate',A==300 and quantile(values,laws[0],.95)==100)

# Technology choice: actual consumption and resource transfer account in each state.
unsafe=[300,100]
ce=math.exp(mean([math.log(x) for x in unsafe],[.5,.5]))
check('technology_uninsured_preference',ce<180)
check('technology_ce_value',close(ce,173.20508075688772))
insured_consumption=[100-100+200,100-100+200]
check('technology_insured_preference',min(insured_consumption)>180)
check('technology_fair_indemnity_price',close(.5*200,100))
check('technology_output_gain',close(.5*200-80,20))
check('technology_uninsured_expected_resources',mean(unsafe,[.5,.5])==200)
check('technology_transfer_mean_zero',close(mean([-100,200-100],[.5,.5]),0))
weights=[.2,.3,.5]
for total in (50,100,300):
    cs=[w*total for w in weights]
    check('log_sharing_resource_'+str(total),close(sum(cs),total))
    check('log_sharing_marginal_'+str(total),all(close(w/c,1/total) for w,c in zip(weights,cs)))
base=[20,30,50]
transfers=[weights[i]*100-base[i] for i in range(3)]
newincome=[10,40,50]
newtransfers=[weights[i]*100-newincome[i] for i in range(3)]
check('log_sharing_own_income_offset',close(sum(transfers),0) and close(sum(newtransfers),0) and all(close(y+t,c) for y,t,c in zip(newincome,newtransfers,base)))
results['technology']={'uninsured_risky_ce':ce,'safe_consumption':180,'insured_risky_consumption':insured_consumption,'expected_output_gain':20}

# Breadth-review addition: legal-entity transfer rights change payment allocation.
separate=min(80,100)+min(80,20)
combined=min(160,120)
check('group_separate_payment',separate==100)
check('group_transferable_payment',combined==120)
check('group_resource_conservation',separate+60==combined+40==160)
check('group_transferability_bound_grid',all(min(a1,b1)+min(a2,b2)<=min(a1+a2,b1+b2) for a1,a2,b1,b2 in itertools.product((0,20,80,100),repeat=4)))
results['group_capital']={'separate_payment':separate,'transferable_payment':combined,'separate_equity':60,'transferable_equity':40,'total_assets':160}

report={'scope':__doc__.strip(),'passed':sum(checks.values()),'total':len(checks),'checks':checks,'results':results}
Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(f'{sum(checks.values())}/{len(checks)} application checks passed.')
if not all(checks.values()):raise SystemExit([name for name,ok in checks.items() if not ok])
