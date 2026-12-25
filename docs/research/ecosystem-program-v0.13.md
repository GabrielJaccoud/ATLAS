# NEXUS ECOSYSTEM v0.13 — ATLAS Technology Lab
25 December 2026. Experimental branch; no production deployment.

## Architecture and scope

Additive evolution from v0.12. Two central identities, 24 persistent Fractal
objects, 13 recurrent body states per node and optional 7×7 per-body grids
(15,288 cells). The original full neural pair can be run via the MNEMOS bridge;
its readiness is input to the descendants' state; independently accepted
child revisions are journaled back to each parent. New parent **decision
adapters**, not the original neural weights, incorporate child models and
actually influence route/feature choice. They maintain distinct independent
calibration and verification samples and may accept or reject the same
offer differently. No changes to historical neural physiology, physical
claims, or clinical inference. The full-pair demonstration is separate from
the compact comparative benchmarks.

Four experimental realm labels (material, vital, informational, relational),
each with 3 domains, plus a thirteenth withheld integration domain. Their
names are conceptual labels for **synthetic binary observations and logical
compositions**, not twelve implemented scientific simulators. A/B start with
permuted home domains and different feature strengths; their sensor
capabilities are heterogeneous in every experimental arm. Each agent has
144 labelled experiences on each training cycle (four such cycles), with
two-thirds focused on its home/related context and one-third balanced
exploration. Uniform control receives the same count, distributed over
all contexts/features. Independent streams may overlap in subject but
are not duplicate evidence.

The adaptive curriculum variant can change focus within the home realm,
choosing by previous-cycle parent calibration, and preserves a shared
exploration quota. No labels from the held-out context or final prediction
targets are used in training. Focus changes at consolidation, even in a
cycle without fresh child training; identity remains fixed.

## Six research mechanisms

- **Coalitions:** repeated complementary co-delivery creates edge affinity
  that changes future route ranking (bounded bonus). Affinities decay and
  weak links dissolve. No preassigned persistent team membership; initial
  sensor profiles and routing rules are designed, not emergent beings.
- **Homeostasis:** explicit local stress state, separate shocks and a bounded
  support budget (at most 6 transfers/cycle, cross-family donor). Recipient
  stress is reduced and donor load increases. Stress affects plant sensor
  fidelity and the learner's decision model. Recovery is a designed
  mechanism; its practical effect must be evaluated through task performance.
- **Ascending learning:** child statistical reliability proposals with
  explicit origin, rejected contradictory origins, candidate comparison on
  independent parent verification set. Accepted revisions change the actual
  adapter weights used in predictions, not only a feedback log.
- **Multiscale:** local feature estimates, realm-level shrinkage and context
  priors; transfer to an untrained 13th context. Parent decision hierarchy
  plus v0.12 recurrent local states; the optional detailed substate grids do
  not have a separate causal readout in these compact tests.
- **Channel models:** direct reference, optical and electromagnetic packet
  erasures/checksum rejects, stochastic hybrid, and no-signal null. Same
  number of attempted probes. Latency is a synthetic tick count, not wall
  time or physical speed. A separate idealized optical photon-count /
  additive Gaussian noise electromagnetic sweep tests sensitivity.
- **Cocreation:** multi-agent sequential planning of complementary features
  via expected reduction of decision risk. Counterfactual alternate plans
  are logged without treating their unobserved outcomes as evidence. The
  single-agent control chooses its best prior mean-reliability route before
  each problem, with identical six-probe budget.

## Projection-inspired representation

A source-inspired registry preserves distinct meanings rather than treating
all representations as physical entities: PAPS = bounded alternative plans,
NIVA = validated contributions, REN = recurrent conflicting information,
centelha = stable individual key, parallel possibilities = distinct contexts,
collective constructions = interaction-derived groups. The 11 constructive
role names and 6 stressor names are a taxonomy, not independent autonomous
agents or established dimensional counts. The shift scenario combines
drift, conflicting/duplicated reports, obstruction/interference and
localized shocks; it does not isolate all six stressors separately.
The 13 contexts are not the 13 body layers, and neither is the number of
descendant identities. The 7 recurrent REN and 5 subpersonality counts in
the conceptual material are not asserted as universal constants or modelled
as additional autonomous processes. No therapy claims, occult signal access,
or personal documents are included in the repository.

## Reproducibility and budgets

