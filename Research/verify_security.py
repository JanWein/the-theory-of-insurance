"""Independent checks of the funded examples in Chapters 13--17.

Finite state accounts, tail-mass calculations, global searches, sensitivities,
and consolidated funding checks complement the text's analytical derivations.
No numerical check here certifies the full book or a regulatory calibration.
"""

from pathlib import Path
import itertools
import json
import math

checks={}
results={}
def check(name,condition): checks[name]=bool(condition)
def close(a,b,tol=1e-9): return abs(a-b)<=tol
def mean(values,probabilities): return sum(x*p for x,p in zip(values,probabilities))
def var(values,probabilities):
    mu=mean(values,probabilities)
    return mean([(x-mu)**2 for x in values],probabilities)
def cov(x,y,p):
    return mean([a*b for a,b in zip(x,y)],p)-mean(x,p)*mean(y,p)
def quantile(values,probabilities,q):
    cdf=0
    for x,p in sorted(zip(values,probabilities)):
        cdf+=p
        if cdf>=q-1e-13: return x
    raise ValueError('Distribution has insufficient mass.')
def es(values,probabilities,q):
    return min(a+mean([max(x-a,0) for x in values],probabilities)/(1-q) for a in values)

# Chapter 13: evaluate complete distributions, not just displayed formulas.
states=[0,100,300]
p=[.9,.09,.01]
check('reserve_revaluation_cash_identity',120-100==20 and 120-110==110-100==10)
check('reserve_conditional_mean',close(.9*100+.1*300,120) and close(.1*(20+100),mean(states,p)))
pair=[(x+y,px*py) for x,px in [(0,.96),(100,.04)] for y,py in [(0,.96),(100,.04)]]
sum_values=[x for x,_ in pair]
sum_probabilities=[p for _,p in pair]
check('quantile_not_subadditive',quantile([0,100],[.96,.04],.95)==0 and quantile(sum_values,sum_probabilities,.95)==100)
single_es=es([0,100],[.96,.04],.95)
pooled_es=es(sum_values,sum_probabilities,.95)
check('es_tail_atom',close(single_es,80) and close(pooled_es,103.2) and pooled_es<2*single_es)
check('pool_mean_adds',close(mean(sum_values,sum_probabilities),8))
wrong_conditional=mean([x for x in sum_values if x>=100],[pp for x,pp in pair if x>=100])/sum(pp for x,pp in pair if x>=100)
check('conditional_tail_is_not_es_at_atom',abs(wrong_conditional-pooled_es)>1)
shortfall=lambda capital:mean([max(b-20-capital,0) for b in states],p)
objective=lambda capital:.02*capital+shortfall(capital)
best=min((j/20 for j in range(7001)),key=objective)
check('global_buffer_minimum',best==80 and close(objective(best),3.6))
check('buffer_tail_and_full_security',close(shortfall(80),2) and close(objective(0),10) and close(objective(280),5.6))
check('buffer_atom_subgradient',.01<=.02<=.1)
check('default_strict_at_funded_claim',close(sum(pp for b,pp in zip(states,p) if b>100),.01))
check('quantile_buffer_target',quantile(states,p,.98)-20==80)
results['chapter13']={'individual_es95':single_es,'pooled_es95':pooled_es,'incorrect_whole_atom_conditional_mean':wrong_conditional,'optimal_buffer':best,'planning_cost':objective(best),'expected_missing_payment':shortfall(best),'zero_default_planning_cost':objective(280)}

# Chapter 14: physical probabilities and market values are separate accounts.
pp=[.9,.1]
claims=[40,100]
portfolios={'stable':[100,100],'adverse':[110,10],'hedge':[90,190]}
portfolio_results={}
for name,assets in portfolios.items():
    payments=[min(a,b) for a,b in zip(assets,claims)]
    equity=[max(a-b,0) for a,b in zip(assets,claims)]
    missing=[max(b-a,0) for a,b in zip(assets,claims)]
    check('statewise_resources_'+name,all(close(y+e,a) for y,e,a in zip(payments,equity,assets)))
    check('common_physical_mean_'+name,close(mean(assets,pp),100))
    portfolio_results[name]={'payments':mean(payments,pp),'equity':mean(equity,pp),'missing':mean(missing,pp)}
check('adverse_payment_transfer',close(portfolio_results['adverse']['payments'],37) and close(portfolio_results['adverse']['equity']-portfolio_results['stable']['equity'],9))
discount=[.9,1.9]
priced=lambda amounts:mean([m*x for m,x in zip(discount,amounts)],pp)
check('discount_factor_normalization',close(mean(discount,pp),1))
check('claim_covariance_value',close(priced(claims),51.4) and close(cov(discount,claims,pp),5.4))
check('different_market_prices',all(close(priced(portfolios[name]),target) for name,target in [('stable',100),('adverse',91),('hedge',109)]))
check('actual_market_resource_identity',close(priced([40,10])+priced([70,0]),priced(portfolios['adverse'])))
surplus=lambda dr:110*math.exp(-2*dr)-100*math.exp(-10*dr)
h=1e-5
first=(surplus(h)-surplus(-h))/(2*h)
second=(surplus(h)-2*surplus(0)+surplus(-h))/h**2
check('duration_dollar_derivative',close(first,780,1e-4))
check('convexity_dollar_derivative',close(second,-9560,.01))
duration_results=[]
for dr in [-.01,.01]:
    exact=surplus(dr)
    linear=10+780*dr
    quadratic=linear-4780*dr**2
    check('convexity_improves_'+str(dr),abs(exact-quadratic)<abs(exact-linear))
    duration_results.append({'yield_change':dr,'exact':exact,'linear':linear,'quadratic':quadratic})
