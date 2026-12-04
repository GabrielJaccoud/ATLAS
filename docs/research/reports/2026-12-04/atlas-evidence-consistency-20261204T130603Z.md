# Aquisição ATLAS — coerência interna das evidências

2026-12-04T13:06:03Z

Aquisição tecnológica experimental: motor de coerência documental, integrado a API autenticada e interface compartilhada web/mobile. 28 testes específicos, 109 testes totais e build Vite passaram; Ruff passou. Contradições numéricas de mesmo escopo, versões, dependência declarada, cortes temporais e lacunas. Exemplo Kp sintético, sem confirmação física. H0: ausência de ganho na perda ponderada ante leitura manual; teste histórico não executado por falta de corpus rotulado independente, versões e timestamps. PR #16 em rascunho; sem implantação em produção, sem alerta automático, sem promoção operacional.

Código: https://github.com/GabrielJaccoud/ATLAS/blob/5184f00da8a0f8d14671662a58d4c8c3d16cba20/docs/research/evidence-consistency-v0.1.md
PR: https://github.com/GabrielJaccoud/ATLAS/pull/16

## Protocolo de implementação e pesquisa

# ATLAS Evidence Consistency Engine — v0.1.0

**Status:** implementation experimental; local unit/API tests and shared web/Android frontend build.
No historical benchmark, production calibration, real-sensor verification or deployment claimed.

## Origin and integration

Radar Matinal 2026-12-04 raised a possible contradiction between a numeric forecast table and
a textual forecast explanation. This implementation uses a **synthetic** example (Kp = 5 versus
Kp < 5); it does not independently reauthenticate that bulletin or establish the physical event.
It extends the accumulated scientific-assimilation roadmap with identity, temporal integrity
and explicit consistency checking **before** model updates. Does not modify evidence ingestion,
Bayesian weights, alerts, authentication or permissions. Use the existing authenticated API.

- POST /research/evidence-consistency: 2–50 explicit claims, cutoff (as_of), mode and optional save.
- GET /research/evidence-consistency/history: latest 20 saved audit results.
- Research → Laboratory: shared responsive React panel; preview by default, opt-in persistence.
- Original claim excerpts, source IDs, URLs, version, declared source group and timestamps preserved.
- Missing/future availability is excluded and reported. Exact scope includes subject, metric,
  statistic, unit, modality and validity interval. No implicit unit conversion.
- Pair inconsistency: the numerical sets defined by eq/lt/le/gt/ge/range are disjoint.
  Open and closed endpoints are handled explicitly. Unmatched scopes/claims are reported.
- Distinguish internal conflict, version differences and cross-document conflict; shared origin
  is a declaration, not inferred independence. Compatible is not verified true.
- No automatic alert dispatch, hypothesis promotion, correction, or deletion of source records.

## ARO / RIA candidate

H0: the detector does not reduce weighted interpretation/alert loss relative to manual
reading without structured audit. H1: it reduces that loss on independently labeled documents.
L = C_FA*N_FA + C_OM*N_OM + C_delay*delay. Costs must be elicited per domain and fixed before
test. Controls: agency, version, metric, modality, time horizon, missing data, language,
source dependence and event. Benchmark: freeze as-of timestamps, separate events and agencies
between training/development and test, retain legitimate revisions and near misses, report
precision, recall, uncertainty intervals and latency. Compare false conflicts and missed conflicts.
Promotion gate: demonstrate lower held-out loss with acceptable delay, quality and security review.
Minimum data missing: timestamped bulletin versions, independently labeled pairs and actual
measurements (if testing forecasting effects), original issuance/correction times, alert logs.
Historical context is appropriate for forming hypotheses, not proof. No empirical test executed.

Complexity: O(n²), maximum 1,225 pairs; no model calls; acquisition/annotation costs unknown.
Compatibility: Pydantic/FastAPI + existing records store; same frontend for app/site.
Rollback: revert feature commit or remove navigation/API routes, preserving saved audit history.
Human review required for conflicts, uncovered claims or unknown availability; all consequential
decisions require human review regardless of result. Do not infer physical truth or independence.
Regression tests cover scope, timestamps, open/closed bounds, provenance, versions, input validity,
auth and opt-in persistence. No benchmark or production release without validation.


## Resultado e proveniência

Resultado positivo de engenharia: 28 testes específicos e 109 testes gerais aprovados, Ruff aprovado e build web/mobile aprovado (aviso de tamanho de chunk 3D). Resultado empírico: inconclusivo, não executado por falta de dataset mínimo. Confiança 0,9 é avaliação qualitativa da implementação testada, não probabilidade calibrada. Arquivamento e ingestão são etapas distintas; ingestão pendente no momento de criação deste relatório. Nenhuma alteração de segurança, permissões ou produção.
