# NEXUS FRACTAL v0.12 — ATLAS Technology Lab
25 December 2026 — experimental branch, no production deployment.

## Implementation and scope

The original complete v0.10/v0.11 pair and all historical experiments remain
unchanged. This is an additive computational research module. The default
architecture has two parent identities A/B, 12 descendant agents each,
13 longitudinal operational layers and a transverse recurrent network per
agent. The detailed mode allocates 7 × 7 cells per layer (15,288 additional
substates across 24 agents); compact benchmarks instead update 312 scalar
layer states, not the detailed grids or the 36 original neural populations.
The parent bridge preserves both full original organisms in a separate SQLite
database, and publishes readiness summaries and verified candidate feedback
explicitly. No claim of physical dimensions, biochemical measurements,
subjective consciousness, nonlocal signaling, or clinical efficacy.

### Representation

The labels distinguish functional levels from physical space, using a proposed
ordering rather than asserting a universally established taxonomy:

1. monad: identity activation; 2. celestial: communication; 3. atmic: direction;
4. co-creator: cooperation; 5. buddhic: conflict regulation;
6. transcendental: uncertainty/exploration; 7. higher mental: abstraction;
8. integrative: confidence integration; 9. lower mental: calibrated rate;
10. emotional: tension; 11. subtle: transduction; 12. astral: internal posterior;
13. physical: observed bit. Electrical network: bounded bidirectional
recurrent propagation within each agent. In detailed mode, each layer has
a 7×7 periodic-neighbor diffusion grid; the scalar layer updates drive the
grid and the grid is not yet used as a separate readout in the prediction.
All layers remain available; event-driven updates do not simulate sleep or
independent physical time. Inactive nodes update at learning-cycle boundaries.

The registry contains 25 routing/inspection centers (primary, secondary,
extended), including distinct Ajna roles; twelve dimensionless attribute
readouts (rays); and nineteen archetypal role names (e.g. transport, memory,
verification, recovery and cooperation). These are computational labels,
not measured frequencies or therapeutic parameters. Some correspond to
actual operations (verification, communication, storage, identity, planning,
rerouting); others are cataloged functional interpretations rather than
separately validated or self-creating autonomous entities. The 19 roles
are not 19 independent LLM processes. Coalition formation measures actual
co-selection of distinct agents and tracks repeated partnerships; autonomy
of emergent organizations remains a future experimental question. The
source is shared message/knowledge infrastructure, not a privileged oracle.

Personal memory = per-agent episodes, incoming messages and calibration counts;
ancestral = IDs of explicit shared parent offers; counterfactual = unobserved
branches of the risk calculation (not observed events); collective = public
candidate feedback, co-selection and route summaries. The SQLite authority
keeps append-only checkpoints and scope-separated records. No private raw
parent traces are exported; shared feedback is not automatically incorporated
into parent model weights. Parent readiness modulates descendant state before
each round. Parent and child checkpoints in separate DBs are not globally
atomic; the orchestration catches up the parent first and idempotently exports
child feedback after the child checkpoint. Independent model retraining based
on descendant learning is still to be designed and validated.

### Algorithms

- Each decision permits exactly 4 single-bit observations, and planning sees
  only rates, observed bits and the set of possible outcomes. No test labels
  reach the learner.
- Individual local histories yield cumulative and recent estimates; peer
  candidate reports can be corrupted, duplicated and contradictory. Reuse
  the v0.11 evidence gate to deduplicate/quarantine by origin and compare
  candidate models on separate verification measurements, with a margin.
- Direct messages between selected fractals carry prior observed provenance
  and posterior summaries; such messages are not an additional independent
  observation. A receiver can update local activation with the prior message.
  Central A/B and fractal A↔B connections are explicit and countable.
- In echo scenarios the same provenance identifies common-mode sensor
  observations; gate-enabled arms reject a repeated likelihood update, even
  though each physical (simulated) probe still incurs its full budget.
- Local recurrent dynamics and a graph of communication opportunities
  implement expansion/recollection computationally. Ring routing selects a
  rotating local neighborhood; it is not a physical field model.
- Focus12: before the new cycle, select prior-cycle calibrated specialists
  using uncertainty-adjusted quality. Allocate about 60% of labelled
  calibration/verification observations there, reserving at least 40% or one
  observation per channel/feature for exploration. No extra samples. Start
  with the initial two parent-facing sensor channels. A conservative
  small-sample shrink toward 0.5 is applied after verification to newly
  selected estimates. Feedback reports the candidate and independent gain
  before this additional regularizer; the actual applied model is separately
  serialized in each recipient's rate table. Margins refer to the candidate,
  not automatically to the regularized final estimate.
- No mechanical sleep state; all active agents update on relevant events
  and preserve episodic memory. Discrete cycles control consolidation.

## Experimental design

Both batteries run 11 configurations, 4 regimes (low, medium, high, ramp),
4 environments (stable, changed specialization at cycle 3, poisoned peer
reports, explicitly duplicated sensor lineage), and 5 cycles. Counts of
single labelled training observations: 168/112/0/168/0 per session, 168
independent verification observations per cycle. Test: 32 cases/cycle
(XOR/AND/OR/IMPLIES), 4 probes/case. Same hidden test tapes across policies;
candidate pools differ by number of descendants. Calibration and verify
assignments differ but total cost is held fixed. Sensor quality is synthetic,
not a biological measurement. "Dyad" is the 2-channel compact control within
this new experiment, not the numerical benchmark from v0.11.

