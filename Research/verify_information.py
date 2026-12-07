"""Independent checks of the constructed examples in Chapters 9--12.

Direct state evaluation, numerical integration, global feasible grids and
finite-difference envelope checks complement the analytical arguments.
They do not certify the full manuscript or the underlying empirical studies.
"""

from pathlib import Path
import json
import math

checks={}
results={}

def check(name,condition):
    checks[name]=bool(condition)

def bisect(function,low,high):
    if not function(low)<=0<=function(high):
        raise ValueError('Bisection needs an increasing-sign bracket.')
    for _ in range(100):
        middle=(low+high)/2
        if function(middle)>0: high=middle
        else: low=middle
    return (low+high)/2

def midpoint(function,low,high,n=20000):
    step=(high-low)/n
    return step*sum(function(low+(j+.5)*step) for j in range(n))

u=lambda p,P,b:(1-p)*math.log(100-P)+p*math.log(60-P+b)
reservation=lambda p:100-((1-p)*10+p*math.sqrt(60))**2
vl,vh=reservation(.05),reservation(.25)
for p,v,name in [(.05,vl,'low'),(.25,vh,'high')]:
    check('reservation_'+name,abs(math.sqrt(100-v)-((1-p)*10+p*math.sqrt(60)))<1e-12)
check('pool_rejects_low',vl<4.4<vh)
check('high_only_participation',vl<10<vh)
entry_profits=[]
for j in range(10001):
    price=10*j/10000
    # A price below the incumbent's 10 attracts all willing buyers.
    if price<=vl: entry_profits.append(price-4.4)
    else: entry_profits.append(price-10)
check('full_product_no_profitable_undercut',max(entry_profits)<=1e-12)

v=lambda q:14-8*q
k=lambda q:12-8*q
ac=lambda q:12-4*q
check('ranked_cost_integral',abs(midpoint(k,0,.5)-5)<1e-10)
check('ranked_equilibrium',v(.5)==ac(.5)==10 and k(.5)==8)
check('ranked_surplus',abs(midpoint(lambda q:v(q)-k(q),0,.5)-1)<1e-12 and abs(midpoint(lambda q:v(q)-k(q),0,1)-2)<1e-12)
undercut=[]
for j in range(10000):
    price=j/1000
    quantity=min(1,(14-price)/8)
    undercut.append(price-ac(quantity))
check('ranked_no_profitable_undercut',max(undercut)<0)
q=.5+.4/4
supplier=ac(q)
check('subsidy_budget_and_choice',abs(v(q)-(supplier-.4))<1e-12 and abs(.4*q-.24)<1e-12)
check('full_subsidy_boundary',v(1)==ac(1)-2)
prices=[7.,13.]
for _ in range(20): prices=[5+price/2 for price in prices]
check('repricing_contraction',max(abs(price-10) for price in prices)<3e-6)
results['chapter9']={'low_reservation':vl,'high_reservation':vh,'full_pool_claims':4.4,'equilibrium_quantity':.5,'equilibrium_price':10,'efficient_quantity':1,'lost_money_surplus':1,'subsidy_point':{'quantity':q,'supplier_price':supplier,'buyer_price':supplier-.4,'expenditure':.4*q}}

target=math.log(90)
b=bisect(lambda benefit:u(.25,.05*benefit,benefit)-target,0,40)
P=.05*b
low_value=u(.05,P,b)
check('high_ic_binding',abs(u(.25,P,b)-target)<1e-12)
check('low_ic_and_participation',low_value>u(.05,10,40) and low_value>u(.05,0,0))
check('high_participation',target>u(.25,0,0))
check('assigned_budgets',abs(P-.05*b)<1e-12 and 10==.25*40)
feasible_low=[]
for j in range(40001):
    trial=j/1000
    if u(.25,.05*trial,trial)<=target+1e-13:
        feasible_low.append(u(.05,.05*trial,trial))
check('largest_feasible_low_contract',max(feasible_low)<=low_value+1e-12 and low_value-max(feasible_low)<1e-6)
# Independently compare indifference slopes by finite differences of utility.
def numerical_slope(p,price,benefit):
    h=1e-5
    ub=(u(p,price,benefit+h)-u(p,price,benefit-h))/(2*h)
    up=(u(p,price+h,benefit)-u(p,price-h,benefit))/(2*h)
    return -ub/up
check('single_crossing',numerical_slope(.05,2,20)<numerical_slope(.25,2,20))
check('pooling_deviation',u(.05,4.4-.1,40-.5)>u(.05,4.4,40) and u(.25,4.4-.1,40-.5)<u(.25,4.4,40))
cutoff=(100-math.exp(low_value)-2)/8
check('profitable_joint_entry',math.log(97.72)>max(low_value,target) and 2.28>2+.01*8)
check('joint_entry_cutoff',abs(math.log(100-(2+8*cutoff))-low_value)<1e-12)
cv=lambda p,a:math.log(1-p+p*math.exp(a*40))/a
ca,cb=cv(.05,.1),cv(.25,.001)
check('advantageous_demand',ca>11>cb)
for p,a,value in [(.05,.1,ca),(.25,.001,cb)]:
    insured=-math.exp(-a*(100-value))
    uninsured=-(1-p)*math.exp(-a*100)-p*math.exp(-a*60)
    check('cara_reservation_'+str(p),abs(insured-uninsured)<1e-12)
results['chapter10']={'low_benefit':b,'low_premium':P,'low_consumption':[100-P,60-P+b],'low_utilities':[low_value,u(.05,10,40),u(.05,0,0)],'high_utilities':[u(.25,P,b),target,u(.25,0,0)],'critical_high_share_for_full_entry':cutoff,'entry_utility':math.log(97.72),'advantageous_reservations':[ca,cb]}

