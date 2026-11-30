# ATLAS — Scientific assimilation roadmap
Status: proposed except isolated adaptive decision module and authored regression tests. No production release.
## Pipeline
All five routines -> immutable reports/intake -> deduplication by stable source ID and provenance -> evidence graph -> hypotheses/worlds -> RIA -> experiment -> calibration -> reviewed release -> API/PWA/Android.
Audit all historical reports before claiming full assimilation. Preserve negative results and publication/event/ingestion dates. Separate primary evidence, research, confirmed program, classification without content, insider claim and rumor.
## Decision lab
Experimental module atlas/adaptive_decision_experimental.py uses weighted log likelihood ratios, one representative per provenance group, conflict review, cost-sensitive threshold and perfect-information upper bound. Reliability exponent is heuristic; no operational calibration. Delay bound is not actual expected value of information. No external action.
Tests: tests/test_adaptive_decision_experimental.py. Authored, not executed in this session.
## Research tracks
Evidence graph: trace original source, cluster copied reports, verify independence; benchmark duplicate invariance.
Threshold engine: chronological held-out evaluation by domain and horizon (72h,7d,30d,90d,1y), compare fixed threshold, base rate and current ATLAS. Measure Brier score, log loss, calibration, false alerts, misses, lead time and realized cost. No promotion without measured improvement and uncertainty intervals.
Historical replay: freeze as-of timestamps, prevent leakage, retain unresolved outcomes separately.
Experiment lab: compare competing hypotheses, expected information gain versus cost, risk and delay.
Anomaly fusion: sensor calibration, synchronized time, uncertainty and mundane alternatives.
Stargate / Anímico–Parapsicológico: historical document audit, blinded scoring, randomized controls, preregistration, independent replication; do not infer psi from program existence. No human or biological interventions authorized here.
Neuroscience: distinguish electrical activity, information processing, cognition and phenomenal consciousness; organoid references from vigilance report require full-text verification.
RIA: inventory existing methods, reproduce baseline, isolate candidate, test, audit, version, feature flag, rollback. No prestige-based promotion.
## Integration gates
Inspect current API and UI, reuse existing worlds and research endpoints; authenticated simulation endpoint and shared responsive lab, no autonomous external actions. Validate schemas, unit/integration tests, historical benchmark, mobile build, deployment health and intake workflow success. Preserve previous release and rollback. Update all five routine prompts only after reviewing current configuration; track ingestion separately from GitHub publication.
