# NEXUS v0.11 — MNEMOS / ATLAS Technology Lab
24 de dezembro de 2026 · ramo de pesquisa · evolução incremental de v0.10.

## Arquitetura

Preserva sem substituição os módulos, experimentos e resultados v0.1–0.10.
A arquitetura integral de dois organismos da versão 0.10 permanece disponível:
18 populações neurais, 343 estados principais e 2.401 células dos cordões por
organismo em configuração integral. A versão 0.11 acrescenta duas camadas:

- `atlas/worlds/mnemos.py`: memória episódica SQLite append-only, identidade A/B,
  escopo privado/compartilhado, ciclo, origem, conteúdo, hash, consultas por
  temporalidade e busca lexical. SQLite é fonte autoritativa; registros privados
  não são enviados para indexação semântica. A separação é uma regra da API de
  pesquisa, **não** autenticação de usuários hostis nem criptografia do arquivo.
- `atlas/worlds/mnemos_bridge.py`: registra versões privadas, propostas e
  devolutivas explicitamente compartilhadas do par completo, grava em
  transação o checkpoint e retoma o estado por replay verificado. Não altera
  a dinâmica neural da versão 0.10, não executa continuamente quando está
  desligado e não injeta respostas de modelos de linguagem no organismo.
- `atlas/worlds/evidence_gate.py`: funções reutilizáveis do ATLAS:
  agrupar relatos por origem, suprimir redundâncias, colocar conflitos de
  mesma linhagem em quarentena e revisar modelos apenas quando o teste
  independente supera a referência pela margem definida.
- `atlas/worlds/mnemos_benchmark.py`: laboratório de tarefas da v0.11, seis
  configurações comparáveis. Usa os processos de percepção probabilística
  da v0.10, não simula os 36 grupos neuronais em cada previsão.
- `SemanticIndex`: integração opcional, por HTTP loopback, com Ollama
  `/api/embed` e Qdrant collections/points/query. O índice derivado contém
  apenas IDs de registros explicitamente compartilhados, com vetores
  calculados localmente pelo modelo selecionado. O texto recuperado vem do
  SQLite; IDs desconhecidos/fora do escopo temporal são descartados.
  Proxies e redirecionamentos HTTP são desativados; modelos marcados como
  cloud são recusados. Usar um modelo de embeddings realmente local e
  servidor Qdrant local. A recuperação não constitui validação de evidência,
  nem é utilizada nas previsões comparativas desta versão.
- `apps/mobile/public/mnemos-lab.html`: exploração interativa das baterias
  arquivadas, por tensão, ambiente, grupo e ciclo, quadro de conexões
  adaptativas e retomada. Não é um simulador ao vivo.

## Protocolo comparativo

| Grupo | Implementação |
|---|---|
| A | Isolado, memória em RAM de um ciclo; alternar identidades por tarefa/objetivo |
| B | Isolado, histórico privado em SQLite, mesmo número de medidas |
| C | Díade, comunicação direta do resumo atual, sem persistência entre ciclos |
| D | Díade, memória compartilhada persistente, agregação ingênua de relatos |
| E | D + independência de fontes, quarentena de versões conflitantes, revisão com Brier de verificação |
| F | E + candidatos temporais de meia-vida de um ciclo, revisão recente/cumulativa/retida, rotas adaptativas e antecipação de duas etapas |

Dois fatores binários, sensores com especialidades complementares, quatro
medições por previsão (a dupla não recebe mais probes que o isolado). Em A/B
cada previsão usa os quatro probes de uma única identidade; a identidade
se alterna balanceada por objetivo. C/D/E usam A para fator 0 e B para fator 1.
F seleciona a identidade por confiabilidade de cada fator, e aloca duas
medições adicionais por risco esperado, com futuro contrafactual modelado
em vez de leitura de fita futura. Pode usar um ou ambos os especialistas
numa tarefa, de acordo com a calibração. A seleção é plasticidade das
**rotas de observação computacionais**, não alteração neuroanatômica.

- 6 ciclos; novos casos de calibração por ciclo: 24, 8, 0, 8, 0, 0.
  B/D/E/F reabrem SQLite a cada ciclo e reconstroem a memória relevante;
  A/C perdem o estado. O teste mede persistência transacional, não suspensão
  de processos vivos. Verificação de hash privado após cada reabertura.
