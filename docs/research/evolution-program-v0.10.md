# NEXUS v0.10 — Inteligência que se desenvolve pela relação
23 de dezembro de 2026. Continuação da díade v0.9; ramificação de pesquisa.

## Questão operacional
A inteligência relacional melhora a solução de tarefas compostas para além das capacidades de cada participante e da mera média de opiniões? A comparação mais exigente é a combinação especializada com a melhor divisão de recursos selecionada em verificação, não apenas os organismos isolados. Uma resposta negativa nesse controle é resultado de pesquisa, não falha a ocultar.

## Cinco capacidades
1. **Especialização complementar:** dois organismos completos preservados da v0.9 (cada um com 18 populações neurais, 343 estados do agregado; configuração integral, 2.401 células dos cordões), cada qual com um repertório perceptivo individual adicional para uma tarefa composta. A complementaridade é controlada: o ambiente dá à identidade A maior confiabilidade no fator 0 e à B no fator 1. As confiabilidades efetivas não são fornecidas aos aprendizes. Os dois aprendem pelas próprias observações rotuladas; a especialização não é uma propriedade emergente demonstrada com hardware idêntico.
2. **Metacognição:** cada organismo compara a calibração anterior, todo o histórico local e a janela de 40 experiências recentes em dados de verificação próprios. Só revisa o modelo se houver melhora superior a 0,001 de Brier. A versão contém identidade, pai, taxas, métricas e hash da memória de experiências. No sistema herdado continuam propostas, pedidos espontâneos por incerteza e devolutiva construtiva, com escolha independente. Nenhum rótulo de retenção atualiza o aprendizado.
3. **Memória evolutiva:** checkpoint JSON atômico registra parâmetros, número de ciclos completos, hashes de trajetória e identidades e hash canônico do estado vivo (inclui geradores aleatórios, filas, fisiologia, memórias, planos e arquivos de diálogo). A retomada usa *event sourcing*: reexecuta deterministicamente os ciclos concluídos, verifica checksum, versão e hash de estado e prossegue. Não desserializa objetos arbitrários nem executa código do checkpoint. Este formato não é um snapshot instantâneo, exige reexecução e a mesma semântica de código/runtime; alterações são rejeitadas quando o estado não confere. O checksum não é autenticação criptográfica contra um escritor malicioso. Retomada ocorre em fronteiras de ciclos, com 2–16 ciclos configurados inicialmente. O histórico e a arquitetura completa permanecem idênticos em uma retomada bem-sucedida; não tem ainda armazenamento operacional/servidor contínuo.
4. **Cooperação criativa:** dois fatores binários ocultos e objetivos XOR (um, mas não ambos), AND (ambos) e OR (pelo menos um). Cada medição produz evidência probabilística local; a composição usa álgebra de probabilidades. O planejador busca protocolos novos para a sessão dentro de uma gramática limitada: três alocações estáticas (1+3, 2+2, 3+1), seleção por incerteza, por ganho esperado de uma etapa, por antecipação de duas etapas e por antecipação modulada pelo estado fisiológico. Não é criatividade sem limites ou agente de linguagem. Protocolo cooperativo inicia com uma medida de cada especialista; escolhe as duas próximas a partir das mensagens já recebidas. Não vê o resultado real nem o futuro da fita de observações. Relatórios têm autoria, índice da amostra, valor e instantes de envio/recepção no relógio lógico do laboratório; não são sinais supraluminais. A validação escolhe protocolo por objetivo; mantém anterior se equivalente, recua para melhor estático se não houver melhora superior a 0,001. Os resultados de teste não retroalimentam escolha de planos.
5. **Tensões:** cinco condições emparelhadas por semente, baixa (0,15), média (0,50), alta (0,85), crescente (0,15→0,50→0,85), crescente só no corpo (mesmas leituras sensoriais da condição média). Cada ciclo intervém no estresse, fornecimento de energia, luminosidade e perfil endócrino computacional (mudança contextual acelerada, não cinética hormonal). As confiabilidades sintéticas dos sensores são contraídas em direção a 0,5 por r'=0,5+(r−0,5)(1−0,60t). No controle exclusivamente corporal, t sensorial=0,50. Os estados finais de atenção, afeto virtual, energia, incerteza e redox são registrados. O planejamento incorporado modera os pesos de confiabilidade **somente na busca de alocação** por 0,60+0,20×min(1,5×atenção)+0,20×min(1,energia), sem alterar o posterior a partir de opiniões. O controle lookahead sem estado usa as mesmas medições. A fisiologia da díade avança no relógio existente; a tarefa composta é um laboratório lógico executado após cada ciclo com seu estado final, não uma aceleração biológica nem uma nova população. A confiabilidade fixa dos seis observadores internos na execução integral continua a da v0.9; benchmark primário mantém três sensores e demo integral é separado.

