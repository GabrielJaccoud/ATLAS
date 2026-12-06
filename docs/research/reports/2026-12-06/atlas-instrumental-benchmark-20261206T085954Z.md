# ATLAS — Integração em produção e benchmark instrumental

UTC: 2026-12-06T08:59:54Z. PR #17 mesclado à branch atlas-1.9-possible-worlds, que atende API e site Render. Commit 084c06a6c0dc3f51c728b12abf29cc2d60a000a7. CI pós-merge aprovado; deploy e APK em verificação.

## Hipótese e teste
H0 operacional: calibração linear de dois pontos mantém todos os erros absolutos da segunda rampa <= 0,1% da amplitude (2.850 unidades de carga), tolerância ilustrativa ATLAS, não especificação NIST. H1: não linearidade/deriva/ruído fazem exceder o limite. Concorrentes: mínimos quadrados linear e quadrático. Dados físicos históricos de célula de carga Pontius, NIST, 40 medidas em duas rampas crescentes (20 de ajuste, 20 de validação). Fonte: https://itl.nist.gov/div898/handbook/pmd/section6/pmd611.htm ; coeficientes certificados: https://www.itl.nist.gov/div898/strd/lls/data/LINKS/v-Pontius.shtml .

| Método | RMSE carga | Erro máximo carga | RMSE % amplitude | Dentro da tolerância |
|---|---:|---:|---:|---:|
| ATLAS dois pontos | 6506.60 | 9084.17 | 0.22830 | 4/20 |
| Linear mínimos quadrados | 2873.04 | 5667.59 | 0.10081 | 11/20 |
| Quadrático mínimos quadrados | 327.90 | 748.21 | 0.01151 | 20/20 |

Coeficientes quadráticos do conjunto completo reproduzidos com tolerância relativa 1e-7; conferência contra referência NIST, não certificação de software. H0 falhou neste conjunto; candidato quadrático reduziu RMSE em 94,96% vs dois pontos. Sem atualização bayesiana numérica de hipótese ampla: um instrumento e rampas crescentes confundem tempo e carga. Nenhum instrumento novo operado. Não é evidência para psi, consciência ou biofields.

## RIA e próximo experimento
Candidata à expansão da biblioteca após outro conjunto instrumental independente, incerteza de referência, validação de monotonicidade, tratamento de extrapolação, cobertura de intervalo e teste de regressão. Ensaio físico futuro: sensor sob ensaio, referências certificadas com validade e incertezas, temperatura, timestamp, séries em ordem aleatória, zero, cargas ascendentes/descendentes, repetição em dias distintos, validação separada. Fixar tolerância para uso real antes da aquisição; falha se ultrapassada; inconclusivo sem certificado, repetição ou controle. Sem compra, montagem ou intervenção executada.

Script reproduzível: atlas-instrumental-benchmark-20261206T085954Z.py; resultado: atlas-instrumental-benchmark-20261206T085954Z-results.json. Executar com NumPy e código ATLAS no commit acima, PYTHONPATH apontando para raiz do checkout. Classe: replay computacional de medições físicas publicadas; não novo ensaio metrológico.

## Verificação pós-publicação — 06/12/2026 UTC
- Merge de produção: `084c06a6c0dc3f51c728b12abf29cc2d60a000a7` (PR #17).
- ATLAS CI 47630556960: success. Android APK 47630556963: success após repetir falha transitória HTTP 429 Maven Central; artefato 15979249608 (debug, instalação física não verificada).
- Render site `dep-dcai91a9lscs73aksi20`: live; HTTP 200. API `dep-dcai91a9lscs73akshng`: live às 09:03:07Z, mesmo commit; GET /health HTTP 200, production, normal, postgres. GET /openapi.json HTTP 200 com as rotas /research/science-library, /research/global-dedup, /research/adaptive-decision, /research/evidence-consistency e seu histórico. Não houve teste autenticado ponta a ponta em conta real nem instalação de APK.
- JSON arquivado em `dfd31f0560386f36d83c04040bad4e9113bc779b`; ATLAS Research Intake run 47630967808 completed/success; POST /research/github-intake HTTP 200 observado em logs do Render. Ingestão confirmada.
- Nenhum ensaio instrumental novo; candidato quadrático permanece em avaliação, não promovido.
