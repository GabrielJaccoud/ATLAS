"""Regression checks of the archived benchmark results, not real-world validation."""
import json,sys
d=json.load(open(sys.argv[1]))
c=d['causality']; z=c['beta=0,pi=0.8,direct=0']
assert z['naive']['reject_zero']>.95
assert .025<z['IV']['reject_zero']<.075
assert .025<z['oracle']['reject_zero']<.075
assert c['beta=0,pi=0.8,direct=0.2']['IV']['reject_zero']>.75
assert c['beta=0,pi=0.05,direct=0']['median_first_stage_F']<10
m=d['measurement_error']['beta=0.5,sigma=1,rho=0']
assert abs(m['OLS']['mean']-.25)<.02
assert abs(m['replicate_IV']['mean']-.5)<.02
assert abs(d['measurement_error']['beta=0.5,sigma=1,rho=0.5']['replicate_IV']['mean']-1/3)<.02
assert d['EEG']['raw_n']==14980 and d['EEG']['usable_windows']==54
assert d['UPE']['PMT1']['line_n']==7 and d['UPE']['PMT2']['line_n']==11
assert d['optical']['test_n']==35
assert d['optical']['models']['linear']['mean_abs_relative_error']<.01
assert d['optical']['models']['constant_550']['mean_abs_relative_error']>.5
print('13 benchmark assertions passed')
