# ATLAS — Ciência interna: cinco experimentos solicitados
**Edição:** 2026-12-17T13:31:24Z (10:31:24 BRT). Produtor: atlas-ciencia-interna. Modalidade: arquivo GitHub sem backend.

## Escopo, rastreabilidade e epistemologia
Execução civil, sem intervenção física/biológica, diagnóstico, acesso a Render ou publicação operacional. ARQUIVO.md consultado. Snapshot integral da branch de arquivo 4414f288ef096f69a6ec10c3438b5507ed9f12cc: 537 pacotes JSON; verificação textual por DOI, URL/ID estável e título dos três recursos não encontrou ocorrências na documentação Markdown/JSON de pesquisa. Não garante independência de todos os estudos ou cobertura de informação que não esteja no GitHub. Consultado backlog único de 15/12 (identifiability, bias_power, instrument_calibration, multimodal_fusion, psi_protocol) e código de esquema da branch atlas-1.9-possible-worlds (tipos scientific_paper, technical_report, other). Não foi reconstruído um inventário de hipóteses por ID canônico: IDs no intake ficam vazios, não inventados.

## 1 — Identificabilidade causal com mediador/fator latente
Proposição: um efeito aparente X→Y pode resultar totalmente de U oculto; instrumento Z independente de U e do erro de Y, relevante para X e sem caminho direto a Y, permite estimar efeito linear.
H0 beta=0; H1 beta=.2; H2 instrumento inválido (gamma=.2); H3 instrumento fraco (pi=.05). Modelo X=U+pi Z+eX; Y=beta X+U+gamma Z+eY, variáveis independentes normais padrão; proxy de U=U+eP. Estimador IV=Cov(Z,Y)/Cov(Z,X). Estimador de controle ideal residualiza X e Y em U (não inclui Z; quando gamma!=0 há confusão adicional). Erros padrão robustos aproximados; teste de Anderson-Rubin (AR) para beta=0 via forma reduzida. 3.000 repetições por cenário, n=500, seed 20261217.
| cenário | estimativa IV | rejeição H0 IV | rejeição H0 AR | mediana F |
|---|---:|---:|---:|---:|
| beta=0 pi=.8 gamma=0 | -.00229 | 4.53% | 4.37% | 160.54 |
| beta=.2 pi=.8 gamma=0 | .19552 | 67.63% | 61.87% | 160.43 |
| beta=0 pi=.8 gamma=.2 | .24862 | 91.17% | 88.87% | 161.20 |
| beta=0 pi=.05 gamma=0 | .87623 | 2.17% | 5.47% | .81 |
| beta=.2 pi=.05 gamma=0 | 1.64622 | 5.70% | 5.57% | .79 |
Naive H0 forte: média .37972; 100% falso positivo; proxy .23470 e 100%; controle ideal .00038 e 4.67%. IV válido cobertura 95.47% sob H0, 95.37% sob H1. IV fraco RMSE 36.46 e 129.93: média instável por razão com denominador perto de zero. AR não corrige instrumento inválido. Previsão: teste com variável exógena válida reduz vieses; sem instrumento justificável, abster de alegação causal. Nenhuma evidência empírica de acoplamento extraordinário.

## 2 — Erro de medição
Proposição: medir o mesmo sinal com erros independentes possibilita correção da atenuação. W=X+sigma e1, V=X+sigma e2, Corr(e1,e2)=rho, Y=beta X+eY. H0 beta=0; H1 beta=.5. OLS esperado beta/(1+sigma²); IV de réplica tende a beta/(1+rho sigma²), se restantes premissas válidas. Seis cenários, 3.000 repetições cada (n=500). 
| sigma/rho (beta=.5) | OLS | IV réplica | cobertura IV |
|---|---:|---:|---:|
| 0/0 | .49971 | .49971 | 94.07% |
| .5/0 | .40019 | .50038 | 95.20% |
| 1/0 | .25022 | .50281 | 95.23% |
| 2/0 | .09977 | .52688 | 94.80% |
| 1/.5 | .25022 | .33381 | 5.40% |
H0 sigma=1 rho=0: 4.83% OLS e 4.90% IV de falsos positivos. Custo baixo local. Independência de ruído precisa ser verificada com controles comuns e repetições; efeito não é causal se X confundido.