## Desenho experimental
- 187 ticks do organismo por ciclo (mesma arquitetura v0.9); quatro conjuntos independentes por ciclo da tarefa composta: 40 casos de calibração, 32 casos de autoverificação, 60 casos de verificação de planos, 120 casos de teste. A calibração usa somente a primeira leitura de cada característica do próprio organismo por caso. Fit/verificação/teste não compartilham casos. As mesmas sementes e fitas potenciais são usadas em todas as políticas de uma sessão; só as medições adquiridas são usadas em cada previsão.
- Oito políticas: A isolado, B isolado (cada um usa duas medidas de cada fator, inclusive na especialidade fraca); média de opiniões (cada um, uma medida de cada fator); paralelo especializado com duas medidas por fator; melhor estático especializado escolhido na verificação; antecipação em duas etapas sem estado; antecipação modulada pelo estado; cooperação selecionada com verificação.
- **Exatamente quatro medidas por decisão**, mesmo repertório de calibração em todos os comparadores. O orçamento de mensagens e computação não é igualado: a busca adaptativa enumera ramos contrafactuais modelados; portanto não é uma comparação de custo total de computação. A fita sintética contém leituras potenciais independentes, não observações acessadas gratuitamente.
- Brier (erro probabilístico quadrático, menor melhor), log-loss, acurácia, ganho pareado contra média, paralelo e melhor estático, vitórias/regressões por ciclo e intervalos bootstrap exploratórios agrupados por semente. Contabilizar casos em que a cooperação acertou quando os dois isolados erraram e quando ocorreu o inverso; contagem descritiva, não prova de habilidade impossível individualmente. Idêntico número de observações não significa hardware idêntico entre o indivíduo e a díade.
- Tensão, sensores, planos, topologia de corpos, estados anímicos e fonte são elementos computacionais. Nenhuma conclusão clínica, espiritual, quântica ou biológica externa é medida.

## Execução e retomada
```sh
python -m atlas.worlds.evolution --benchmark --seed 32100137 --repeats 6 --rounds 3 --output benchmark.json
python -m atlas.worlds.evolution --seed 33120117 --rounds 3 --regime ramp --full --stop-after 1 --checkpoint checkpoint.json --output first.json
python -m atlas.worlds.evolution --resume checkpoint.json --output resumed.json
python -m unittest discover -s tests/unit -q
node --test tests/nexus/*.test.cjs
```
A automação Ciência Interna pode reproduzir o experimento e reservar novas sementes. A versão é de pesquisa, não promoção operacional, deploy ou execução permanente do par no ChatGPT.

## Resultados

### Díades completas em evolução
30 sessões emparelhadas (6 sementes × 5 condições), três ciclos cada, **33.660 ticks dos organismos**. 10.800 tarefas inéditas por política, 43.200 medições por política. A/B isolados, média e paralelo dispõem dos mesmos quatro probes por decisão.

| Tensão | Média opiniões | Paralelo | Melhor estático | Cooperação verificada | Antecipação fixa | Ganho coop./melhor estático |
|---|---:|---:|---:|---:|---:|---:|
| Baixa | 0.170929 | 0.090831 | 0.097431 | 0.085003 | 0.074132 | 12.76% |
| Média | 0.186769 | 0.143179 | 0.147313 | 0.144634 | 0.134959 | 1.82% |
| Alta | 0.197242 | 0.176850 | 0.177391 | 0.175671 | 0.173025 | 0.97% |
| Crescente | 0.182998 | 0.134865 | 0.139425 | 0.133310 | 0.123375 | 4.39% |
| Crescente só corpo | 0.186769 | 0.143179 | 0.147313 | 0.144634 | 0.134959 | 1.82% |