Run from repository root:
```sh
python -m atlas.worlds.ecosystem --db eco.sqlite --parent-db parent.sqlite --detailed --steps 1
python -m atlas.worlds.ecosystem_benchmark --seed 132501 --repeats 3 --groups uniform diverse no_coalition no_homeostasis no_ascent flat_scale solo optical electromagnetic hybrid null --output pilot.json
python -m atlas.worlds.ecosystem_benchmark --seed 9391213 --repeats 4 --groups uniform diverse adaptive --output confirm.json
python -m atlas.worlds.ecosystem_channels --output channels.json
python -m unittest discover -s tests/unit -p 'test_ecosystem*.py'
```

Each session has 6 cycles × 26 cases × 6 probes. Training totals 13,824
single binary labels and 124,416 parent-local/verification labels per
session, fixed across arms. The parent receives 4 local and 8 independent
verification samples per node/context/feature per cycle, for each parent,
regardless of the child's curriculum. Retention cycles omit child training
but still admit parent verification; they are not label-free inference.
Cases are matched across policies with common random draws, but not
statistically independent. The pilot used 3 seed clusters × 6 conditions
(18 paired sessions × 11 arms, 30,888 predictions); confirmation used 4
seed clusters × 6 conditions (24 paired sessions × 3 arms, 11,232
predictions). 252,720 attempted probes across both experiments. The extra
10 channel conditions × 20,000 bits are a separate idealized sweep, not
added to decision sample size. Bootstrap intervals over seed clusters
are exploratory. The pilot ran before the adaptive curriculum flag and
focus history were serialized; fixed-focus prediction logic unchanged.

## Results

Lower Brier is better. All following are synthetic and do not demonstrate
new biological or metaphysical phenomena.

| Pilot arm | Brier | accuracy |
|---|---:|---:|
| uniform | .147648 | 76.89% |
| diverse | .131645 | 80.09% |
| no coalition affinity | .131559 | 81.16% |
| no homeostasis | .133462 | 79.49% |
| no ascent | .141578 | 78.21% |
| flat scale | .134751 | 78.85% |
| single route/agent | .143700 | 77.99% |
| optical | .137682 | 78.74% |
| electromagnetic | .138972 | 78.31% |
| hybrid | .138218 | 78.85% |
| null signal | .189002 | 67.95% |

Relative pilot Brier improvements for diverse vs controls: uniform 10.84%,
no ascent 7.02%, flat scale 2.30%, solo 8.39%, no homeostasis 1.36%.
Coalition affinity worsened loss marginally (0.07%), not a demonstrated
gain. Solo, homeostasis and coalition bootstrap intervals span zero.
Withheld context in pilot: .15604 for diverse; .17737 flat scale;
.20627 solo. Uniform is better (.14291) than diverse on this context in
the pilot. Ascending gains in aggregate do not extend to every context.

Independent confirmation: uniform Brier .145869 (77.16% accuracy),
fixed diverse .146636 (76.95%), adaptive .145009 (77.22%). Fixed diversity's
pilot gain did **not** replicate in aggregate. Adaptive improved fixed
diverse by 1.11% and uniform by .59%, with exploratory intervals including
zero. In high-tension/shift conditions both diverse arms outperformed
uniform in confirmation; no universal dominance. Adaptive recorded 825
focus changes across sessions and distinct parent models.
No direct numeric comparison to v0.12's different two-feature tasks.

Pilot diverse: 49,089 accepted parent-adapter revisions, 3,888 conflicting
lineages quarantined, 7,279 cross-family successive deliveries, 261 support
events, 2,799 of 2,808 tasks with multiple delivered agents, and 16,848
counterfactual candidate comparisons. These are occurrences, not independent
facts. Recurrent pair A:01–B:08 remained prominent; the affinity bonus did
not improve aggregate predictive loss.

Optical delivery 88.51%, electromagnetic 90.03%, hybrid 89.42%, direct 100%,
null 0%, with deliberately chosen synthetic losses. Channel sweep details
in ecosystem-channels-v0.13.json. In near-null signal conditions error
approaches 50%; signal quality deteriorates with greater optical attenuation
or lower normalized SNR. This is not a calibrated tissue experiment; no
energy equivalence, nonlocal channel or measured biophoton data.

## Durability, integration, limits

SQLite MNEMOS append-only checkpoints contain model, local experiences,
learned links and curriculum. Test resume compares full detailed state hash
after interruption vs continuous execution. Optional original full-pair
bridge executed one round with full 24×13×49 detailed states and 560 accepted
adapter revisions (journaled). Parent and ecosystem DBs are separate, with
parent catch-up and idempotent export; not globally atomic. Source-inspired
labels do not imply consciousness, actual spiritual dimensions or therapeutic
effect. Ollama and Qdrant adapters preserved from earlier versions but not
connected to the user's Windows installation in this experiment. Production
site/API/app and operational ATLAS agents are not modified.
