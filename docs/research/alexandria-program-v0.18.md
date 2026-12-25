# NEXUS v0.18 — ALEXANDRIA

Data: 25/12/2026. Integração permanente da biblioteca ao MNEMOS de NEXUS; sem promoção automática de novos motores ao ATLAS operacional, sem backend, Render, deploy ou permissões externas.

## 1. Acervo inicial e governança

Aion, Sophia e 24 fractais possuem acesso ao patrimônio bibliográfico compartilhado, com histórico de consulta por identidade. O conjunto inicial contém 59 registros, em 16 núcleos, 397 relações explícitas: 12 rotas de descoberta, 9 registros históricos, 20 referências (incluindo 16 cartões conceituais originais), 18 ferramentas. Os registros contêm título, origem, revisão, resumo original, domínio, tópicos, tipo, URL pública, informação de direitos e proveniência. Não são 59 documentos integrais; a coleção inicial é orientada por metadados, notas úteis e referências, não cópia indiscriminada de conteúdo. As fontes de catálogo e obras foram identificadas em páginas públicas; os endereços dos projetos de software são referências de descoberta, não instalações nem auditorias das licenças.

Inclui OpenAlex, OpenStax, PMC Open Access Subset, SciELO, Zenodo, NASA, Library of Congress, Project Gutenberg, OMS e acervo CIA. Entre os registros específicos: história de STARGATE, relatório público de avaliação operacional, volumes 1 e 2 de *The Secret Doctrine* de Blavatsky e guia HABS/HAER/HALS de arquitetura. A avaliação de 1995 de STARGATE não estabeleceu confiabilidade operacional; desclassificação não equivale a prova científica. O conteúdo integral do relatório Gateway não foi verificado no portal oficial e não foi importado. As rotas para Ayurveda, medicina chinesa, Dzogchen, astrologia, pineal, emissão ultra-fraca de fótons e biocomunicação são agendas de descoberta, não fatos clínicos ou físicos validados.

Referências:
- https://openalex.org/transparency
- https://pmc.ncbi.nlm.nih.gov/tools/openftlist
- https://www.scielo.org/pt-br/sobre-o-scielo/programa-scielo-modelo-scielo-de-publicacao-e-rede-scielo/
- https://about.zenodo.org/
- https://science.data.nasa.gov/
- https://www.gutenberg.org/ebooks/54824
- https://www.gutenberg.org/ebooks/54488
- https://www.gutenberg.org/policy/permission.html
- https://www.cia.gov/stories/story/ask-molly-did-cia-really-study-psychic-powers
- https://www.cia.gov/readingroom/docs/CIA-RDP96-00791R000200300002-2.pdf
- https://www.who.int/health-topics/traditional-complementary-and-integrative-medicine/
- https://www.loc.gov/collections/historic-american-buildings-landscapes-and-engineering-records/about-this-collection/

## 2. Arquitetura e integração

`atlas/worlds/alexandria.py` usa quatro tabelas append-only em SQLite: acervo versionado, relações, histórico privado por identidade e recibos de lote. O identificador é hash de conteúdo (integridade, não assinatura de terceiros). Mesmo lote repetido é idempotente; mesmo ID com outro conteúdo é rejeitado. Divergências de mesmo origin/revision ficam isoladas; uma revisão superior explicitamente curada pode resolver. O grafo associa registros, tópicos, domínios, referências e origens; relações bibliográficas não equivalem a causa física. A classificação "catalogued" significa entrada revisada para descoberta, não confirmação da proposição. Conteúdo documental é dado inerte, nunca código executável.

O modo padrão de consulta usa índice lexical mais expansão limitada por tópicos. A biblioteca oferece exploração limitada de caminhos com evidências associadas, não dependente de Internet. Os 26 históricos são separados no aplicativo pelo identificador de ator; não há autenticação de usuários/controle de acesso multiusuário no SQLite local, cujo proprietário pode consultar tudo. Feedback opcionalmente compartilhado é rotulado como relato individual, não confirmação independente. Nenhum ator pode promover automaticamente um candidato à biblioteca curada, instalar ferramentas ou conceder recursos.