## 3 — Dados reais de biofótons (emissão ultrafraca de fótons, UPE)
Murugan et al., Cancers 2020, 10.3390/cancers12041001, https://www.mdpi.com/2072-6694/12/4/1001 (18/04/2020). Reanálise computada das médias e desvios publicados, tabelas 1–2, culturas celulares in vitro humanas e de camundongo, medidas de 100 s. Dados agregados, não séries brutas nem ensaio clínico. PMT=tubo fotomultiplicador. H0: médias por linhagem sem separação consistente; H1: emissão varia com estado/metabolismo/linhagem; H2: fundo, instrumento, composição, temperatura e tamanho amostral explicam parte da diferença; H3 (fronteira): componente informacional além de mecanismos conhecidos — não testado. Modelo de observação C~Poisson[T(d+eta Phi)], com possível sobredispersão; eta eficiência, d fundo, Phi fluxo detectável. Não ajustado a séries inexistentes.
| PMT | média das médias referência | média das médias malignas | diferença | AUC descritiva dos rankings de médias | acurácia balanceada leave-one-line-out |
|---|---:|---:|---:|---:|---:|
| 1 (7 linhagens) | 2739.67 | 3000.25 | +9.51% | .833 | .708 |
| 2 (11 linhagens) | 80.00 | 110.125 | +37.66% | .625 | .8125 |
Unidades publicadas fótons/s, cada linhagem igual peso; medianas de SD/média .292 e .716; não são grupos independentes (linhagens repetidas, mesma publicação), não fazer pooling, IC sem n individuais ou diagnóstico. AUC=proporção de pares ordenados corretamente, não capacidade clínica. As médias de algumas linhagens malignas estão abaixo das de referência, e as dispersões são amplas. O threshold leave-one-out é exploratório sobre 7/11 médias; sem validação externa. Ganho: teste de dependência de instrumento e necessidade de controles; não demonstra canal de informação, consciência ou psi. 
Busca adicional identificou Casey et al. (2025) https://doi.org/10.1016/j.isci.2025.112019, registros simultâneos de UPE e EEG em 20 adultos e cinco condições em ordem fixa, e dataset associado https://doi.org/10.5281/zenodo.13903556. Tentativa de download .mat da Figura 2B recebeu HTTP 403; nenhum dado bruto analisado desse estudo; permanece na fila, não nova evidência independente usada. 
Próximo: obter dados sem barreira de acesso, contagens temporais por detector, temporização, espectro, temperatura, fundo, amostra e geometria; separar emissão cutânea, artefatos ópticos e atividade neural, testar modelos nulo e alternativos com desenho pré-registrado e controle negativo; sem intervenção nesta sessão.

## 4 — Modelos neuroinformacionais: EEG real
UCI EEG Eye State, Oliver Roesler, 2013, https://doi.org/10.24432/C57G7J. Uma gravação contínua ~117 segundos, 14 canais, 14.980 amostras; rótulo olho aberto/fechado via vídeo. Download público https://archive.ics.uci.edu/static/public/264/eeg+eye+state.zip; SHA256 ARFF e6eccba033d8ce56d38d2f0cca2087356705425a5a2ddbb1012ef3b892bd5a4b, zip 49e7cbd14d303d63e772c7fcffa6b063bc52b97a7fa01b1135a9907b7715f415. Não republicar sinais pessoais brutos.
H0: não há ganho generalizável sobre baseline balanceado 50%; H1: energia espectral; H2: entropia espectral e correlação intercanal explicam variação; H3: combinação melhora previsão. Entropia H=-sum(p log p)/log(K), p espectro normalizado; autovalores normalizados da correlação como proxy de integração/diferenciação (não é IIT ou PCI). Modelos regressão logística regularizada, mesma família, C=.1, padronização só treino. 58 janelas não sobrepostas de 256 amostras (~2s), 4 excluídas por regra fixa de extremos, 54 usadas (30 abertas, 24 fechadas, rótulo majoritário). 5 blocos cronológicos, guarda de uma janela, sem janela de teste em treino. Uma dobra contém apenas olhos abertos; BA por dobra indefinida ali, agregada fora da amostra calculada com ambos rótulos. Teste estritamente futuro separado, 20 janelas (17 abertas, 3 fechadas). 
| modelo | BA blocos | AUC blocos | BA futuro | AUC futuro |
|---|---:|---:|---:|---:|
| média/amplitude | .425 | .399 | .451 | .510 |
| bandas espectrais | .471 | .446 | .588 | .608 |
| entropia/rede | .400 | .369 | .480 | .667 |
| combinado | .488 | .425 | .559 | .706 |
BA = acurácia balanceada, média das sensibilidades por classe; AUC = área sob curva ROC. Resultado negativo em validação bloqueada; futuro pequeno e desequilibrado, não confirmação independente. Nenhum ganho consistente, nenhum nível de consciência medido; estado dos olhos não é estado de consciência. Possíveis artefatos EOG (eletro-oculograma), movimento, deriva e autocorrelação; classificação não identifica mecanismo causal nem compara teorias completas de consciência. Próximo: base com muitos sujeitos e sessões, validação por sujeito e sessão, baseline espectral, modelos de complexidade e controles de artefato, dados de vigília/sono/anestesia somente de repositórios autorizados.