check('falling_rate_example',close(surplus(-.01),1.7050555953783686))
for dr in [-.03,-.01,0,.01,.03]:
    direct=50*math.exp(-2*dr)+50*math.exp(-18*dr)-100*math.exp(-10*dr)
    identity=100*math.exp(-10*dr)*(math.cosh(8*dr)-1)
    check('parallel_barbell_'+str(dr),close(direct,identity) and direct>=-1e-12)
twist=50*math.exp(-.02)+50*math.exp(-.18)-100
check('nonparallel_deficit',close(twist,-9.22655576409863))
hedge_states=list(itertools.product([-2,2],[-4,4]))
hedge_payoffs=[x for x,_ in hedge_states]
deficits=[1.5*x+noise for x,noise in hedge_states]
hp=[.25]*4
hedge_ratio=cov(deficits,hedge_payoffs,hp)/var(hedge_payoffs,hp)
check('variance_hedge_independent_enumeration',close(var(deficits,hp),25) and close(hedge_ratio,1.5) and close(var([z-hedge_ratio*x for z,x in zip(deficits,hedge_payoffs)],hp),16))
results['chapter14']={'portfolios':portfolio_results,'claim_market_value':priced(claims),'asset_market_values':{name:priced(a) for name,a in portfolios.items()},'duration':duration_results,'twist_surplus':twist,'variance_hedge':hedge_ratio}

# Chapter 15: both replication states and physical/pricing probabilities.
for a,b in [(0,40),(20,40),(40,40),(60,40),(0,0)]:
    check('default_put_call_'+str((a,b)),min(a,b)==b-max(b-a,0)==a-max(a-b,0))
check('loss_conditional_recovery',close(.01/.1,.1) and close(1-.1,.9) and close(1-.1*.1,.99))
check('missing_severity_comparison',close(.01*40,.4) and close(.01*4,.04))
stock=[120,80]
put=[0,20]
delta=(put[0]-put[1])/(stock[0]-stock[1])
safe_maturity=put[0]-delta*stock[0]
put_price=delta*100+safe_maturity/1.02
qstar=(102-80)/40
check('put_replication_both_states',all(close(delta*s+safe_maturity,value) for s,value in zip(stock,put)))
check('put_pricing_weight',close(put_price,((1-qstar)*20)/1.02))
check('guaranteed_total_payoffs',all(close((1+delta)*s+safe_maturity,max(s,100)) for s in stock))
physical=[.7,.3]
pricing_factors=[qstar/(1.02*.7),(1-qstar)/(1.02*.3)]
market=lambda payoff:mean([m*x for m,x in zip(pricing_factors,payoff)],physical)
check('stock_market_pricing',close(market(stock),100) and close(mean(pricing_factors,physical),1/1.02))
check('guarantee_market_pricing',close(market(put),put_price) and close(market([120,100]),100+put_price))
check('physical_expectation_differs',close(mean(put,physical)/1.02,5.882352941176471) and mean(put,physical)/1.02<put_price)
check('unfunded_floor', [min(a,b) for a,b in zip(stock,[120,100])]==stock)
scheme=lambda promises,fund:[g*min(1,fund/sum(promises)) for g in promises]
check('guarantee_fund_joint',scheme([60],80)==[60] and scheme([60,60],80)==[40,40] and scheme([60,60],50)==[25,25])
results['chapter15']={'put_delta':delta,'safe_maturity':safe_maturity,'put_price':put_price,'pricing_up_probability':qstar,'physical_discounted_put_expectation':mean(put,physical)/1.02}

# Chapter 16: sales reduce maturity assets, including those of remaining members.
liquidity_results=[]
for haircut in [.8,.5,2/3]:
    sold=20/haircut
    final_assets=100-sold
    final_surplus=final_assets-70
    check('liquidity_resource_'+str(haircut),close(10+haircut*sold,30) and close(final_surplus,10-(1-haircut)*sold))
    liquidity_results.append({'sale_fraction':haircut,'sold':sold,'final_assets':final_assets,'final_surplus':final_surplus})
check('minimum_liquidity_price',close(liquidity_results[2]['final_surplus'],0))
surrender_results=[]
for s in [0,.05,1/9,.2,.25,.5,2/3]:
    outflow=.9*s
    sold=max(outflow-.1,0)/.5
    unused=max(.1-outflow,0)
    available=1-sold+unused
    obligations=1-s
    final_surplus=available-obligations
    check('surrender_resource_'+str(s),close(final_surplus,.1+.1*s-.5*sold))
    if s>=1/9:
        check('surrender_piece_'+str(s),close(final_surplus,.2-.8*s))
    surrender_results.append({'fraction':s,'sold':sold,'assets':available,'liability':obligations,'surplus':final_surplus})