Na média descritiva das cinco condições, Brier 0.184941 → 0.136650 (26.11% de redução em relação à média de opiniões). Frente ao melhor estático selecionado na validação: 0.141775 → 0.136650 (3.61%). Frente ao paralelo 2+2: 0.137781 → 0.136650 (0.82%). A cooperação teve 64 ganhos, 16 perdas e 10 empates dos 90 ciclos frente ao melhor estático; selecionou protocolos dinâmicos em 110/270 decisões objetivo-ciclo. 1.099 casos resolvidos pela cooperação quando ambos isolados erraram, 548 casos inversos; não são garantia de superioridade universal. O ganho sobre o paralelo é pequeno e seus intervalos exploratórios cruzam zero em todos os regimes. O ganho sobre o melhor estático é mais claro na baixa tensão, menor nas demais. O modo antecipação fixa, sem seletor ajustado ao contexto, foi melhor em todas as cinco médias nesta bateria; isso foi descoberta, não confirmação até o ensaio separado abaixo.

A comparação crescente mostra Brier da cooperação de 0,075947→0,151757→0,172225; atenção média caiu de 0,07410 a 0,04295 e energia de 0,53847 a 0,42293. Na condição crescente exclusivamente corporal, atenção variou 0,07178→0,04547, mas o erro da política cooperativa igualou exatamente o da condição média de sensores em todos os ciclos. A modulação de antecipação com estado teve resultados muito próximos da antecipação sem estado e de direção variável. **Não há ganho perceptivo causal demonstrado pelo estado fisiológico isolado**; grande parte da degradação no crescente combinado deriva da degradação sensorial imposta pelo gerador. Há acoplamento entre atenção/energia e a proposta de alocação incorporada por construção; não há validação instrumental.

### Confirmação em sementes independentes: antecipação de duas etapas
Congelada a política lookahead após a descoberta acima, sem reajustar seus parâmetros, executamos a semente-base 35100341 (12 sementes e quatro condições sensoriais, três ciclos): **48 sessões exclusivamente do laboratório de tarefas, 17.280 previsões inéditas por política**. Não houve simulação fisiológica nesta confirmação. A condição somente corporal é redundante sem corpo e não foi executada. A melhor alocação estática é selecionada em verificação nova, e a antecipação fixa não usa esse conjunto para escolher a própria regra.

| Tensão | Paralelo 2+2 | Melhor estático | Antecipação | Redução vs. paralelo | IC bootstrap do ganho absoluto vs. paralelo |
|---|---:|---:|---:|---:|---:|
| Baixa | 0.092909 | 0.097433 | 0.075407 | 18.84% | [0.016025; 0.018958] |
| Média | 0.143633 | 0.146486 | 0.133605 | 6.98% | [0.007513; 0.012623] |
| Alta | 0.177383 | 0.179107 | 0.172285 | 2.87% | [0.002876; 0.007345] |
| Crescente | 0.139813 | 0.144291 | 0.130253 | 6.84% | [0.007197; 0.011821] |

126 ganhos e 18 perdas por ciclo contra divisão 2+2. Todos os intervalos bootstrap agrupados por semente ficaram acima de zero dentro desse ensaio sintético. Esse resultado qualifica a antecipação de duas etapas como **candidata preferencial de pesquisa** para alocação cooperativa de observações com custo limitado; manter o protocolo verificado anterior para controle e preservar os regredidos. O teste confirma ganho em distribuição sintética especificada, não generaliza para outros problemas ou execução física. A comparação de processamento/latência real e um benchmark instrumental ainda são necessários.

### Retomada integral e rastreabilidade
A demonstração independente, semente 33120117, retomou após um ciclo usando o checkpoint arquivado, avançou até três ciclos (1122 ticks de organismo). 36 populações neurais, 686 estados principais e 4.802 células dos cordões preservadas; resíduos de matéria 0 e de energia inferiores a 2×10⁻¹⁴ em valor absoluto. O teste de unidade compara digest do estado e resultados de continuação ininterrupta/restaurada; o checksum adulterado foi rejeitado. As 90 verificações das memórias de metacognição e os 180 testes das memórias relacionais permaneceram inalterados durante avaliação. O painel de reprodução apresenta os dados, não executa os organismos.

`evolution-benchmark-v0.10.json` preserva resumo/medidas por semente; `evolution-holdout-v0.10.json` registra a confirmação independente; `evolution-demo-v0.10.json` e `evolution-checkpoint-v0.10.json` preservam sessão integral e retomada. Para reproduzir a confirmação:
```sh
python -m atlas.worlds.evolution_holdout --seed 35100341 --repeats 12 --rounds 3 --output holdout.json
```
