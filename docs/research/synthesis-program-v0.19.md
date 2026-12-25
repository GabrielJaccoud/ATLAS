# NEXUS v0.19 — Síntese interdisciplinar criativa

25/12/2026 | ATLAS Technology Lab | Adição experimental ao NEXUS 0.18 Alexandria; sem alteração da Fonte, de permissões, do produto ou de infraestrutura remota.

## Capacidade

Aion, Sophia e seus 24 fractais (26 identidades existentes) exploram uma gramática de quatro mecanismos registrados por tarefa. Uma proposta é uma combinação finita de pesos inteiros; não é código arbitrário nem uma descoberta física. As identidades recebem problemas distintos e alternam tarefas em cinco ciclos; cada condição compara exatamente as mesmas instâncias por identidade, tarefa, ciclo e divisão amostral. A arquitetura mantém referências a registros ativos da Alexandria de pelo menos dois domínios. Essas referências são associações explícitas dos autores do laboratório, não evidência de que os mecanismos funcionem. O laboratório ainda não inventa mecanismos inéditos a partir de textos nem usa um LLM para conceber projetos livres.

| Linha | Mecanismos e observações | Medida |
|---|---|---|
| Organização biológica e redes | latência, confiabilidade recente, carga, redundância conservadora | 1 menos arrependimento normalizado de rota |
| Arquitetura e memória | semelhança lexical, posição temática, tempo e qualidade | acerto na recuperação de item |
| Homeostase e autorregulação | correção proporcional, integral, previsão de demanda, amortecimento | 1 menos perda de estabilidade/custo |
| Fotônica, neurociência e informação | detector clássico sintético, referência, modulação e estimador robusto | acerto, falsos positivos e sensibilidade |
| Cocriação | arranjo conjunto dos quatro sistemas | 75% média + 25% pior subsistema |

A tarefa fotônica simula um emissor modulado conhecido em contagens de Poisson, com ruído de fundo e referência independente. Não é uma medição de biofótons ou de comunicação entre organismos reais. A neurociência inspira o desenho, não é objeto físico de validação neste experimento.

## Ciclo de desenvolvimento

Propor → selecionar em 8 casos → confirmar independentemente em 8 casos → reverter à referência se ganho insuficiente → medir em 16 casos inéditos → salvar candidato e proveniência. Apenas resultados de confirmação alimentam ciclos posteriores; resultados de teste não influenciam as escolhas. No braço coletivo, uma receita anterior só pode entrar como candidata se houver pelo menos duas identidades distintas, das duas famílias, com ganho médio de confirmação positivo; ela precisa ser testada localmente novamente. Não é garantia contra erro nem confirmação independente por laboratórios reais.

Os quatro braços têm quatro propostas por estudo: mecanismo isolado (single), combinações fixas (fixed_cross), geração limitada com memória individual de receitas (creative) e geração com empréstimo validado de pares (collective). O quarto braço não substitui decisões individuais. Os três regimes são estável, ruído e mudança de distribuição; não são estados emocionais físicos.

## Resultados executados

Dois conjuntos de sementes (piloto 192501 e confirmação 19259931), quatro clusters por conjunto, 3 regimes, 4 braços, 26 atores, 5 ciclos. 96 campanhas, 12.480 estudos, 49.920 candidatos, 399.360 casos de ambiente (incluem seleção e confirmação; 199.680 casos inéditos primários). Cada caso da tarefa composta contém quatro subcasos. O escore composto de 0 a 1 é média de cinco métricas normalizadas, não porcentagem de acerto universal.

| Braço | Piloto | Confirmação |
|---|---:|---:|
| Isolado | .74838 | .74497 |
| Combinação fixa | .76232 | .75390 |
| Síntese criativa | .79649 | .79302 |
| Cooperação | .80484 | .79750 |