check('current_cash_threshold',close(.9*(1/9),.1))
check('remaining_solvency_threshold',close(.2-.8*.25,0))
check('all_requests_cash_threshold',close(.9*(2/3),.1+.5*1))
check('run_game_best_responses',1>.9 and (.6/.9)*.9>0 and close(.6/.9,2/3))
results['chapter16']={'sales':liquidity_results,'surrenders':surrender_results,'all_run_expected_early_payment':.6}

# Chapter 17: full supplier budgets and consolidated resources.
gross=[50,150,300]
treaties={
    'quota':[.5*b for b in gross],
    'stoploss':[max(b-100,0) for b in gross],
    'layer':[min(max(b-100,0),100) for b in gross],
}
check('treaty_schedules',treaties=={'quota':[25,75,150],'stoploss':[0,50,200],'layer':[0,50,100]})
check('occurrence_aggregation',max(20-30,0)*2==0 and max(40-30,0)==10)
stop_square=.09*100**2+.01*100**2
alternative_cost=[]
for j in range(10001):
    middle_ceded=(2/.09)*j/10000
    tail_ceded=(2-.09*middle_ceded)/.01
    alternative_cost.append(.09*(100-middle_ceded)**2+.01*(300-tail_ceded)**2)
check('stoploss_global_fixed_budget',close(stop_square,1000) and min(alternative_cost)>=stop_square-1e-8 and alternative_cost[-1]>stop_square)
K_direct=288/1.02
premium_direct=12+.02*K_direct
check('direct_full_funding',close(K_direct+premium_direct,300) and close(mean([300-b for b in states],p),1.02*K_direct))
J=[0,0,200]
K_primary=90/1.02
def reinsurance_case(reinsurer_wedge):
    # Q = E[J] + wedge*(maximum J - Q).
    quote=(2+200*reinsurer_wedge)/(1+reinsurer_wedge)
    KR=200-quote
    premium=10+quote+.02*K_primary
    AP=K_primary+premium-quote
    primary_equity=[AP+j-b for j,b in zip(J,states)]
    reinsurer_equity=[200-j for j in J]
    return {'reinsurance_quote':quote,'primary_capital':K_primary,'reinsurer_capital':KR,'retail_premium':premium,'primary_assets':AP,'primary_equity_mean':mean(primary_equity,p),'reinsurer_equity_mean':mean(reinsurer_equity,p)}
cheap=reinsurance_case(.5/197.5)
equal=reinsurance_case(.02)
for name,case,krate in [('cheap',cheap,.5/197.5),('equal',equal,.02)]:
    check('reinsurance_primary_funded_'+name,close(case['primary_assets'],100) and all(100+j>=b for j,b in zip(J,states)))
    check('reinsurance_investor_participation_'+name,close(case['primary_equity_mean'],1.02*K_primary) and close(case['reinsurer_equity_mean'],(1+krate)*case['reinsurer_capital']))
    check('reinsurance_consolidation_'+name,close(case['retail_premium']+K_primary+case['reinsurer_capital'],300))
check('cheap_backing_premium',close(cheap['reinsurance_quote'],2.5) and close(cheap['retail_premium'],14.264705882352942))
check('equal_cost_no_financing_gain',close(equal['retail_premium'],premium_direct) and close(K_primary+equal['reinsurer_capital'],K_direct))
payments=[min(b,100+j) for b,j in zip(states,[0,0,100])]
check('tail_reinsurance_shortfall',payments==[0,100,200] and close(mean([b-y for b,y in zip(states,payments)],p),1))
M=200
mf=[.9,1,10]
fee=mean([m*j for m,j in zip(mf,J)],p)
investor_payments=[M+fee-j for j in J]
check('vehicle_resources',all(close(y+j,M+fee) for y,j in zip(investor_payments,J)))
check('vehicle_market_participation',close(mean(mf,p),1) and close(mean([m*y for m,y in zip(mf,investor_payments)],p),M))
results['chapter17']={'direct':{'capital':K_direct,'premium':premium_direct},'cheap_reinsurance':cheap,'equal_cost_reinsurance':equal,'actual_tail_primary_recovery':2/3,'vehicle_priced_fee_example':fee}

report={'checks':checks,'passed':sum(checks.values()),'total':len(checks),'results':results,'scope':'Constructed examples in Chapters13--17 only; independent numerical checks complement analytical proofs, not a complete-book or regulatory certificate.'}
Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(f"{report['passed']}/{report['total']} security, ALM, guarantee, liquidity and reinsurance checks passed.")
if not all(checks.values()):
    print('Failed:',[key for key,passed in checks.items() if not passed])
    raise SystemExit(1)
print(json.dumps({'chapter13':results['chapter13'],'chapter15':results['chapter15'],'chapter17':results['chapter17']},indent=2))