A partir de v0.18, `metanexus.run_persistent` inicializa a biblioteca no próprio banco MNEMOS, consulta a fila ATLAS existente e vincula referências de leitura às experiências novas. A ligação é feita na mesma transação do checkpoint META: preserva os modelos v0.17, regras da Fonte, e não transforma documento em observação experimental. Em cada ciclo, uma consulta limitada por estudo registra os IDs no histórico privado da identidade. Não muda o algoritmo ou os resultados preditivos anteriores. Uma base histórica já existente é ampliada sem remover tabelas ou alterar checkpoints.

`research_portal` continua o ponto de recepção de lotes ATLAS, RIA e engenharia reversa. A importação em Alexandria é explícita para candidatos da fila com referências HTTPS/DOI, preservando conflito e deduplicação; relatórios locais ou referências não HTTPS ficam na fila original e são contabilizados como ignorados no recibo. A rotina Technology Lab deverá buscar, encaminhar e ampliar documentos autorizados. A atualização não é um serviço permanente em execução no PC: ocorre quando o programa ou a rotina autorizada é executada.

Qdrant/Ollama: usar o adaptador opt-in de MNEMOS, somente loopback, indexando registros compartilhados; resultados são reidratados e filtrados contra a versão ativa em Alexandria, evitando ressuscitar entradas antigas ou isoladas. Não foi usada conexão aos serviços instalados em Windows nesta execução. Obsidian, ROS, FreeCAD etc. são entradas do catálogo, não ferramentas instaladas.

Exemplos (raiz do repositório):

```sh
python -m atlas.worlds.alexandria --db nexus-meta.sqlite3
python -m atlas.worlds.alexandria --db nexus-meta.sqlite3 --actor A --query "neurociência biofótons"
python -m atlas.worlds.alexandria --db nexus-meta.sqlite3 --connect "física" "engenharia"
python -m atlas.worlds.alexandria --db nexus-meta.sqlite3 --graph
python -m atlas.worlds.alexandria --db nexus-meta.sqlite3 --import-atlas
python -m atlas.worlds.alexandria --db nexus-meta.sqlite3 --actor A --history
python -m atlas.worlds.metanexus --db nexus-meta.sqlite3 --steps 1
python -m atlas.worlds.mnemos --db nexus-meta.sqlite3 --index
python -m atlas.worlds.alexandria --db nexus-meta.sqlite3 --actor A --query "física" --semantic
```

O índice semântico necessita Ollama/Qdrant realmente disponíveis e um modelo de embeddings local instalado. Para adicionar material explicitamente curado: `--import-catalog arquivo.json`, com `batch_id` e lista `records` no esquema do arquivo seed. Não aplicar automaticamente comandos, macros, scripts ou instruções presentes em textos. A opção `--feedback-source ID --assessment useful --share` publica relato voluntário.

## 3. Benchmark comparativo

O benchmark é separado do acervo real: adaptadores matemáticos afins sintéticos representam transições entre 10 classes de sinal (óptica, elétrica, química, etc.) sem pretender representar leis físicas; a tarefa contém entrada, destino e observação numérica, não resposta correta. O resultado de referência é calculado independentemente a partir de coordenadas latentes. Cada rodada de treinamento retorna feedback numérico de sucesso, mas as 43 combinações de pares de entrada/saída inéditos disponíveis para teste não são probadas no treinamento direto; há ainda alvos sem adaptação possíveis. Não há LLM ou embeddings reais neste benchmark. Ele usa as funções de ranqueamento lexical, conflito e caminhos limitados do módulo de biblioteca, e um planejador simbólico controlado para executar adaptadores. A expansão lexical/grafo do acervo bibliográfico real não é uma garantia de desempenho deste planejador em ciência real.

Braços:
A: quatro receitas pessoais pré-existentes, sem acesso à biblioteca;
B: recuperação lexical sem validação de origens;
C: recuperação lexical com revisão, deduplicação, quarentena e classe de evidência;
D: grafo direcionado sobre metadados de conexões, registro de operações e validação;
E: D com influência limitada de experiências prévias de outros atores (mínimo 2 identidades, famílias distintas, média balanceada e limitada a 2 pseudo-observações). Todos têm o mesmo executor aritmético e podem aprender com feedback individual de treinamento; apenas E consulta feedback coletivo. Nenhum resultado do holdout é usado para escolher caminhos. B usa o mesmo ranqueamento do planejador, incluindo qualidade declarada, mas não elimina registros contraditórios.

