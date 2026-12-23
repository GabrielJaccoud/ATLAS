# ATLAS NEXUS — NeuroLab v0.2

**Estado:** laboratório computacional sintético, integrante da branch experimental NEXUS. Não é um cérebro digital completo, organoide físico, inteligência consciente, intervenção clínica ou instrumento de detecção de experiências subjetivas. Nenhuma promoção operacional é automática.

## Arquitetura

| Subsistema | Implementação | Estatuto |
|---|---|---|
| Organoides virtuais | 1–8 populações coletivas E/I; isoladas ou ligadas em anel | abstração sintética, não cultura celular |
| Circuito cerebral | 9 compartimentos: tálamo, córtices sensorial, associativo e pré-frontal, hipocampo, amígdala, tronco cerebral, cerebelo, núcleos da base | grafo ilustrativo, não conectoma medido |
| Regulação neural | excitação, inibição, adaptação, estado redox/energético, ruído comum/local, plasticidade opcional | equações de população, coeficientes não ajustados a tecido |
| Circadiano | retina/luz → SCN → via simpática (PVN, medula, gânglio cervical superior abstraídos) → pineal/melatonina | mecanismo geral fundamentado; dinâmica numérica sintética |
| Endócrino | hipotálamo/CRH → hipófise/ACTH → adrenal/cortisol e feedback; pressão de sono e vigília imposta | mecanismo geral fundamentado; não concentrações reais |
| Óptico | emissão dependente do estado redox, 4 bandas espectrais, atenuação, eficiência de detecção, fundo e ruído de disparo | orçamento de fótons ilustrativo; não espectro específico de pineal ou cérebro |
| Comunicação óptica | realimentação hipotética local, zero por padrão, bloqueio explícito | hipótese separada da emissão física; não mecanismo comprovado |
| Hipótese de entrada latente | entrada temporal compartilhada e relabeling idêntico | controla confusão; não discrimina hipótese interdimensional de um campo comum observacionalmente equivalente |
| Controle quântico | probabilidades conjuntas de um singlete ideal, marginais invariantes | demonstração matemática independente, sem acoplamento neural/cósmico |

### Escalas e equações

- Rede: estados normalizados 0–1. E/I inspirados em Wilson–Cowan, não parâmetros do artigo. Alvos sigmoides de excitação e inibição; adaptação segue E e estado redox segue uma função de E/I. Atualização por relaxamento exponencial com alvo avaliado no ponto médio; taus sintéticos E = 0,045 s, I = 0,028 s, adaptação = 0,32 s, redox = 0,5 s. Pesos direcionais W[target][source], normalização de entradas se soma >1, plasticidade opcional correlacional com decaimento e limites, somente em arestas pré-existentes.
- Simulação neural de segundos, padrão 5 s, dt=0,01 s. Comparação pareada com um pulso virtual em 1–1,2 s e um controle sem pulso, com a mesma semente de ruído. Resposta local/remota: diferença absoluta média pós-pulso; remota é média entre os demais nós, não uma medida universal de integração. Mais nós não implicam uma resposta média maior. Correlação: Pearson entre nós no controle, sem implicação causal. Um único nó não permite correlação remota.
- Relógio endócrino separado: 72 h integradas, 48 h de warm-up e últimas 24 h reportadas. Fase diária e vigília impostas (luz diurna 07:00–19:00); não é previsão de sono, entrainment, secreção ou concentração. O estado de alerta selecionado modula apenas o modelo cerebral, nunca o organoide isolado ou anelar.
- Óptica: N_emitido = número de nós × taxa-base sintética × redox médio × peso de banda × exposição. N_detectado = N_emitido × exp(-tau_banda × profundidade óptica) × eficiência quântica assumida. Soma de sinal, fundo e dark count; desvio padrão Poisson aproximado sqrt(contagem esperada); S/DP não é probabilidade de detecção e ignora variação instrumental adicional. Pesos, tau, eficiência e taxa não são calibrados. Não confundir fótons emitidos por metabolismo com sinal enviado ou recebido por neurônios. A atenuação no módulo hipotético é local; nenhuma ligação a fonte cósmica.
- Modelo quântico separado: P(x,y|a,b)=(1−xy cos(a−b))/4, para x,y=±1, marginais de 1/2. O singlete ideal não é hipótese de qubits cerebrais, e não permite enviar mensagem por emaranhamento sozinho.

## Usar

Abra localmente o arquivo bruto `apps/mobile/public/neural-lab.html` em navegador moderno; não há API, instalação ou dependência remota. Baixe também `nexus.html` para navegar entre os dois laboratórios. Simule os cenários, compare parâmetros, execute benchmark e exporte JSON. O formato NeuroLab é um registro de simulação, não uma observação empírica aceita no NEXUS v0.1. Não alimente o Evidence Graph como fato nem use os resultados para pesos bayesianos de consciência.

CLI Python (stdlib):

```sh
python -m atlas.worlds.neural_dynamics > simulation.json
python -m atlas.worlds.neural_dynamics --config config.json
python -m atlas.worlds.neural_dynamics --benchmark
python -m unittest discover -s tests/unit -p test_neural_dynamics.py
node --test tests/nexus/neural-lab.test.cjs
```

Configuração JSON: objeto contendo campos opcionais de Config, por exemplo {"architecture":"brain","hour":2,"night_light":0,"optical_gain":0}. Campos e intervalos em neural_dynamics.py. Não há procedimentos biológicos físicos.

