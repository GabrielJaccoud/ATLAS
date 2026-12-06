"""Experimental decision policy; no external actions."""
import math

def assess(prior, evidence, false_alarm_cost=4, missed_event_cost=1, delay_cost=0):
    """Evidence items: (source_group, likelihood_ratio, reliability).
    Conservative heuristic: strongest absolute weighted log LR per group.
    Reliability discount is not a calibrated likelihood model.
    """
    if not 0 < prior < 1 or min(false_alarm_cost, missed_event_cost) <= 0 or delay_cost < 0:
        raise ValueError("invalid probability or cost")
    groups = {}
    for group, lr, reliability in evidence:
        if not group or not math.isfinite(lr) or lr <= 0 or not 0 <= reliability <= 1:
            raise ValueError("invalid evidence")
        value = reliability * math.log(lr)
        groups.setdefault(group, []).append(value)
    contributions = [0 if min(v)<0<max(v) else max(v,key=abs) for v in groups.values()]
    logodds = math.log(prior/(1-prior)) + sum(contributions)
    p = 1/(1+math.exp(-logodds)) if logodds >= 0 else math.exp(logodds)/(1+math.exp(logodds))
    threshold = false_alarm_cost/(false_alarm_cost+missed_event_cost+delay_cost)
    return {"probability":p,"threshold":threshold,"groups":len(groups),
            "decision":"review_alert" if p>=threshold and len(groups)>=2 else "monitor",
            "experimental":True}
