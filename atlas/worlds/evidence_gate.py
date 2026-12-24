"""Reusable ATLAS evidence gate: provenance, dependence, revision.

The caller supplies a stable origin key and an independent verification
loss. Repetition does not create new independent evidence. A disagreement
within a declared lineage is quarantined, not silently resolved.
"""
from collections import defaultdict
from math import isfinite

def independent_origins(records, *, origin, content):
    groups=defaultdict(list)
    for record in records:
        key=origin(record)
        if not key:
            raise ValueError("Missing origin")
        groups[key].append(record)
    accepted=[]
    conflicts=[]
    for key,items in groups.items():
        if len({content(item) for item in items})==1:
            accepted.append(items[0])
        else:
            conflicts.append(key)
    return accepted,conflicts

def verified_choice(candidates, loss, baseline, margin=.001):
    if baseline not in candidates or not isfinite(margin) or margin<0:
        raise ValueError("Invalid baseline or margin")
    scores={key:loss(model) for key,model in candidates.items()}
    if any(not isfinite(x) or x<0 for x in scores.values()):
        raise ValueError("Invalid verification loss")
    best=min(scores,key=scores.get)
    if scores[best]>=scores[baseline]-margin:
        best=baseline
    return candidates[best],best,scores
