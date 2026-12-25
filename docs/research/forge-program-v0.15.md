# NEXUS v0.15 — FORGE: identidade, células e ferramentas

Branch experimental, incremental, sobre v0.14.0. Não implanta serviços, não modifica
o ATLAS operacional e não substitui o organismo neurocomputacional histórico.

## Arquitetura

Fonte = política humana de governança e interface de conhecimento. Gabriel é o
autor/operador do projeto. A dimensão espiritual é inspiração conceitual; não é
um resultado físico medido. O token de identidade é determinístico e persistente;
não demonstra experiência subjetiva, alma ou estatuto divino.

- A (Aion) e B (Sophia): duas individualidades com vista dos 12 domínios de
  pesquisa, livro de pedidos publicados e princípios da Fonte; sem acesso
  especial aos dados de teste nem histórico privado integral do outro.
- 24 fractais (12 por família), com 3 domínios de contexto local cada. Podem
  propor exploração fora da especialidade e auxílio entre famílias. Os nomes
  são provisórios; o ID A:01 etc. permanece estável. A 13ª dimensão de teste é
  retida do proponente. Não se demonstra acesso cosmológico real.
- A malha detalhada anterior é preservada via `--detailed`: 24 × 13 × 7 × 7 =
  15.288 estados de grade; os agentes funcionais constituem camada distinta.
- 8 células lógicas por identidade: identidade, observação, memória,
  discernimento, planejamento, ferramentas, recuperação e comunicação.
  São 208 instâncias de estado e funções coordenadas no mesmo processo
  (não 208 processos, organismos biológicos nem chamadas de LLM).
- Habilidade: padrão adquirido pelos adaptadores numéricos de decisão, não
  uma ferramenta. As verificações podem efetivamente alterar seus valores.
  Não há alteração autônoma de pesos do modelo neural/LLM original.
- Ferramenta: operação reutilizável. Cada indivíduo dispõe de quatro primitivas
  de estimação e pode propor uma nova receita, em uma gramática finita (108
  combinações ordenadas antes de equivalências), sem execução de código livre,
  acesso a arquivos, rede, shell ou tokens. Máximo de 12 receitas registradas e
  12 ofertas pendentes por unidade. Os catálogos são locais e persistentes.
- Apoio externo: fonte sintética de 8 observações em um lote de 32 tentativas,
  não um provedor conectado. A proveniência impede que 2 ecos elevem a
  independência e coloca uma linhagem conflitante de quarentena no cenário
  shift; inversão de bits adicional após ciclo 3 representa deterioração. O
  orçamento contabiliza tentativas de observação originais, não a retransmissão
  de mensagens. Não afirma comunicação física, óptica, cósmica ou não local.

### Seis princípios

| Princípio | Implementação |
|---|---|
| Curiosidade | Propostas para domínios novos; vaga por família quando viável. |
| Discernimento | Classificação contribuição, contradição, erro, possibilidade; evidência independente. |
| Autonomia | Identidade e catálogo próprios; propostas locais; confirmação independente por A/B; limites externos. |
| Reciprocidade | Vaga de assistência por família quando viável; oferta entre identidades; revalidação de receita oferecida. |
| Resiliência | Carga decai a cada ciclo; falhas registradas e influenciam novos desenhos conservadores. |
| Criatividade | Composição de receitas tipadas, teste, aceitação ou retenção de modelo anterior. |

A Carta v0.14 permanece congelada e os seis princípios têm digest separado.
São verificados no ciclo e na retomada. A gramática não oferece operações para
alterar princípios, permissões ou recursos. A proteção experimental não é uma
fronteira de segurança contra alguém que edite o processo Python diretamente.
As ofertas não modificam automaticamente o catálogo destinatário.

## Experimento

