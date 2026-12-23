# ATLAS NEXUS — Integration v0.5.0
Data: 2026-12-23. Continuação de Organism v0.3 e Aggregate v0.4.

## Arquitetura operacional
- Um relógio discreto conecta ambiente Markoviano, sensores, cinco estimadores paralelos, organismo neural, 343 estados latentes (7 × 7 × 7 por padrão), memória episódica, ação e dois livros de conservação.
- Ambiente → observação → inferência → estímulo neural → propagação no agregado → ação → registro. A verdade do ambiente é usada pelo gerador e pelo avaliador, não entregue ao estimador, à recompensa ou ao organismo.
- As 18 populações neurais das nove regiões, glia, neuroquímica, alocação de energia, plasticidade, sistema cardiorrespiratório, pineal e estados endócrinos são reutilizados de v0.3/v0.4. São modelos fenomenológicos, não um cérebro celular completo.
- Assim como em v0.4, a taxonomia do agregado é uma organização numérica: nomenclaturas apometria e Blavatsky são metadados. Alma, espírito, níveis/dimensões e energia vital não são grandezas medidas pelo código. As pontes latente, pineal e óptica têm ganho zero por padrão; as intervenções de ganho positivo medem somente efeitos das conexões artificiais. O controle positivo injeta um sinal artificialmente informativo. Não confundir correlação injetada com biocomunicação descoberta.
- São distintos o sinal óptico produzido pelo estado redox virtual do organismo (v0.3) e o sensor óptico sintético do ambiente. O segundo sinal não constitui uma análise espectral de biofótons reais; a ligação com medições instrumentais requer dados, unidades e controles independentes.
- Ação sobre a realidade virtual: transferência de créditos materiais entre uma reserva de 100 e o estado visível. Não há criação ex nihilo; a contabilidade é separada da energia computacional neural. Unidades arbitrárias, não joules, gramas ou teletransporte físico.
- A rampa alterna contextos de tensão 0,15/0,50/0,85 no mesmo organismo em três fases. O contexto hormonal é selecionado de um perfil preexistente, em tempo acelerado, e não representa velocidade de alteração hormonal real. As séries são de 6 segundos simulados; o tempo de persistência do alvo é por tick.
- Os estimadores trabalham no mesmo fluxo de observações, de modo sequencial determinístico, mas logicamente paralelo. Não são threads nem uma modificação da arquitetura interna do ChatGPT.

## Inferência e controles
1. Sensor único, calibrado.
2. Fusão ingênua: peso igual, inclusive duplicatas.
3. Fusão adaptativa: razões de verossimilhança estimadas com 1.600 amostras rotuladas de treinamento, suavização Beta(2,2), sementes separadas do teste e deduplicação de fonte conhecida.
4. Memória temporal: usa o posterior do instante anterior como prior Markoviano. Persistência simulada conhecida 0,87; não foi estimada em dados reais.
5. Corporificado: realimenta o ganho da evidência pelo estado neural/metabólico anterior. Ablacionável pela estratégia 4. Memória episódica guarda até 32 registros de probabilidades e observações sem a verdade observada no teste.

Abstenção quando posterior fica entre 0,35 e 0,65. Custo de decisão: erro=1, acerto=0, abstenção=0,22, escolha convencional para este experimento. A arquitetura usa o estimador corporificado nas ações para fins experimentais; não é recomendação de promoção operacional.

## Benchmark sintético
16 sementes × 7 regimes: 112 execuções principais + 16 pares com pontes sintéticas ativadas = 128 execuções, 15.360 instantes integrados (13.440 no conjunto de métricas principal). Cinco estimadores compartilhando cada fluxo. Os critérios de desempenhos usam as métricas dos mesmos fluxos; não são observações independentes.

| Regime | Brier sensor | Brier ingênuo | Brier memória | Brier corporificado |
|---|---:|---:|---:|---:|
| baixa tensão | 0,0816 | 0,0944 | 0,0481 | 0,0488 |
| média tensão | 0,1650 | 0,1624 | 0,1117 | 0,1126 |
| alta tensão | 0,2331 | 0,2413 | 0,1921 | 0,1927 |
| duplicação conhecida | 0,2331 | 0,3311 | 0,2156 | 0,2164 |
| inversão desconhecida | 0,2331 | 0,3670 | 0,3173 | 0,3073 |
| injeção positiva | 0,1650 | 0,1084 | 0,0680 | 0,0695 |
| rampa | 0,1626 | 0,1692 | 0,1153 | 0,1162 |

Brier menor é melhor. No conjunto de 7 regimes, 640/640 verificações de invariantes e intervenções satisfeitas, 330/448 critérios comparativos de desempenho satisfeitos, 118 não satisfeitos. Não confundir com testes unitários. A memória reduziu Brier médio nos ambientes estáveis e na rampa, mas agravou a inversão desconhecida após calibração. O feedback corporificado não superou a memória no Brier médio da maioria dos regimes (na rampa reduziu custo médio de decisão de 0,1310 para 0,1288); portanto não promover como mecanismo comprovadamente superior. A duplicação conhecida demanda informação de proveniência. A inversão desconhecida requer detecção de mudança de distribuição e contingência.
Nenhuma validação biológica, clínica, paranormal ou cosmológica foi executada. Nenhum resultado constitui prova física de uma interpretação espiritual.

## Reprodutibilidade
```sh
python -m atlas.worlds.integration --regime ramp --output ramp.json
python -m atlas.worlds.integration --benchmark --repeats 16 --output benchmark.json
python -m unittest discover -s tests/unit -q
node --test tests/nexus/*.test.cjs
PYTHONPATH=. python scripts/generate_integration_view.py
```
O painel `apps/mobile/public/integration-lab.html` reproduz sete trajetórias arquivadas da semente 50923; não implementa a simulação Python no navegador. Arquivo completo: `integration-benchmark-v0.5.json`. Referências e trilha científica: `aggregate-sources-v0.4.json`, `aggregate-program-v0.4.md`, `organism-program-v0.3.md`, `neural-lab-v0.2.md`.

## Próximo ciclo
1. Detector de mudança de distribuição com controle de falsos alarmes, fallback e calibração fora da amostra; depois teste em dados públicos reais.
2. Comparação de topologias agregadas e escalas, incluindo controles permutados. Não presumir escala fractal universal nem superioridade de sete níveis.
3. Óptica: incorporar contagens reais, escuro instrumental, temperatura, ruído, atraso, vazamento e independência de fontes; testar alternativas de transmissão sem confundir correlação com causalidade.
4. Sensorimetria neuroendócrina e autonômica com escalas temporais/unidades calibradas e séries empíricas. Comparar modelos de memória, não apenas uma estrutura Markoviana.
5. As tradições contemplativas, organização dos corpos e taxonomias anteriores orientam perguntas e desenho de controles, não substituem medições. Canais ainda não observados permanecem candidatos isolados por padrão.
6. Só após replicação independente avaliar incorporação à política operacional ATLAS. Sem mudanças no backend, Render ou produção.