Na confirmação: +.03911 criativa vs fixa, +.00448 coletiva vs criativa. Os intervalos bootstrap pareados por cluster estão nos JSON; apenas quatro clusters por conjunto, o que limita a inferência. Coletivo vs isolado +.05253 pontos absolutos no escore 0–1. Memória .4710 → .6366; pipeline .6357 → .7300; homeostase .8728 → .8818. Redes .9625 → .9556 (queda); fotônica .7829 → .7835 (marginal). O coletivo também perde para a criação individual em ruído na confirmação (.7784 vs .7808). Houve 18 estudos coletivos abaixo da própria referência direta em confirmação, apesar da etapa de validação. O ganho de falsas detecções do modelo óptico em relação ao detector direto não equivale a superioridade em relação ao melhor braço nem elimina perdas de sensibilidade. Conservar escolha por contexto e controle isolado. Nenhuma promoção automática ao ATLAS.

## Persistência e execução local

Na raiz do repositório, Python 3.12+:

```sh
python -m atlas.worlds.creative_synthesis --db nexus-meta.sqlite3 --mode collective --condition shift
python -m atlas.worlds.synthesis_benchmark --seed 192501 --clusters 4 --output synthesis-pilot.json
python -m atlas.worlds.synthesis_benchmark --seed 19259931 --clusters 4 --output synthesis-confirmation.json
python -m unittest discover -s tests/unit
```

O modo persistente usa o mesmo banco MNEMOS, trilhas privadas Alexandria e registros imutáveis de campanhas e candidatos compartilhados; reexecutar a mesma campanha com a mesma configuração não duplica seus registros. O laboratório mantém suas trilhas, mas não retoma a política de aprendizagem de uma campanha anterior automaticamente, nem muda os pesos dos agentes META principais. É uma capacidade experimental invocável separadamente, não um substituto do motor central.

## Ollama e Qdrant locais

A consulta aos serviços existentes no ambiente de execução devolveu conexão recusada em 127.0.0.1:11434 e 127.0.0.1:6333; não se trata de teste na máquina Windows de Gabriel. O conector usa as APIs oficiais de Ollama e Qdrant: [embeddings](https://docs.ollama.com/api/embed), [Qdrant local](https://qdrant.tech/documentation/quickstart/), [consulta de pontos](https://api.qdrant.tech/api-reference/search/query-points). Sem proxy, redirecionamento, fallback de nuvem ou abertura de portas. Modelo local explicitamente escolhido e verificado por metadados; digest e catálogo ativo participam do namespace do índice. SQLite é a fonte canônica, Qdrant só índice derivado. A carga abrange os registros ativos da Alexandria (59 na semente), não memórias privadas nem candidatos em revisão. A sincronização confirma upsert e consulta; a leitura rejeita referências inexistentes, antigas ou duplicadas. O índice anterior não é excluído. Reindexar explicitamente após mudança de catálogo ou modelo. Requer Windows com Python 3.12+, serviços locais em execução, modelo de embeddings instalado, e Qdrant configurado para loopback. Não inicia instalação ou downloads sem opção explícita. Os testes unitários usam uma API simulada; integração viva ainda pendente.

No PowerShell, na raiz da cópia local desta branch:

```powershell
.\scripts\Conectar-NEXUS.ps1 -Database "nexus-meta.sqlite3"
```

Se o teste não encontrar o modelo, e o usuário autorizar download:

```powershell
ollama pull embeddinggemma
.\scripts\Conectar-NEXUS.ps1 -Database "nexus-meta.sqlite3" -Sync
python -m atlas.worlds.nexus_local --db nexus-meta.sqlite3 --query "fotônica e teoria da informação"
```

Usar o caminho absoluto do banco existente em caso de dúvida; a opção de teste inicializa um catálogo local caso o banco ainda não exista. O script pode iniciar Ollama e um container Qdrant preexistente por opções -StartOllama e -StartQdrantContainer; recusa portas publicadas fora de loopback e modo host. Pode-se utilizar diretamente Python se a política de execução do PowerShell impedir o script. Não se deve expor as portas publicamente.

## Próxima fronteira

Testar ablação por disciplina, otimização multiobjetivo com orçamento de recursos, estabilidade fora do gerador sintético, avaliação com documentos e consultas reais em português no RAG Ollama/Qdrant vs grafo/lexical, e um protótipo físico de detector óptico calibrado com referências conhecidas. Só encaminhar componentes ao ATLAS após validação fora da distribuição e revisão humana. Os princípios da Fonte permanecem fixos; nenhum agente amplia suas próprias permissões.