## 5 — Benchmark de calibração óptica histórica
Zalewski, NBS SP 250-17 (março 1988), https://www.nist.gov/system/files/documents/calibrations/sp250-17.pdf, tabelas 1–2. NBS é antecessor do NIST (National Institute of Standards and Technology). Responsividade típica de um radiômetro de fotodiodo de silício, A/W; modelo I=R(lambda)P+I_dark. Não é detector do ATLAS nem mede faixa de UPE em si. 72 pontos em 250–960 nm; 37 treino 35 retidos alternados; sem extrapolação. H0 constante igual ao valor de 550 nm; H1 interpolação linear; H2 cúbica monotônica por partes (PCHIP). 
| modelo | erro absoluto relativo médio | máximo | dentro dos limites históricos tabela 2 |
|---|---:|---:|---:|
| constante | 82.89% | 299.12% | 0/35 |
| linear | .5215% | 5.263% | 35/35 |
| PCHIP | .6178% | 4.869% | 35/35 |
Esses limites históricos, dependentes da faixa, são referência de comparação, não intervalo de confiança do interpolador e não certificação. Dados arredondados de curva típica, validação interna de interpolação, sem medição física nova. Próximo físico somente em laboratório qualificado: fonte óptica de referência rastreável, detector de interesse, monitor de referência, câmara escura, termometria, séries de escuro, estabilidade, linearidade, comprimento de onda, repetição independente, incerteza e certificado. Critério preliminar: concordância dentro da incerteza combinada em padrões cegos + repetibilidade + ausência de saturação; falha se ultrapassar limite, inconclusivo se incerteza/referência insuficiente. Nenhum equipamento operado.

## RIA e engenharia reversa — oportunidades do dia
Três candidatos vinculados aos IDs já existentes no backlog (não cria nova automação nem duplicata):
- **identifiability / bias_power** (ministério research_evolution): teste de inferência com instrumentos e ruído replicado. Baseline OLS; entradas X,Y,Z, covariáveis/replicatas, saída estimativa, erro, força e abstinência. Documentado: 33.000 M.C., controles; inferido: uso modular na biblioteca science_library.py. Confiança alta no regime sintético, maturidade teste sintético. Etapa RIA testar contra mais mecanismos e comparar com módulo prévio; sucesso FPR 2.5–7.5% no H0 válido e detectar instrumento fraco e exclusão não defensável; falha promover caso inválido; custo baixo, segurança somente dados civis, compatibilidade ainda avaliar, rollback não assimilar protótipo e preservar resultados. 
- **instrument_calibration / abba**: baseline R constante; comparação histórica 35 pontos, linear erro médio 0.52%, modelo mensurável R(lambda) e budget. Confiança alta na reanálise e baixa em extrapolação a UPE; maturidade replay histórico; próximo testar múltiplos certificados e sensor real, sucesso nos limites pré-especificados da referência e falha se instável/saturado, custo físico alto não cotado, equipamento e certificado pendentes; não confundir com validação instrumental; rollback preservar tabela e não aplicar a outro instrumento.
- **multimodal_fusion / psi_protocol**: baseline EEG espectral/OLS, proposta de fusão EEG/UPE com modelos alternativos de fundo e metabolismo; entradas registros temporais alinhados, proveniência por sujeito, variáveis ambientais, métricas BA, AUC, falsos positivos, ganho incremental em teste externo. Evidência negativa EEG de sessão única e UPE agregada sem acoplamento medido; dataset Zenodo bloqueado. Confiança baixa, maturidade análise histórica parcial; etapa observar/testar, não assimilar. Custo computacional baixo, coleta física não estimada; sucesso ganho replicado fora do sujeito, falha sem ganho, inconclusivo dados insuficientes. Rollback conservar baseline. Segurança civil e privacidade: não publicar dados brutos humanos.

## Testes, pesos, fila
Script v1, resultados brutos computacionais JSON e 13 asserts de regressão anexos. Replay determinístico idêntico. Python 3.12.16, numpy 2.3.5, scipy 1.17.0, sklearn 1.8.0. Executar após obter EEG público: python benchmark.py "EEG Eye State.arff" > results.json; python test_results.py results.json. Não são CI nem validação operacional.
Pesos bayesianos das hipóteses científicas internas: não atualizados (ausência de priors registrados, likelihood empírico independente e desenho apropriado). Afirmação metodológica restrita recebe suporte sintético; óptica recebe validação histórica de interpolação; UPE exploratória; EEG negativo; consciência fundamental, ontologias sutis, psi, SLCH e ASAS/ZAZA não promovidos. Não inventar expansão das siglas internas.
Fila P0: testar adversarialmente identificabilidade e erros correlacionados, comparar funções existentes; P1: EEG/UPE dados reais multi-sujeitos e metadados, validar por sujeito, recuperar dataset autorizado; P1: referências ópticas adicionais e incertezas; P2: calibração física por laboratório com certificado. Sem alteração de produção. Ingestão externa deliberadamente pausada, não falha de arquivo.

Glossário: H0/H1 hipótese nula/alternativa; IV variável instrumental; OLS mínimos quadrados ordinários; Monte Carlo simulação repetida; RMSE raiz do erro quadrático médio; F força da primeira etapa; UPE emissão ultrafraca de fótons; PMT fotomultiplicador; EEG eletroencefalograma; BA acurácia balanceada; AUC área sob curva ROC; PCHIP interpolação cúbica monotônica por partes; NBS National Bureau of Standards; RIA processo ATLAS de investigação e assimilação; CI integração contínua.