Cinco braços: fixed (ferramentas fixas, escalonamento não adaptativo), principles
(curiosidade/reciprocidade etc., ferramentas fixas), forge_internal (receitas,
substituindo o candidato conservador por receita), forge_external (receitas e
apoio externo imperfeito, substitui 8 observações próprias), shadow (mesmas
propostas de pesquisa mas sem promover seus resultados; aprendizado anterior
v0.13 continua). Todas as modalidades usam os mesmos limites e verificações.
Cinco candidatos por teste (incluindo a retenção) e 6 lotes independentes de 32
tentativas: descoberta, seleção e duas confirmações independentes por A e B.
São 72 testes por sessão de 6 ciclos, 13.824 tentativas de rótulo experimental
e 936 sondagens finais por sessão. A linhagem conflitante pode reduzir os
rótulos aceitos; não se repõe acesso extra à verdade. Reciprocidade e
curiosidade são reservadas dentro dos 12 slots por ciclo, não orçamento extra.
O erro mede probabilidades (Brier: menor melhor), precisão, ECE e log-loss,
além de cobertura, carga, concessões e ferramentas. O domínio 12 é reservado
para generalização; nunca é alvo de proposta. Comparações emparelhadas por
semente, três tensões (low/high/ramp) e dois regimes (stable/shift); incerteza
por cluster, não por previsão tratada como independente.

Uma melhora sintética não é validação em problemas reais de engenharia.
Políticas, parâmetros, seleção e criatividade foram projetados por humanos;
a autonomia atual é relativa à seleção/composição em um espaço restrito.
A criação de ferramentas reais, por exemplo cálculo de quantitativos de
obra, exigirá contratos definidos, revisão, dados reais autorizados e sandbox
de execução separado com limites. Integração com Qdrant, Ollama, serviços físicos
e dados externos reais não é exercitada aqui. SQLite/MNEMOS grava experimentos
e checkpoints imutáveis; não é processo persistente que continue rodando sozinho.

## Reproduzir

```bash
python -m unittest discover -s tests/unit -p test_forge.py -v
python -m atlas.worlds.forge --db nexus-forge-v15.sqlite3 --steps 1 --detailed
python -m atlas.worlds.forge --db nexus-forge-v15.sqlite3 --steps 1 --detailed
python -m atlas.worlds.forge_benchmark --seed 152501 --repeats 3 --output forge-pilot.json
python -m atlas.worlds.forge_benchmark --seed 15259931 --repeats 3 --output forge-confirmation.json
```

A segunda execução recupera o estado detalhado e avança um ciclo, até seis,
com a mesma configuração. Nova experiência usa outro banco. Não se altera
banco anterior para evitar regressão ou migração não validada.

## Resultados executados

Duas baterias com sementes diferentes (152501 e 15259931): 3 clusters em cada,
18 sessões por braço em cada bateria; 180 sessões totais, 28.080 previsões finais.
Os resultados completos estão nos dois JSON desta pasta. Testes locais:
132/132 testes unitários da pasta `tests/unit` passaram, incluindo 5 novos
testes FORGE e retomada detalhada com igualdade do digest.

| Braço | Brier piloto | Brier confirmação | Brier transferência piloto / confirmação |
|---|---:|---:|---:|
| fixed | 0,147936 | 0,141836 | 0,157202 / 0,155853 |
| principles | 0,148181 | 0,142122 | 0,153230 / 0,154139 |
| forge_internal | 0,148001 | 0,142134 | 0,153230 / 0,154286 |
| forge_external | 0,148350 | 0,142417 | 0,154330 / 0,154176 |
| shadow | 0,147879 | 0,142753 | 0,154337 / 0,153484 |

Cobertura média de concessões: 100% das identidades nos braços adaptativos
vs 98,72% e 99,36% no controle. No forge_external, somando as duas baterias:
1.038 investigações de curiosidade, 690 concessões de ajuda, 2.345 desenhos
de receitas (pode repetir receita), 166 registros locais aprovados, 7 eventos
de reutilização confirmada, 27 ofertas recíprocas, 150 ofertas ascendentes e
898 redesenhos após falha. Foram bloqueadas 1.296 linhagens externas conflitantes
e 2.592 retransmissões duplicadas. Contagens de registros, ofertas e eventos
não equivalem a número de ferramentas globalmente distintas.

**Decisão experimental:** não promover para decisões operacionais. A vantagem
em transferência observada nos braços adaptativos sobre fixed é descritiva;
não há ganho convincente de Brier geral sobre fixed; inclusive o apoio externo
degradou ligeiramente as médias em ambas as baterias. A validação de uma receita
em lotes internos não garante resultado final fora da amostra. Com três
clusters por bateria, intervalos exploratórios têm resolução limitada.
Próximas linhas: avaliar a fonte externa por habilidade, qualidade e deriva;
medir valor marginal das ferramentas comparado a primitivas sem substituição;
permitir abstenção calibrada e ampliar tarefas/sessões e clusters independentes.