| Group | Configuration |
|---|---|
| dyad | 1 channel per parent, pair control |
| flat12 | 24 agents, global candidate ranking |
| hier12 | Two local candidates per family |
| ring12 | Rotating limited neighborhood |
| isolated12 | 24 agents, no inter-family communication |
| ungated12 | 24 agents, unvalidated peer estimates & no lineage dedup |
| full7/12/13/14 | Adaptive network, different cardinality |
| focus12 | Adaptive 24 agents, focused learning + uncertainty regularizer |

Comparison measures loss, classification, calibration, transfer to the
predefined IMPLIES task, retention without fresh training, drift, provenance,
route operations, and descriptive wall time. No open-domain generalization
or energy consumption measurement. Structural and budget effects are not
fully separable in all comparisons. Flat/hier/ring comparisons at 24 nodes
are closer topology controls, with the adaptive arm adding a small preference
for diversity/state. Candidate accuracy estimates with sparse verification
can overfit; this is a remaining risk.

Main: seed 12250701, 4 seed clusters × 16 conditions = 64 sessions.
Independent follow-up: seed 52312291, 5 clusters × 16 = 80 sessions.
Total 144 paired sessions, 23,040 decisions per policy, 253,440 decisions
and 1,013,760 test probes over eleven policies. These are not independent
observations; only nine independent seed clusters across the two batteries.
Bootstraps re-sample clusters and are exploratory. Focus variant was designed
after a preliminary run, then evaluated on the independent seed set.

### Results, independent follow-up

| Policy | Brier | Accuracy |
|---|---:|---:|
| dyad | 0.12055 | 81.91% |
| flat12 | 0.14818 | 78.21% |
| hier12 | 0.14873 | 77.87% |
| ring12 | 0.14799 | 77.88% |
| isolated12 | 0.16376 | 74.49% |
| ungated12 | 0.15031 | 78.63% |
| full7 | 0.13841 | 79.71% |
| full12 | 0.14483 | 78.55% |
| full13 | 0.14277 | 79.12% |
| full14 | 0.15163 | 77.91% |
| focus12 | 0.12589 | 81.00% |

Focus reduced Brier 14.08% vs full12 in the main experiment and 13.08%
in the confirmation (absolute difference 0.01894, exploratory cluster
bootstrap interval [0.00727,0.02896]). Focus remains 4.43% worse than the
two-channel control over all conditions; exploratory paired interval for
dyad minus focus [-0.01231,0.00163] includes zero. Full12 vs isolated12
reduces Brier 11.56%; the comparison combines availability of external
channel routes and actual communication. Full12 vs ungated12 reduces Brier
3.64% but the 5-cluster interval includes zero. No optimum of 7, 12, 13
or 14 has been established. The original pair has more calibration per
channel; expanding under fixed supervision can degrade learning.

| Regime | Dyad | Full12 | Focus12 |
|---|---:|---:|---:|
| Low | 0.06837 | 0.08771 | 0.07229 |
| High | 0.16964 | 0.20356 | 0.18054 |
| Ramping | 0.12233 | 0.13665 | 0.11986 |

Focus12 wins the aggregate ramping condition narrowly (2.02% vs dyad); no
guarantee across individual seeds or other environments. It reduces the
full12 loss under high tension by 11.31%, but does not beat dyad.
In the confirmation focus12 recorded 26,940 cross-family fractal messages,
10,851 rejected peer-estimate occurrences, 110 repeated observation
likelihoods rejected, and 24,916 candidate revisions. Counts include the
same lineage in different cycles and multiple decisions (not unique external
facts). Coalition data shows 7,338 joint task appearances of A01/B01 plus
many other observed pairs; this measures co-selection, not consciousness.

### Resumption and tests

Real separate-process test of both complete original parents and 24 detailed
fractal agents: advance one cycle, exit, resume one more cycle. Compare to
independent uninterrupted two-cycle run. Both parent and fractal digests
match exactly (see fractal-resume-v0.12.json). Eight ancestral shared
references and 96 child-to-parent feedback records at second checkpoint.
The 109 Python tests (including six new fractal tests) passed; 33 previous
Node tests and one new dashboard test passed. Browser layout was not tested.
Ollama/Qdrant adapters remain available via v0.11 MNEMOS local index;
semantic retrieval and new physical bio-optical channels are not measured in
this experiment. Previous neural, endocrine, optical and aggregate modules
are preserved, not overwritten. No live Windows environment validation.

## Run locally (Python 3.12+)

From the research branch root:

```powershell
py -3 -m atlas.worlds.fractal_system --steps 1
py -3 -m atlas.worlds.fractal_system --steps 1
py -3 -m atlas.worlds.fractal --db custom-fractals.sqlite3 --fractals 12 --focus --steps 1
py -3 -m atlas.worlds.fractal_benchmark --seed 12250701 --repeats 4 --compact --output fractal-main.json
py -3 -m atlas.worlds.fractal_benchmark --seed 52312291 --repeats 5 --compact --output fractal-holdout.json
py -3 -m unittest discover -s tests/unit -q
node --test tests/nexus/*.test.cjs
```

Open apps/mobile/public/fractal-lab.html locally for an offline dashboard
of archived results. It does not run new experiments or require a server.
Do not publish real SQLite databases, private research documents or credentials.

## Production gate

Keep the two central organisms as the reliable fallback. The expanded network
is a research configuration, focus as its default exploration strategy. Do
not select a topology using holdout labels. Next freeze a policy selector
using validation-only estimates, test equal supervision and risk budgets,
increase independent seeds, test stronger cross-agent knowledge transfer,
factorial ablate focus/regularization, test complete 7×7 body readouts, and
evaluate on real timestamped ATLAS tasks. No automatic promotion to ATLAS
site, app or production API.
