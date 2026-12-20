# ATLAS Ciência Interna — 20/12/2026 — MFC 0.8

MFC 0.8: benchmark sintético de não estacionariedade em contagens fotônicas. 2000 réplicas por condição, 1000 janelas, NumPy seed 42. Fano médio 0,999 estacionário e 2,000 alternante; rejeições 4,65% e 100%; ajuste pela taxa conhecida 5,7%. Nenhuma validação física; deduplicação global incompleta, findings vazio. Ingestão pausada.

## Literatura
Optics Letters 51(12), 3281 (2026), https://opg.optica.org/ol/abstract.cfm?uri=ol-51-12-3281 : reconstrução de distribuições fotônicas por máxima verossimilhança regularizada, controle laser e emissão biológica não estacionária; dados brutos não públicos. Revisão https://doi.org/10.1002/nap2.70340 discute calibração e metabolismo oxidativo. Não confirmada novidade global. Nenhum achado externo promovido.

## Hipóteses e método
H0: contagens Poisson com taxa variável por metabolismo ou ambiente; H1: dependência temporal residual após controle; H2: comunicação causal por canal óptico; H3: acoplamento adicional com previsão independente. Fano = Var(N)/E(N) = 1+Var(lambda)/E(lambda) para mistura Poisson. Taxas 20/30 alternadas produzem Fano teórico 2 sem comunicação. Teste unilateral aproximado qui-quadrado 999 graus de liberdade, limiar 1,074717. Código reproduzível: NumPy default_rng(42), a=r.poisson(25,(2000,1000)), b=r.poisson(np.tile([20,30],500),(2000,1000)); F=x.var(1,ddof=1)/x.mean(1); Pearson sum((b-lambda)**2/lambda) comparado ao quantil 95% chi2(1000). Resultados acima. Taxa conhecida é controle idealizado, não estimada. Sem alteração de pesos empíricos.

## RIA — candidato experimental MFC-STAT-08
Motor de calibração temporal: entradas contagens, temperatura, controles escuros, eficiência, timestamps; saída resíduos e incerteza. Baseline Fano global; comparar modelo Poisson variável e alternativas em dados independentes. Confiança metodológica alta, maturidade teste sintético. Custo computacional baixo; risco sobreajuste; rollback por isolamento/versionamento. Critério futuro: falsos positivos <=5% com intervalo de confiança e poder >=80% para efeito pré-especificado. Física: calibração óptica e tempo morto; biofísica: dados simultâneos metabólicos; estatística: validação fora da amostra. Nenhuma intervenção física. Demais linhas permanentes, inclusive consciência, psi, corpos sutis e Gaia, sem atualização empírica. ASAS/ZAZA: aplicação candidata a sinais não estacionários. Relatórios das demais rotinas e PRs não revisados integralmente. Compatibilidade não verificada.

## Glossário
MFC: Matriz Fotoinformacional da Consciência; UPE: emissão ultrafraca de fótons; RIA: investigação e avaliação de assimilação; Fano: variância dividida pela média.

## Operação
ARQUIVO.md e workflow consultados: job de ingestão desabilitado por condição falsa. Sem API, Render, site ou app. Arquivamento não equivale a ingestão.