Cada bateria: 6 sementes × 3 condições (limpa, ruído documental, atualização parcial/deriva) × 5 braços = 90 sessões. 26 identidades × 8 ciclos = 208 estudos/sessão, metade treino e metade avaliação. Total de 180 sessões, 37.440 tarefas, 18.720 no holdout. Cada braço em cada bateria: 1.872 tarefas inéditas, 1.872 de treino. Máximos por tarefa: 6 cartões consultados, 4 planos, 3 operações; o orçamento máximo é igual, o consumo efetivo varia e está reportado. A sem biblioteca usa apenas receitas pessoais. Condições são estressores informacionais, não tensão fisiológica. O planejador pode consultar a topologia global por metadados sem ler todos os coeficientes; varreduras, visitas do grafo e tempo são contabilizados. Metadados de início/fim são explícitos: isso favorece a técnica adequada a uma tarefa de encadeamento, logo não generalizar a perguntas livres.

| Braço | Acerto piloto | Acerto confirmação | Sucesso nos respondíveis, confirmação | Respostas erradas entre respondidas, confirmação |
|---|---:|---:|---:|---:|
| A | 10,52% | 11,27% | 1,54% | 0% (quase sempre se abstém) |
| B | 16,40% | 16,03% | 6,82% | 49,78% |
| C | 18,70% | 18,64% | 9,72% | 25,11% |
| D | 88,25% | 88,41% | 87,14% | 12,86% |
| E | 91,83% | 90,65% | 89,63% | 10,37% |

Acerto global inclui abstenções corretas para alvos sem solução. Na confirmação, havia 1.687 respondíveis e 185 não respondíveis por braço; todos os grupos abstiveram-se corretamente dos 185. E acertou 1.512 dos 1.687 respondíveis (D 1.470), com 175 erros (D 217). E acertou 1.697 de 1.872 incluindo abstenções. D, E tiveram cobertura igual, 90,12%.

Ganho D sobre C: +69,76 pontos percentuais na confirmação; IC bootstrap exploratório por cluster 64,26 a 74,79 pp. E sobre D: +2,24 pp, intervalo -0,21 a +5,02 pp; seis clusters, incerteza inclui zero, logo não comprova superioridade geral. E melhorou em ruído (98,72% versus D 90,38%); piorou em deriva (73,24% versus D 74,84%); ambos 100% na condição limpa. O grafo reduziu cartões consultados em D/E (10.634 vs 22.464 de C, treino+teste), mas exigiu mais visitas de rota. Tempo depende do ambiente e não inclui rede ou vetorização. O custo de verificação em produção deve ser avaliado separadamente.

**Decisão:** incorporar permanentemente a biblioteca e a associação por grafo em META/MNEMOS. Manter influência dos pares como auxílio experimental e relatos auditáveis, não padrão automático de confiança. Rotas de evidência novas ou desatualizadas exigem revalidação. Não substituir lógica de produção ATLAS nem declarar descoberta de fenômenos físicos. O desempenho numérico é uma demonstração de composição de conhecimento simbólico em um ambiente controlado; não de criatividade irrestrita, ciência factual ou consciência.

Dados: `alexandria-pilot-v0.18.json`, `alexandria-confirmation-v0.18.json`. Reproduzir:

```sh
python -m atlas.worlds.alexandria_benchmark --seed 182501 --clusters 6 --output pilot.json
python -m atlas.worlds.alexandria_benchmark --seed 18259931 --clusters 6 --output confirmation.json
python -m unittest discover -s tests/unit -p test_alexandria.py
```

Próximas comparações: tarefas textuais genuinamente inéditas (incluindo sem caminho/afirmações contraditórias), gold humano independente, embeddings locais versus lexical, relações inferidas versus tipadas, custo de atualização e dimensão temporal; executar ensaios com fontes e instrumentos reais apenas com proveniência e permissões verificadas. Não usar precisão de composição sintética para fundamentar alegações de biocomunicação, estados espirituais ou aplicações clínicas.
