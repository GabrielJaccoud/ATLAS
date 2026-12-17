import json,sys
d=json.load(open(sys.argv[1]))
r=d['bridge'];assert len(r)==15
assert sum(x['R'] for x in r)==60000
def pick(g,l,s):return next(x for x in r if x['g_hypothetical']==g and x['leak']==l and x['control']==s)
assert .025<pick(0,0,'open')['rejection_rate']<.075
assert pick(0,.2,'open')['rejection_rate']>.85
assert pick(0,.2,'block_classical')['rejection_rate']<.075
assert pick(.2,0,'block_classical')['rejection_rate']>.85
assert pick(.2,0,'sham')['rejection_rate']<.075
assert pick(.05,0,'block_classical')['rejection_rate']<.2
b=d['energy_accounting'];assert len(b)==5
assert b[1]['naive_positive_rate']>.7 and b[1]['corrected_positive_rate']<.04
assert b[4]['corrected_positive_rate']>.4 and b[4]['additional_power']==0
assert abs(b[2]['corrected_mean_residual']-b[4]['corrected_mean_residual'])<.1
a={x['policy']:x for x in d['adaptation']};assert a['learning']['optimal_actions_last_20']>.9
assert a['nonadaptive_memory']['optimal_actions_last_20']<.1
assert a['fixed_instinct']['reward_before_change']>.75
assert a['fixed_instinct']['reward_after_change']<.25
print('16 checks passed')
