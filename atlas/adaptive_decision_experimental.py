"""Experimental decision policy; not calibrated for operational use."""
import math

def evaluate(prior, evidence, false_alarm_cost, miss_cost, delay_cost=0.0):
    """Evidence tuples: (provenance_group, likelihood_ratio, reliability).
    One representative per group; conflicting groups are flagged.
    Costs must share units. No external action is performed.
    """
    if not 0 < prior < 1 or not math.isfinite(prior):
        raise ValueError("prior must be strictly between zero and one")
    costs = (false_alarm_cost, miss_cost, delay_cost)
    if any(not math.isfinite(c) or c < 0 for c in costs) or sum(costs[:2]) <= 0:
        raise ValueError("invalid costs")
    groups = {}
    for group, lr, reliability in evidence:
        if not group or not math.isfinite(lr) or lr <= 0 or not 0 <= reliability <= 1:
            raise ValueError("invalid evidence")
        groups.setdefault(group, []).append(reliability * math.log(lr))
    log_odds = math.log(prior / (1-prior))
    conflicts = []
    for group, values in groups.items():
        if min(values) < 0 < max(values):
            conflicts.append(group)
            continue
        log_odds += max(values, key=abs)
    posterior = 1/(1+math.exp(-max(-700,min(700,log_odds))))
    threshold = false_alarm_cost/(false_alarm_cost+miss_cost)
    alert_loss = (1-posterior)*false_alarm_cost
    silence_loss = posterior*miss_cost
    return dict(posterior=posterior, threshold=threshold,
                recommendation="review" if conflicts else ("alert_review" if posterior >= threshold else "monitor"),
                independent_groups=len(groups), conflicts=conflicts,
                alert_loss=alert_loss, silence_loss=silence_loss,
                max_value_of_perfect_information=min(alert_loss,silence_loss),
                delay_cost=delay_cost,
                further_review_economically_possible=delay_cost < min(alert_loss,silence_loss),
                calibrated=False)