- 32 casos independentes de verificação por ciclo para E/F, 96 casos novos
  de teste por política. E/F incorrem em custo de supervisão adicional;
  só o orçamento de probes na decisão é igualado. A verificação compara
  modelos pelos erros de calibração por sensor, margem 0,001; recusas e
  feedback são registrados. O feedback não sobrescreve evidências privadas.
  Cada organismo recebe e avalia o relato sobre a capacidade do outro; não
  houve treino de um modelo neural com os pesos do outro.
- 4 regimes sensoriais (baixo 0,15, médio 0,50, alto 0,85, crescente
  0,15→0,85); 3 ambientes (estável, troca de especialidades no quarto ciclo,
  relatos contaminados e repetidos nos ciclos 2 e 4). Corruptos e ecos
  podem compartilhar uma origem; versões contraditórias são explicitamente
  incluídas. Modelos de E/F não veem o rótulo de contaminação, apenas
  linhagem e verificação independente.
- Tarefas XOR, AND, OR, e IMPLIES (transferência de parâmetros de
  calibração para composição assimétrica inédita em relação à v0.10).
  A regra lógica IMPLIES está programada, não foi descoberta pelo
  organismo; não constitui generalização aberta a qualquer domínio.
- Fitas de treino, verificação e teste separadas; não há atualização
  a partir de rótulos de teste. Medidas compartilham sementes por grupo e
  entre condições; não são todas observações independentes. Intervalos
  bootstrap exploratórios reamostram a semente inteira com seus regimes,
  ciclos e cenários. Acurácia, Brier, log-loss, ECE por ciclo (média macro),
  ausência de treino, contaminação, recuperação após drift, transferência,
  alocação de probes, contagem de operações de planejamento e tempo de
  parede são registrados. Tempo de parede é descritivo, específico do
  ambiente, sem medição de energia ou memória RAM.
- Protocolo congelado após a primeira execução final, seguido de nova
  semente independente. Refatoração da validação para módulo reutilizável
  sem mudança dos resultados numéricos salvo tempo de execução.

## Resultados

Bateria principal: semente-base 41100731, 8 clusters de sementes × 12
condições = 96 sessões, 55.296 previsões por política.
Confirmação: base 53104127, 12 clusters × 12 condições = 144 sessões,
82.944 previsões por política. Total: 240 sessões emparelhadas, 138.240
previsões por política, 829.440 previsões nas seis políticas e 3.317.760
probes de teste. Os casos são compartilhados entre políticas, não são
829.440 casos estatisticamente independentes.

| Grupo | Brier principal | Brier confirmação | Acurácia confirmação | ECE confirmação |
|---|---:|---:|---:|---:|
| A | 0,18342 | 0,18781 | 69,21% | 0,09885 |
| B | 0,18233 | 0,18594 | 69,01% | 0,10281 |
| C | 0,16646 | 0,16667 | 74,92% | 0,11890 |
| D | 0,16911 | 0,16436 | 74,47% | 0,10485 |
| E | 0,14681 | 0,14605 | 76,71% | 0,09359 |
| F | 0,13669 | 0,13334 | 80,11% | 0,09569 |

Confirmação: F reduziu Brier em 29,00% frente a A e 8,71% frente a E
(IC95 exploratório da diferença absoluta E−F: [0,00910; 0,01559]).
E reduziu Brier em 11,14% relativamente a D. C→D foi regressão na
bateria principal e ganho pequeno incerto na confirmação. A→B mostrou
ganhos marginais e, nos ciclos sem treino, B teve Brier ligeiramente
pior que A. Portanto persistir memória não garante aprender melhor.

| Tensão | Controle A | E | F | Redução F vs. A |
|---|---:|---:|---:|---:|
| Baixa | 0,17610 | 0,10914 | 0,08110 | 53,95% |
| Média | 0,18738 | 0,15100 | 0,13912 | 25,76% |
| Alta | 0,19925 | 0,18005 | 0,18231 | 8,50% |
| Crescente | 0,18851 | 0,14402 | 0,13083 | 30,60% |

