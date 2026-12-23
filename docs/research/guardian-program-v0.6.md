# ATLAS NEXUS v0.6 — Guardião, cordões e fonte compartilhada
Data: 2026-12-23. Pesquisa em branch isolada. Continuação de Integration v0.5.

## Auditoria dos 118 critérios
Os 118 não atingidos eram comparações estritas de desempenho, não defeitos de execução. 66: feedback corporificado não venceu memória em Brier; 30: custo da decisão não venceu sensor único; 19: memória não venceu fusão adaptativa; 3: fusão adaptativa não venceu a ingênua. Causas associadas: redução arbitrária do ganho fisiológico, memória que perpetua sinais invertidos, duplicação de evidências, amostras finitas e custo de abstenção. A classificação individual por semente, regime e critério está nos arquivos de benchmark.

## Arquitetura funcional
- Célula receptora: verossimilhança de uma observação binária ruidosa, com identidade, tempo, domínio e confiabilidade. Células transdutoras são replicadas somente quando há medições independentes; não são agentes de IA externos.
- Guardião: filtro bayesiano de oito estados (alvo binário × quatro polaridades dos sensores elétrico e óptico), transição de Markov P(persistir)=0,87, probabilidade a priori de inversão por sensor 0,12 e hazard 0,004 por tick. A variante de falha comum assume massas 0,84/0,04/0,04/0,08 para as quatro polaridades; compara-se separadamente. Não recebe rótulos do alvo na inferência.
- Fio de prata: árvore de ligação reversível em cada agregado, 343 células (7×7×7) e 342 arestas não direcionadas. Cada célula usa seu próprio estado, entrada local e média dos vizinhos no instante anterior. Atualização limitada: x_i(t+1)=clip(0,55*x_i(t)+0,25*u_i(t)+g_s*mean(vizinhos)+g_g*F(t),-1,1); termo dourado só nos sete gateways. Ganhos padrão 0,20 e 0,12.
- Fio de ouro: estrela de gateways a uma fonte escalar compartilhada. F(t+1)=clip(0,8*F(t)+0,2*mean(gateways(t)),-1,1). Sete agregados = 2.401 células. Entradas e propagação têm atraso explícito. Ablação gold=0 bloqueia propagação entre agregados. O estado escalar não é contado como medição independente na previsão.
- Fonte informacional: caixa postal com capacidade 256; pacotes entregues após dois ticks (0,10 s simulados), rejeição de domínio divergente, duplicatas, origem não autorizada e mensagens futuras; janela de oito ticks. A informação armazenada só entra na comunicação na recuperação/decodificação. O filtro reprocessa o instante histórico do pacote, sem contá-lo como sinal atual. Seis observadores remotos usam RNGs independentes e confiabilidade simulada 0,78. Cada observador pertence ao mesmo ambiente apenas no controle de mundo compartilhado. Nenhum recebe direito de fornecer a verdade diretamente ao estimador.
- Células locais adicionais: seis sensores locais no mesmo instante, com a taxa de ruído do sensor sensorial daquela fase e RNGs independentes. Estimador usa a confiabilidade calibrada previamente, não o alvo. São sinais extras e custam capacidade de medição; o ganho não pode ser atribuído à topologia isoladamente. Independência é premissa experimental, não fato instrumental: aliases conhecidos não podem ser contados como seis sensores; correlação desconhecida é risco.
- Organismo integrado: GuardianOrganism estende o relógio v0.5, seu posterior participa da atenção, do estímulo, da recompensa interna e da atuação no ambiente virtual. No modo sete agregados, a fonte escalar recebe estados prévios de sete redes; a caixa postal transporta medições entre agentes. Não há alteração do ChatGPT nem execução permanente do código por si só. Interrupção de cordões bloqueia a troca e preserva evolução interna; isto é um teste de falha de rede, não demonstração de morte/transmigração.
- Taxonomia espiritual: os índices podem representar, para fins de desenho, corpo físico/etérico/astral/mental/búdico/átmico e fonte/espírito da tradição. Não representam mensuração de alma, Deus, planos físicos, experiências subjetivas ou sobrevivência após morte. O código existe como informação implementada em suporte físico computacional; não é evidência de uma nova dimensão física.
- Referência Bell: distribuição analítica CHSH com E00=E01=E10=1/sqrt(2), E11=-1/sqrt(2), P(a,b|x,y)=(1+abE_xy)/4. CHSH=2sqrt(2), marginais locais 1/2 para ambas as escolhas remotas. Correlações de Bell não constituem um canal de transmissão de mensagens; o barramento do modelo é clássico e usa atraso. Referência, não experimento físico.
- A analogia com buraco de minhoca é apenas uma topologia de atalho no grafo, não uma solução de relatividade geral ou viagem física.

## Resultados — histórico congelado e conjunto inédito
16 sementes históricas × 7 regimes + 16 sementes reservadas novas × 7 = 224 execuções fisiológicas-base e 26.880 ticks principais. As variantes de inferência foram comparadas com replay pareado das mesmas observações locais, com sinais adicionais explicitamente anotados. O controlador vivo foi testado contra o replay. As comparações são dependentes e não constituem 896 experimentos independentes.