## Benchmark sintético e falsificabilidade

Arquivo `neural-lab-benchmark-v0.2.json`, gerado pelo CLI. A comparação isolado/conectado testa o mecanismo escrito no código, não se organoides reais se comportam assim. Sinais simulados ilustram requisitos de controle, não dados provenientes de estudos.

- Entrada comum: correlação próxima de 0,999, resposta remota zero. Correlação não estabelece comunicação.
- Acoplamento anelar: diferença remota diferente de zero; anel 4 ~0,00597, normalizada. Sem acoplamento, resposta remota zero.
- Canal óptico artificial: diferença remota ~0,000206 nas condições do benchmark; com bloqueio, zero. Resultado construído pelo mecanismo hipotético escolhido, não prova experimental.
- Pineal: índice de melatonina às 02:00 ~0,881 em ausência de luz noturna e ~0,034 sob luz noturna imposta. A direção está programada e não valida magnitude fisiológica.
- Relabeling de uma entrada latente idêntica: trajetória idêntica. Sem previsão distinta e observável, as ontologias concorrentes não são identificáveis.
- Singlete: alteração de ajuste local não altera a marginal remota no modelo ideal.
- Sensibilidade numérica sem ruído: dt=0,02 s → 0,006702; 0,01 s → 0,006048; 0,005 s → 0,005923 na resposta remota. O passo padrão difere ~2,1% de 0,005 s neste cenário, não é demonstração de convergência para todas as configurações; 0,02 s é grosseiro para esta comparação.

Testes: 13 unitários Python e 9 JavaScript (incluindo paridade dos resultados completos Python/JS em quatro configurações com tolerância absoluta 1e-9). Testes das regras e controles do código, não benchmark fisiológico. A interface é HTML autônomo; teste real visual/interação em navegador não foi realizado. Estado: experimental.

## Fontes científicas — fundamentação, não calibração

- Wilson, H.R. & Cowan, J.D. (1972), Excitatory and inhibitory interactions in localized populations of model neurons, https://doi.org/10.1016/S0006-3495(72)86068-5.
- Duenki e Ikeuchi (2026), estudo de organoides interconectados (connectoids), https://doi.org/10.1038/s42003-026-09589-9. Evidência de dinâmica de rede em organoides, não experiência subjetiva.
- Estudo de dinâmica de organoides de prosencéfalo em MEA (2026), https://doi.org/10.1038/s42003-026-11439-7. Fonte prospectiva de medidas, sem reutilização de série temporal nesta versão.
- Link Program (2026), https://doi.org/10.3389/fnmol.2026.2031019. Proposta teórica de restrições aos mecanismos postulados por teorias de consciência; não resolve o problema de ligação ao fenômeno subjetivo.
- Revisões neuroendócrinas/circadianas, https://pmc.ncbi.nlm.nih.gov/articles/PMC10118741/, https://pmc.ncbi.nlm.nih.gov/articles/PMC11113552/; eixo HPA, https://pmc.ncbi.nlm.nih.gov/articles/PMC4568136/.
- Revisão de emissão ultrafraca de fótons, https://doi.org/10.1016/j.jphotobiol.2014.02.009. Faixa ampla descrita em sistemas biológicos, não assinatura espectral neural.
- Avaliação crítica de medição de emissão óptica extracraniana e contaminação (2026), https://doi.org/10.1021/acs.jpclett.6c01258.
- The Virtual Brain, https://pmc.ncbi.nlm.nih.gov/articles/PMC3678125/. Plataformas de conectividade cerebral empírica são referência para a expansão futura; este código não as reproduz.

## Evolução e ligação ao NEXUS/ATLAS

1. Curadoria de dados públicos de MEA, conectividade, ritmos e fotodetecção; separar idade, composição, condições, sensores, artefatos e origem. Pré-especificar métricas em unidades reais e manter dados fora da amostra; comparar a dinâmica com modelos de base e reproduzir resultados externos.
2. Substituir parâmetros sintéticos por distribuições calibradas e incerteza; adicionar populações celulares, sinapses excitatórias/inibitórias, atrasos de transmissão, glia, metabolismo, conectividade empírica e eixos neuroendócrinos adicionais (por exemplo tireoide), sem reivindicar cérebro integral.
3. Criar hipóteses prospectivas no NEXUS v0.1: E/I e entradas comuns, mecanismo neuroendócrino, emissão metabólica passiva, transferência óptica local, hipóteses latentes com previsões distintas. Registrar previsões e instrumentos antes de dados. Não converter diferenças determinísticas deste gerador em evidência independente.
4. Para consciência, distinguir medidas discriminativas de mecanismos (atividade, integração, resposta a perturbações, comportamento quando aplicável) da premissa de que tais mecanismos implicam experiência. Para interdimensionalidade e emaranhamento cósmico, exigir previsão operacional diferente das alternativas físicas ordinárias; sem isso, resultado inconclusivo.
5. RIA/Evidence Graph: apenas hipóteses e simulações explicitamente rotuladas, com versão, parâmetros e fontes; novos dados têm origem e revisão independentes. Nenhuma inferência ontológica ou promoção automática. Manter histórico, regressão e critério de ganho em validação externa.

**Rollback:** reverter o commit experimental; sem migração, alteração de API, servidor ou configuração. Backend/Render e produção permanecem inalterados.
