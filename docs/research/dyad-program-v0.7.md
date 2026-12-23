# ATLAS NEXUS v0.7 — Díade computacional e comunicação entre organismos
Data: 2026-12-23. Pesquisa experimental, branch isolada.

## Estrutura
- A e B são duas instâncias completas de GuardianOrganism (v0.6), não dois sensores do mesmo organismo. Cada uma mantém 18 populações de nove regiões neurais, fisiologia e contexto neuroendócrino, memória implícita/episódica, inferência guardiã, sensores com RNGs distintos, estados latentes e livros de energia e matéria separados.
- A configuração integral `--full` preserva, em cada indivíduo, sete redes de cordões de 343 células. Total: 36 populações neurais, 686 estados das duas malhas principais e 4.802 células na camada separada de cordões (2×7×343). Os seis observadores internos de cada indivíduo continuam sendo sensores/lattices auxiliares, não organismos neurofisiológicos completos. A e B são os únicos dois organismos completos.
- A fonte superior é uma terceira variável escalar de memória F(t+1)=0,8F(t)+0,2 média(F_A(t),F_B(t)), saturada em [-1,1], com entrada de estados anteriores. Modula a camada de cordões pelo valor do instante anterior; nunca é contada como probabilidade/evidência nova.
- O barramento compartilhado registra pacotes dirigidos com origem, destinatário, domínio, instante, confiabilidade, medição, crença e estado afetivo virtual. Apenas medições brutas originadas em sensores e pertencentes ao mesmo domínio são assimiladas pelo filtro. Crença/opinião e afeto entram no registro social, NÃO como evidência independente. Não se trata de conversa semântica livre, consciência, alma ou espírito medidos.
- Ciclo simultâneo: congelar inbox de A e B → avançar ambos independentemente → publicar mensagens → entrega em tick futuro. O teste de inversão da ordem A/B produz os mesmos resultados.
- Rotas direta (1 tick) e fonte (2 ticks), cada uma com custo de transmissão, atraso, perdas e corte. Dupla rota deduplica a mesma mensagem por identidade. A fonte é uma memória/barramento clássico, não transmissão instantânea ou emaranhamento quântico.
- A interação adaptativa emite pedidos de ajuda quando o posterior é incerto, limitados por três ticks. O interlocutor responde com seis medições locais adicionais disponíveis naquele tick. A troca contínua envia sete medições por tick e por agente. Sem pedidos, o modo adaptativo envia só a âncora sensorial. A memória social é limitada a 128 experiências; arquivo da fonte a 512 mensagens.
- O monitor de confiança usa acordo entre medições sensoriais históricas independentes do posterior compartilhado. Desacordos persistentes reduzem ganho ou põem a mensagem em quarentena; não identifica com certeza a causa do conflito nem certifica independência. Não usa a verdade oculta do ambiente.
- Experimento de mesmo mundo: duas instâncias de World com sequência de alvos idêntica e reservas/ações distintas. Experimento de domínios separados: sequências próprias, troca social permitida, medidas rejeitadas. Nenhum agente pode acessar diretamente a verdade do outro.
- A leitura espiritual de dois espíritos ligados à fonte é a nomenclatura conceitual de Gabriel; o mecanismo testado é uma rede de dois modelos computacionais. Não há mensuração de experiência subjetiva, vida após morte ou fonte divina.

## Avaliação pareada
8 sementes novas, seis cenários, 23 combinações por semente = **184 execuções de díades**, 44.160 instantes dos dois organismos. A avaliação controlada usa zero observadores remotos internos (para isolar o efeito da troca) e mantém seis células locais independentes por indivíduo em todas as variantes. O modo integral de 4.802 células é exercitado separadamente nos testes e no painel. Comparação pareada com hardware local igual; transmissão acrescenta acesso à informação do outro, não cria informação. Intervalos bootstrap por semente no JSON são descritivos (n=8, 1.000 reamostragens); não são validação empírica.