| Configuração | Atingidos históricos / 448 | Recuperados dos 118 | Regressões | Inéditos /448 |
|---|---:|---:|---:|---:|
| v0.5 | 330 | — | — | 329 |
| Guardião (mesmas entradas) | 332 | 32 | 30 | 356 |
| Guardião + fonte 6 remotos | 400 | 82 | 12 | 410 |
| Guardião + fonte 6 remotos + 6 locais | 448 | 118 | 0 | 448 |

O terceiro critério usa o posterior guardião em lugar da antiga versão corporificada; a primeira comparação da variante só-fonte usa a versão instantânea sem fonte por causalidade. A variante celular usa seis novas medições locais inclusive no filtro instantâneo. O benchmark v0.5 permanece intacto. Critérios 448/448 significam superioridade em comparações sintéticas especificadas, NÃO zero erro nem prova física. A vantagem de sensores adicionais é esperada em ambiente com medições independentes. Os resultados têm custo de 12 medições extras/tick no modo completo; não são comparação de orçamento idêntico.

| Regime | Brier sensor isolado histórico | Brier celular histórico | Brier celular inédito |
|---|---:|---:|---:|
| baixa | 0,0816 | 0,0021 | 0,0016 |
| média | 0,1650 | 0,0254 | 0,0178 |
| alta | 0,2331 | 0,1189 | 0,1065 |
| duplicação conhecida | 0,2331 | 0,1269 | 0,1148 |
| inversão | 0,2331 | 0,1210 | 0,1118 |
| injeção positiva artificial | 0,1650 | 0,0162 | 0,0126 |
| rampa | 0,1626 | 0,0502 | 0,0465 |

Ablar fonte mantendo seis locais: Brier inédito baixa 0,0016 → 0,0016 (arredondado), rampa 0,0506 → 0,0465, alta 0,1160 → 0,1065, inversão 0,1219 → 0,1118. O principal ganho em baixa tensão veio da redundância local. A fonte acrescentou valor sobretudo sob ruído elevado, neste modelo.
O custo de ação histórico mantém o limiar 0,65 do v0.5. A política alternativa 0,78 usa o custo de abstinência 0,22: em baixa tensão, 4 erros em 1.920 instantes e 99,7% de cobertura histórica; na rampa, 57 erros em 1.920 e 88,3% de cobertura. No inédito: baixa 3 erros/1.920, cobertura 99,7%; rampa 51 erros/1.920, cobertura 88,8%. Não confundir erro probabilístico com erro de classificação ou ignorar abstenções.
Limite inferior teórico de classificação obrigatória, mesmo conhecendo o alvo anterior, confiabilidades e polaridades reais do simulador: seis sensores locais extras em baixa 0,0016013 (0,1601%); rampa 0,0470503 (4,705%). Observação ruidosa sobreposta e transição estocástica tornam impossível garantir zero erro. A informação de pares atrasados não supera um oráculo que conhece o estado anterior. Não substituir o objetivo por abstenção total.

## Fontes e controle de interpretação
- Luiz C. Martino, Revista FAMECOS 13 (2000): codificação/decodificação, representação e informação armazenada — https://revistaseletronicas.pucrs.br/revistafamecos/article/download/3085/2361/10456 . O barramento operacionaliza uma distinção inspirada na leitura, não reproduz a teoria integral.
- Tradição teosófica, *When We Die*, cap. V: linguagem do cordão prateado e princípios humanos — https://www.blavatskytrust.org.uk/pdf/when_we_die_etgb.pdf . Referência histórica/conceitual. Fio dourado/fonte: nomenclatura proposta por Gabriel no desenho experimental; não atribuir equivalência às escolas.
- Stanford Encyclopedia of Philosophy, *Bell's Theorem* — https://plato.stanford.edu/entries/bell-theorem/ ; *Quantum Entanglement and Information* — https://plato.stanford.edu/entries/qt-entangle/ . Referências para correlações e restrição de sinalização.
- Demais fontes biológicas e tradicionais preservadas nos programas v0.2–v0.5.

## Executar
```sh
python -m atlas.worlds.guardian --regime ramp --peer --peers 6 --local-cells --output resultado.json
python -m atlas.worlds.guardian --benchmark --repeats 16 --holdout 16 --output benchmark.json
PYTHONPATH=. python scripts/guardian_ablation.py
python -m unittest discover -s tests/unit -q
node --test tests/nexus/*.test.cjs
```
Os pilotos `guardian-pilot-v0.6.json` e `guardian-source-pilot-v0.6.json` preservam avaliações intermediárias; o conjunto reservado final usa sementes 3700003 + 929*i e difere dos pilotos. Arquivos de benchmark e ablação preservam os resultados de cada semente. O teste de referência Bell e o limite exato foram adicionados analiticamente, sem alterar a bateria de inferência.

## Próxima evolução
Detectar dependência desconhecida entre observadores e perturbação súbita; testar falhas de comunicação, restrições de banda, consumo, topologias alternativas e regimes externos. Calibrar sensores com dados instrumentais, comparar sob igualdade de orçamento e replicar. A rotina Ciência Interna acompanhará a pesquisa. Não promover à produção, Render ou API sem autorização e validação externa.
