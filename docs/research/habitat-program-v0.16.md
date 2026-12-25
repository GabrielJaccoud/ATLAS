# NEXUS v0.16 — HABITAT
## Inteligência tecnológica evolutiva e ecossistema de relações externas

ATLAS Technology Lab — 25/12/2026. Continuação experimental de FORGE v0.15,
sem substituir componentes anteriores, nem implantar em produção.

### Organização

- As 26 identidades computacionais (Aion, Sophia e 24 fractais) mantêm os
  identificadores estáveis da v0.15. Suas 208 células funcionais, agregado
  dimensional e experiências históricas continuam no FORGE e nas versões
  anteriores. HABITAT é uma camada irmã para experimentos de problemas
  físicos simplificados: não executa toda a malha neurocomputacional durante
  cada teste. Um banco FORGE existente pode ser usado explicitamente; o
  HABITAT verifica o digest, referencia a identidade e a quantidade de
  ferramentas, sem alterar o checkpoint antigo. As receitas matemáticas
  anteriores não são convertidas automaticamente em funções deste laboratório.
- Um ambiente oferece oito domínios normalizados: gravidade, eletricidade,
  elasticidade, térmica, óptica, magnetismo, energia cinética e ondas. São
  problemas de previsão inspirados por leis físicas idealizadas, não um
  motor espacial completo, organismo biológico ou representação de todas as
  interações da natureza. O simulador conhece a função-alvo; os aprendizes
  recebem apenas amostras.
- Recursos por ciclo: 26 unidades em baixa tensão, 20 em alta e 26→20 em
  tensão crescente. Uma unidade concede um estudo. Estoque limitado,
  balanço auditado, distribuição por menor número anterior de concessões;
  cada execução autorizada avança até 24 ciclos e pode ser retomada.
  A unidade não representa joules nem mede consumo elétrico real.
- Provedores externos simulados (observatório e arquivo) substituem quatro
  tentativas de observação próprias em cada estudo da modalidade ecosystem.
  Duas medidas concordantes em locais pareados avaliam a fonte; a deriva,
  duplicação e contradição são modeladas. Rejeições não liberam observações
  extras. Se a qualidade histórica for insuficiente, usa-se exclusivamente
  observação própria. O recurso externo não altera a Carta da Fonte.
- A interface Python é isolada do recebimento de documentos. O MNEMOS
  mantém SQLite como referência autoritativa e a infraestrutura anterior
  de Qdrant/Ollama local opcional. Nenhuma chamada a serviços externos está
  habilitada pela experiência. Dados reais têm de ser coletados e autorizados.

### Seis capacidades

| Capacidade | Implementação |
|---|---|
| Metacriatividade | Gramática finita de 45 estruturas de uma ou duas bases; quatro candidatos ajustados por estudo; ranking pelo histórico de validação e mutação da estrutura anterior. |
| Autodescoberta funcional | Mapa de erro, visitas, antiguidade e incerteza heurística por indivíduo e domínio; escolha de lacunas, exploração protegida. |
| Especialização emergente | Modelos e histórico próprios; preferências iniciais brandas, atualização individual, sem atribuir desempenho igual a todos. |
| Ecologia computacional | Orçamento comum, regulação de carga, relações calibradas com provedores, aceitação seletiva de medidas; recursos não replicados nos agentes. |
| Memória evolutiva | Checkpoints SQLite imutáveis com digest; modelos, falhas, ranking, confiança de fontes, fila e histórico. |
| Cocriação tecnológica | Ofertas inter-famílias de estruturas de ferramentas já aceitas, ajuste local independente e confirmação em novos dados; registro de candidato técnico para ATLAS, não aplicação operacional. |

O sinal de desenvolvimento de cada identidade é uma variável computacional
limitada de 0 a 1, atualizada por novidade, progresso validado, colaboração
e recuperação de carga. Não equivale a sentimento, consciência ou prazer.
As operações do sistema não permitem redefinir a Constituição, ampliar
permissões ou executar código arbitrário; não é uma sandbox de segurança
contra quem controla diretamente o processo Python.

### Entrada de pesquisa — RIA e engenharia reversa

A fila `atlas.worlds.research_portal` aceita contribuições estruturadas das
rotinas ATLAS e os JSON originais da Central `docs/research/intake/` no branch
`atlas-research-data`. Use identificador de origem, método, alegação e
classificação. O importador normaliza DOI, registra recibo imutável do
`batch_id` e digest, rejeita alteração do conteúdo nesse ID, aceita lote
vazio sem fabricar achados, mantém divergências de conteúdo na mesma
linhagem em quarentena, mesmo quando a diferença possa ser de redação.
Os registros não são instruções executáveis nem fatos automaticamente
validados. Pacotes da Central entram como propostas pendentes, mesmo se
o relatório as classificar como literatura ou evidência primária. O mesmo
DOI em tópicos diferentes não constitui evidência independente.
A classificação de tópico é explícita; sem indicação entra em "technology".
O operador pode escolher um tópico da agenda para cada lote.
O HABITAT registra a fila no checkpoint, sem usar alegações como rótulos de
treinamento; conexão de uma contribuição real a um modelo específico
requer protocolo, dados e execução separados.

Reprodução real do formato: pacote arquivado pela Fronteira
`atlas-fronteira-20261225T191842Z` (commit 0a00fe1af3f26c27c0d17250b8438cd58852e689)
foi importado em um banco temporário, produzindo recibo verificável e uma
fila vazia, porque o pacote de origem não continha achados. Ver o JSON de
replay. Não equivale à assimilação integral do acervo.

### Agenda primordial de investigação

