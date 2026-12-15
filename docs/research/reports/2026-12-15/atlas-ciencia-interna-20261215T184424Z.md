# ATLAS Ciência Interna — 15/12/2026

Continuação do MCCM de 14/12: benchmark sintético de confundimento, 4000 replicações; estudo celular UPE de 23/10/2026; sem validação física ou mudança de pesos empíricos. Deduplicação global não confirmada.

## Continuidade
Relatório de 14/12 atlas-ciencia-interna-20261214T180340Z e ARQUIVO.md consultados. Escopo permanente preservado; foco de hoje em biofótons e causalidade, não em todas as ontologias. Busca de código sem resultados; inventário completo e relatórios recentes das outras rotinas não recuperados.

## MCCM-001 — teste sintético
H0: sem acoplamento direto; H1: causa comum U; H2: acoplamento direto k; H3: erro de sensor ou confundidor oculto; H4: mecanismo adicional não identificado. X=U+eX; Y=U+kX+eY, U e erros normais independentes unitários. Regressão OLS com intercepto, teste t bilateral 5%, n=300, 2000 replicações por cenário, NumPy default_rng(151226), k=0 e 0.15. Em k=0, regressão ingênua rejeitou 2000/2000, ajustada por U 81/2000 (4,05%); em k=.15, 2000/2000 e 1451/2000 (72,55%). Resultado positivo metodológico, não evidência psi. Limites: U perfeitamente observado, amostras IID, sem defasagens, não linearidade ou erros de medição. Próximo: variar ruído de U, autocorrelação e controles negativos; validar taxa de falso positivo e poder em dados reservados. Nenhum peso empírico alterado. Aplicável como teste candidato a ASAS/ZAZA e SLCH, sem presumir suas definições.

## UPE
Fonte primária https://pubmed.ncbi.nlm.nih.gov/42933315/ (23/10/2026): culturas celulares, não ensaio clínico. MCF7 12588,36 vs 12121,51 contagens; A549 12646,78 vs 12162,80; MCF10A 12158,84 vs 12004,37. Baseline animal/vegetal https://doi.org/10.1021/acs.jpclett.4c03546 (24/04/2025). Revisão concorrente https://pubmed.ncbi.nlm.nih.gov/42923700/ (22/10/2026) enfatiza química oxidativa. Modelo N~Poisson(T[b+eta*s]); H0 fundo; H1 emissão metabólica; H2 luminescência residual; H3 canal óptico funcional: resposta do receptor dependente de transmissão óptica após controles; H4 contribuição adicional não caracterizada. H3 exige bloqueio óptico randomizado, controle térmico, meio sem células, registro cego, calibração e replicação. Contagens agregadas não permitem estimar fluxo ou capacidade do canal. Tradições de campos sutis e consciência fundamental não são evidência experimental. Sem teste físico nem atualização bayesiana empírica.

## RIA e engenharia reversa
Candidato metodológico: benchmark de confundimento, maturidade teste sintético, confiança alta no cenário simulado, baixa na generalização. Entrada séries e covariáveis, saída falso positivo/poder, baseline regressão ingênua; custo computacional baixo; sucesso próximo: controle nominal em cenários pré-registrados, falha: inflação persistente; inconclusivo se confundidor não mensurado. Etapa simular; rollback manter análise anterior, não promover código. Candidato instrumental UPE: documentação pública, fotomultiplicador, fonte calibrada, escuro e controles de meio; sucesso detectar fluxo conhecido dentro da incerteza de calibração; falha viés sistemático; inconclusivo abaixo do limite de detecção. Etapa observar/modelar; custo instrumental a cotar; sem intervenção autorizada. Nenhuma assimilação operacional qualificada.

## Fila
1. Evolução científica: reproduzir benchmark com confundidor ruidoso e autocorrelação. 2. Física: obter dados brutos e orçamento de incerteza. 3. Neurociência: selecionar dados públicos com estados de consciência e controles. 4. Engenharia: comparar inventário antes de implementar; sem merge/deploy. Glossário: H0 hipótese nula; UPE emissão ultrafraca de fótons; OLS mínimos quadrados ordinários; MCCM modelo de coerência causal multiescala. RIA/ASAS/ZAZA/SLCH nomenclaturas internas sem expansão verificada.

Arquivo apenas; ingestão deliberadamente pausada. Sem dados pessoais. DOI normalizado nesta edição; novidade no acervo global não confirmada, IDs de hipóteses não verificados.