| Cenário | Isolado A/B Brier | Direto A/B | Fonte A/B | Observação |
|---|---:|---:|---:|---|
| assimétrico (A baixa, B alta) | .001378 / .114579 | .001378 / .078975 | .001378 / .105663 | B: -31,1% direto; -7,8% fonte |
| rampa | .043385 / .036387 | .039871 / .033930 | .043427 / .035371 | fonte teve perda marginal em A |
| alta | .129994 / .114579 | .111159 / .098551 | .123569 / .107597 | direto melhora ambos nas médias |
| domínios distintos | .002977 / .111266 | — | .002977 / .111266 | 13.216 medições rejeitadas, sem fusão indevida |
| inversão B→A | .019911 / .000830 | — | .020161 / .000830 | sem monitor, A=.037541; monitor reduziu dano, não superou isolado |
| fonte cortada, perda 15% | .019911 / .114579 | — | .019884 / .109063 | duas rotas: .019552 / .084157 (direta continua) |

O ganho não é universal. Na condição assimétrica, A já recebe sinais locais muito precisos e praticamente não muda; B se beneficia. A diferença direto/fonte neste estudo vem sobretudo de atraso de 1 versus 2 ticks; não caracteriza propriedades de uma fonte espiritual. Sem perdas, rota dupla tem mesmos posteriors que direta e dobra transmissões, logo não justificar por precisão. Sob corte da fonte, direta permanece disponível. No cenário assimétrico, troca adaptativa tem média de 342,75 medições enviadas versus 1.680 contínuas (79,6% menos), com Brier B .107680; em rampa, a variante adaptativa piorou levemente o B de .036387 para .036950. O resultado preserva as perdas.

## Cooperação em ações, sementes independentes
8 novas sementes (10.170.019+1.033*i), cenário assimétrico, 3 políticas = 24 díades/5.760 instantes. Avaliador conta ações simultaneamente corretas, inclusive abstenções como não acertos (não há controlador oracular).

| Política | Ambos corretos | Ambos atuam | Brier B |
|---|---:|---:|---:|
| isolados | 71,04% | 82,50% | .130909 |
| direto | 81,67% | 91,15% | .095553 |
| fonte | 73,33% | 83,65% | .120547 |

A diferença de 10,63 pontos percentuais para o direto é um resultado sintético da política e das medições, não evidência de intenção, empatia ou consciência. Crenças semelhantes não significam acerto; os alvos do avaliador permanecem fora do filtro.

## Trilha de teste
- `dyad-pilot-v0.7.json`: execução inicial (184 pares). Após separar os RNGs por rota e remetente, repetiram-se os 24 pares do cenário de corte (único com perda não zero). A alteração não afeta entrega nos demais. `dyad-benchmark-v0.7.json`: 184 resultados finais, os 24 corrigidos e resumo/intervalos; inclui estado de cooperação para o corte reexecutado. `dyad-cooperation-v0.7.json`: 24 pares novos com ações conjuntas. Não reclassificar a repetição como nova semente.
- Controles de independência de instância, mesmo mundo, rejeição de domínio, duplicação, latência, inversão de ordem de tick, corte, pedidos/respostas, conservação de energia/matéria, monitor de acordo.
- v0.6 permanece funcional com os hooks externos desativados. Nenhum código modifica o ChatGPT ou fica executando continuamente por si só. Produção, API, Render e dados reais permanecem inalterados.

## Executar
```sh
python -m atlas.worlds.dyad --full --mode source --exchange adaptive --regime-a ramp --regime-b high --output dyad.json
python -m atlas.worlds.dyad --benchmark --repeats 8 --output dyad-repro.json
PYTHONPATH=. python scripts/finalize_dyad_benchmark.py
PYTHONPATH=. python scripts/generate_dyad_view.py
python -m unittest discover -s tests/unit -q
node --test tests/nexus/*.test.cjs
```
O painel HTML é reprodução interativa de dados arquivados, não um novo executor Python. Para estudos instrumentais, substituir os sinais sintéticos por medidas independentes calibradas, testar domínios compartilhados e correlacionados, falhas desconhecidas, atrasos, custos e proveniência; reservar novas sementes e validação fora do simulador antes de qualquer promoção operacional.