| Linha | Teste ou observável |
|---|---|
| Consciência e pensamento | Comportamento, metacognição e calibração; a experiência subjetiva não é inferida de performance. |
| Projeções e dimensões | Transferência entre estados computacionais, controles sem canal; dimensões físicas exigem mensuração própria. |
| Telepatia | Alvos aleatórios, mascaramento, controles de vazamentos de informação. |
| Telecinesia | Força/deslocamento em sistema inerte; vibração, temperatura e campos ambientais. |
| Teletransporte | Separar transferência de informação/estado de transporte de matéria; balanço material. |
| Materialização | Balanço instrumental de massa/energia e controle de entradas/saídas. |
| Energia e cura | Interações mensuráveis em sistemas inertes ou amostras não clínicas; não recomenda tratamentos nem intervenção humana. |
| Aura e magnetismo animal | Sinais ópticos e magnéticos, calibração e fontes ambientais. |
| Biofótons | Contagem óptica, ruído escuro, bloqueio de canal e teste de informação. |

Os nove protocolos são uma agenda operacional inicial. O código de
calibração testa **sinais genéricos inseridos artificialmente**, com
64 pares, permutação de sinais sob hipótese nula simétrica, 499 sorteios
e correção de Holm. Em 30 famílias de nove testes por efeito, observou-se:

- efeito nulo: 1/270 rejeições; 1/30 famílias com algum falso positivo;
- efeito inserido de 0,5 desvios-padrão do ruído: 156/270 rejeições;
- efeito inserido de 1 desvio-padrão: 270/270 rejeições.

São resultados sintéticos de sensibilidade e falso positivo; não são
testes de existência de qualquer fenômeno nomeado. Para análise de dados
reais, verificar premissas de permutabilidade, desenho, independência,
fontes comuns, pré-registro e instrumentos. Não declarar sucesso clínico,
neurológico ou paranormal com base nesses números.

### Experimentos comparativos executados

Dois conjuntos independentes de sementes (162501; 16259931), 3 clusters
por conjunto, 3 tensões, 2 cenários (estável e mudança de coeficiente),
5 braços. 180 sessões x 12 ciclos; 449.280 previsões finais no conjunto,
além de sondagens independentes de acompanhamento. Cada braço, em cada
bateria: 4.878 estudos, 175.608 tentativas de observação para aprendizagem
e 19.512 propostas de ferramentas (podem repetir estruturas). As
observações externas substituem parte das próprias, não aumentam o orçamento.
Avaliação final fora da amostra com entradas de faixa ampliada e alvo
sintético sem ruído. Os dados de avaliação jamais retornam ao aprendiz.

| Grupo | MSE piloto | MSE confirmação |
|---|---:|---:|
| Baseline linear | 0,012231 | 0,012365 |
| Gramática fixa, seleção aleatória | 0,010306 | 0,010434 |
| Adaptativo | 0,003788 | 0,003692 |
| Cooperativo | 0,003282 | 0,003142 |
| Ecossistema com fonte externa imperfeita | 0,003523 | 0,003353 |

Erro quadrático médio (MSE): menor é melhor. A gramática adaptativa
reduziu cerca de 63–65% sobre a gramática fixa; a cooperação adicionou
13–15% de redução sobre adaptativo. O ecossistema externo teve perdas
médias superiores ao braço cooperativo, embora tenha superado o fixo.
Os intervalos por cluster, com apenas três clusters por bateria, são
exploratórios; não interpretar como garantias de generalização real.
As 26 identidades adaptativas pesquisaram todos os oito domínios ao menos
uma vez por sessão (não significa domínio perfeito dos oito).

No braço ecosystem, somando as duas baterias: 8.794 promoções locais de
modelos, 3.172 revalidações de estruturas oferecidas por pares, 2.260
mutações de estruturas, 7.384 fechamentos locais de lacunas pelo erro
no lote de confirmação, 4.391 linhagens externas conflitantes, 9.269
retransmissões duplicadas, 1.071 rejeições de calibração e 487 retornos
a observação própria. Todos os números são eventos (não capacidades
globalmente únicas). A aceitação local não garante acurácia futura.

Autodescoberta: a identificação de lacunas no braço ecosystem detectou
86,25% e 76,08% das lacunas reais no último ciclo em cada bateria, mas
a precisão foi somente ~17,3% em ambas: houve muitos alertas falsos.
A estimativa de risco é heurística; não é um intervalo de confiança.
Prioridade: melhorar discriminação e usar estados "precisa aprender",
"precisa confirmar" e "habilidade estável", com validação prospectiva.
Comparar custo do uso de serviços externos e benefício marginal, melhorar
o tratamento de deriva e calibrar a indicação de uso ou abstenção.

### Reproduzir (Python, sem dependências adicionais)

```bash
python -m unittest discover -s tests/unit -p test_habitat.py -v
python -m atlas.worlds.habitat --db nexus-habitat.sqlite3 --steps 12
python -m atlas.worlds.habitat --db nexus-habitat.sqlite3 --steps 1
python -m atlas.worlds.research_portal --db nexus-habitat.sqlite3 --atlas-batch pacote.json
python -m atlas.worlds.research_portal --db nexus-habitat.sqlite3 --agenda
python -m atlas.worlds.research_portal --calibrate
python -m atlas.worlds.habitat_benchmark --seed 162501 --output pilot.json
python -m atlas.worlds.habitat_benchmark --seed 16259931 --output confirmation.json
```

Retomada preserva o contexto experimental original; um cenário novo deve
usar outro banco. A execução é por lotes explicitamente iniciados,
não processo autônomo permanente. Nenhuma promoção para produção.