prior=math.log(96)
after=(math.log(98)+math.log(94))/2
ce=math.exp(after)
check('classification_jensen',prior>after and abs(ce-math.sqrt(98*94))<1e-12)
refinement=[.02,.08,.10,.20]
coarse=[.05,.15]
refined_u=sum(math.log(100-40*p) for p in refinement)/4
check('posterior_martingale',abs(sum(refinement[:2])/2-coarse[0])<1e-14 and abs(sum(refinement[2:])/2-coarse[1])<1e-14)
check('refinement_utility',refined_u<after<prior)
var_z=sum((p-.1)**2 for p in refinement)/4
var_s=sum((p-.1)**2 for p in coarse)/2
conditional_var=sum((p-coarse[j//2])**2 for j,p in enumerate(refinement))/4
check('posterior_variance_identity',abs(var_z-var_s-conditional_var)<1e-14)
check('solidarity_balances',.5*(2-4)+.5*(6-4)==0)
gain=.5*(.02*40-.5)
check('test_resource_gain',abs(gain-.15)<1e-12 and .5*.02*40<.5)
ppvs=[]
for prevalence in [.05,.2]:
    positive_event=.8*prevalence
    positive_no_event=.1*(1-prevalence)
    ppvs.append(positive_event/(positive_event+positive_no_event))
check('unequal_predictive_values',abs(ppvs[0]-8/27)<1e-14 and abs(ppvs[1]-2/3)<1e-14)
check('privacy_indifference',abs((97.2-.4)-96.8)<1e-12)
results['chapter11']={'prior_utility':prior,'classified_utility':after,'classified_ce':ce,'refined_utility':refined_u,'posterior_variance':[var_z,var_s,conditional_var],'test_gain':gain,'predictive_values':ppvs}

uninsured=.9*10+.1*math.sqrt(60)
trust_u=lambda t:.9*math.sqrt(96)+.1*(t*math.sqrt(96)+(1-t)*math.sqrt(56))
trust=bisect(lambda t:trust_u(t)-uninsured,0,1)
check('trust_indifference',abs(trust_u(trust)-uninsured)<1e-12)
check('trust_ordering',trust_u(.89)<uninsured<trust_u(.91))
check('cash_bounds',3+0-1<4 and 3+2-1==4)

# Solve an investment problem separately at each contract, then differentiate
# the optimized value, rather than holding its chosen investment fixed.
def investment_value(price,benefit):
    def derivative(z):
        c0=10-price-z
        c_safe=20+4*math.sqrt(z)
        c_loss=c_safe-10+benefit
        return -1/c0+.95*(2/math.sqrt(z))*(.9/c_safe+.1/c_loss)
    # derivative is decreasing in this strictly concave problem.
    z=bisect(lambda z:-derivative(z),1e-9,10-price-1e-9)
    safe=20+4*math.sqrt(z)
    c0=10-price-z
    value=math.log(c0)+.95*(.9*math.log(safe)+.1*math.log(safe-10+benefit))
    return value,z,c0,safe-10+benefit
price_coefficient=.2
base,z,c0,c_loss=investment_value(.8,4)
h=1e-4
up=investment_value(price_coefficient*(4+h),4+h)[0]
down=investment_value(price_coefficient*(4-h),4-h)[0]
fd=(up-down)/(2*h)
envelope=.95*.1/c_loss-price_coefficient/c0
check('optimized_envelope',abs(fd-envelope)<1e-8)
upgrade=lambda a:math.log((.96+.04*math.exp(a*1000))/(.96+.04*math.exp(a*500)))/a
aversion=bisect(lambda a:upgrade(a)-100,1e-8,.01)
check('upgrade_threshold',abs(upgrade(aversion)-100)<1e-9)
check('upgrade_integral',abs(midpoint(lambda x:.04*math.exp(aversion*x)/(.96+.04*math.exp(aversion*x)),500,1000)-100)<1e-7)
check('upgrade_expected_utility',abs(math.exp(aversion*100)*(.96+.04*math.exp(aversion*500))-(.96+.04*math.exp(aversion*1000)))<1e-11)
check('upgrade_small_risk',abs(upgrade(1e-8)-20)<.001)
prior_a,prior_b,n,paid=2,3,7,5
post_a,post_b=prior_a+paid,prior_b+n-paid
# Numerical integration of unnormalised posterior versus conjugate formula.
posterior=lambda t:t**(post_a-1)*(1-t)**(post_b-1)
posterior_mean=midpoint(lambda t:t*posterior(t),0,1)/midpoint(posterior,0,1)
check('beta_posterior_mean',abs(posterior_mean-post_a/(post_a+post_b))<1e-10)
rho=.4
loss_c=lambda benefit:100-5-40+benefit+rho*(40-benefit)
check('aid_marginal_value',abs((loss_c(10+h)-loss_c(10-h))/(2*h)-(1-rho))<1e-8)
results['chapter12']={'trust_threshold':trust,'uninsured_utility':uninsured,'envelope_test':{'optimal_investment':z,'finite_difference':fd,'analytic_envelope':envelope},'deductible_upgrade_aversion':aversion,'risk_neutral_upgrade':20,'posterior_example_mean':posterior_mean}

report={'checks':checks,'passed':sum(checks.values()),'total':len(checks),'results':results,'scope':'Constructed examples in Chapters 9--12 only; numerical checks complement independent proofs and do not certify full-book completion.'}
destination=Path(__file__).with_suffix('.json')
destination.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(f"{report['passed']}/{report['total']} information and demand checks passed.")
if not all(checks.values()):
    print('Failed:',[name for name,passed in checks.items() if not passed])
    raise SystemExit(1)
print(json.dumps(results,indent=2))