Alta tensão: F perde para E por 1,26% de Brier relativo a E. Não promover
plasticidade indiscriminadamente. Em ambientes contaminados, Brier D
0,18719→E 0,13608→F 0,13286; F registrou 1.212 revisões que recusam
a estimativa bruta, 2.304 ocorrências de dependência repetida e 737
ocorrências de conflitos ao longo das revisões (a mesma origem pode aparecer
em ciclos distintos). Sob drift, após mudança, E 0,20802→F 0,15644:
redução 24,79%. No objetivo de transferência A 0,17064→F 0,11654:
redução 31,70% (generalização limitada ao tipo de tarefa).
F requer mais computação; 995.328 avaliações de planejamento na
confirmação, contra zero nos comparadores fixos, além dos casos de
verificação E/F. Não inferir menor custo total. A calibração ECE de
E é ligeiramente melhor que a de F. As oito capacidades são operacionais
no laboratório, algumas com ganhos parciais; nenhuma mede consciência.
O ganho de F combina memória temporal, seleção de rotas e planejamento,
não separa o efeito de cada componente. Próxima bateria: ablações
fatoriais desses três componentes, custo de supervisão igualado e
validação histórica/instrumental do ATLAS.

## Retomada e privacidade

`mnemos-resume-v0.11.json` registra dois processos separados do par
integral: o primeiro avançou um ciclo; o segundo restaurou exatamente o
hash do estado e avançou outro, com 6 registros privados de cada organismo
e 8 compartilhados. As revisões/retomadas não alteraram a memória privada.
O teste automatizado também compara a trajetória retomada com execução
ininterrupta e verifica idempotência. Os hashes verificam integridade,
não são assinaturas de autenticidade contra um escritor malicioso. Backups
consistentes devem ser feitos via API SQLite ou ao fechar o banco; não
copiar somente o arquivo principal com WAL ativo. Não publicar bancos reais
nem credenciais no GitHub.

## Executar em Windows 11

Abra PowerShell na raiz do repositório (branch de pesquisa), com Python
3.12+ instalado. Substitua `py -3` por `python` se necessário. Nenhum
pacote adicional do Python é necessário para o benchmark/SQLite.

```powershell
py -3 -m atlas.worlds.mnemos_benchmark --seed 41100731 --repeats 8 --compact --output resultado-local.json
py -3 -m atlas.worlds.mnemos_bridge --db nexus-pair.sqlite3 --rounds 3 --steps 1
py -3 -m atlas.worlds.mnemos_bridge --db nexus-pair.sqlite3 --rounds 3 --steps 1
py -3 -m atlas.worlds.mnemos --health
```

O segundo comando de ponte pode ser executado em um novo processo ou
após reiniciar o computador para avançar o mesmo par. Mesmo banco exige
mesmos parâmetros. Para utilizar a integração semântica, inicie os
serviços locais e baixe um modelo de embeddings local escolhido:

```powershell
ollama pull embeddinggemma
py -3 -m atlas.worlds.mnemos --db nexus-pair.sqlite3 --model embeddinggemma --index
py -3 -m atlas.worlds.mnemos --db nexus-pair.sqlite3 --model embeddinggemma --semantic --query "aprendizagem e feedback"
```

Se Qdrant ou Ollama não estiverem respondendo, a busca lexical continua
disponível sem `--semantic`. Não instalar serviços remotamente nem
abrir portas externas. No ambiente de teste atual, ambos os serviços
HTTP locais retornaram conexão recusada; os contratos foram exercitados
por dublês de teste, não por integração ao vivo no Windows do usuário.
O ganho mensurado é do aprendizado probabilístico e da memória SQLite,
não do modelo de embeddings ou do vetor semântico. Adaptadores usam
documentação oficial: https://docs.ollama.com/capabilities/embeddings e
https://api.qdrant.tech/api-reference/search/query-points/ .

```powershell
py -3 -m unittest discover -s tests/unit -q
node --test tests/nexus/*.test.cjs
```

## Gate para o produto ATLAS

Incorporar funções de evidência e memória como módulos reutilizáveis de
pesquisa, jamais publicar previsão operacional sem validação no domínio
real, análise por condição e custo. Comparadores, regressões e artefatos
predatados continuam disponíveis. Nenhuma migração para produção, API,
Render, site hospedado ou alteração de permissões foi executada. O arquivo
HTML é um painel local/branch de pesquisa, não um deploy ativo.
