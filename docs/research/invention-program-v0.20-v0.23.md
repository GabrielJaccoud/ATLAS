# NEXUS — evolução integrada v0.20 a v0.23

25/12/2026 • ATLAS Technology Lab • branch de investigação • nenhuma implantação
     
## Escopo e rastreabilidade

Esta evolução conserva o NEXUS v0.1–0.19, Alexandria, MNEMOS e as 26 identidades computacionais Aion, Sophia e 24 fractais. Os princípios da Fonte e suas permissões não são alterados. Desenvolvemos quatro capacidades em uma única entrega, com código novo e independente do motor produtivo do ATLAS:

| Versão | Capacidade | Implementação |
|---|---|---|
| 0.20 | Inteligência inventiva | Gramática matemática de protótipos não lineares, especialização, crítica, feedback privado/coletivo, checkpoints e testes pareados |
| 0.21 | Discernimento e seleção protegida | Incumbente ponderado forte, novidade disciplinar e validação normal + de estresse |
| 0.22 | Instrumentação de investigação | Detector óptico virtual de dois canais, calibração, controles positivos/negativos e importação de dados experimentais rotulados |
| 0.23 | Ecossistema e transferência | Orquestrador, recibos, registro por replay independente, recuperação RAG e geração local opt-in, sem promoção automática |

### Invenção sob limites

Os agentes podem gerar árvores matemáticas JSON sobre quatro observações (avg, min, max, mul, diff, gate, constantes discretas), avaliar, compartilhar feedback de confirmação inclusive negativo, aproveitar candidato corroborado por ambas as famílias e criar variações. Não se executa código livre, não se alteram princípios, não se ampliam recursos nem se promete originalidade mundial. As operações primitivas são predefinidas; a inovação é na estrutura do mecanismo. Novas árvores têm no máximo 23 nós e profundidade 5. Individualidades e fractais possuem identificadores, tarefas e trilhas privadas distintas; a prova não demonstra consciência ou funcionamento biológico real.

A Alexandria fornece os IDs de registros ativos de pelo menos dois domínios, ligações e contexto. Os resumos catalogados não são automaticamente evidências. Na v0.20 offline os mecanismos decorrem de modelos definidos no código, não de um modelo de linguagem; a geração local opt-in acrescenta consulta vetorial Qdrant + contexto Alexandria + proposta estruturada Ollama. A busca é uma etapa diferente da confirmação.

## v0.20: resultados e aprendizado com falhas

Dois experimentos independentes (sementes 201219 e 20472833), cada qual com 3 clusters, 3 regimes e 4 braços pareados, 26 identidades e 6 ciclos. Tarefas: redes, recuperação de memória, controle homeostático de fila, detecção fotônica clássica e cocriação multissistema. 72 campanhas; 11.232 estudos, 67.392 propostas, 449.280 casos-exposição (seleção, validação, teste e transferência). 269.568 exposições de teste (12 amostras do regime + 12 de um gerador de estresse independente não observado na seleção). A unidade é exposição por braço, não observação única independente. Cada caso composto contém quatro subcasos. Mesmo orçamento de propostas e instâncias; custo por árvore varia, registrado como número de nós; duração por sessão registrada. Escore 0–1 combina métricas distintas, não é acurácia geral.

| Braço | Piloto regular | Piloto transferência | Confirmação regular | Confirmação transferência |
|---|---:|---:|---:|---:|
| Ponderado | .79786 | .69767 | .79690 | .70182 |
| Inventivo | .79556 | .69385 | .78910 | .69049 |
| Relacional | .79654 | .69257 | .79026 | .69176 |
| Adaptativo | .79764 | .68970 | .79107 | .69199 |

Confirmação adaptativa: 295 estudos com mecanismo não linear utilizado, 49 utilizam proposta de outro agente; não indica superioridade. O braço ponderado foi mais eficaz na confirmação. Intervalos bootstrap pareados por cluster (apenas três clusters, prudência na inferência) e resultados por tarefa e regime constam dos JSON.

### Qualificação independente e registro ATLAS

Nomeações feitas somente a partir de validação anterior, evidências de pelo menos três atores, duas famílias e dois clusters. Cada nomeado foi testado contra o melhor comparador ponderado selecionado em amostra de calibração separada. Oito clusters, 48 casos por cluster e 4 regimes por nomeação, 1.536 casos; 10 nomeações totalizando 15.360 avaliações de caso pareado (mais calibração). Requisitos prévios: ganho médio ≥.015, limite inferior do bootstrap >0, nenhuma regressão de regime >.01, transferência ≥.015, complexidade limitada e controle de falsos positivos/sensibilidade óptica. Todas dez foram rejeitadas. Registro armazena recusas, reexecuta a avaliação a partir do relatório e registra somente candidato para revisão humana quando aprovado. A reprodução confirma cálculo, não origem independente dos dados nem uma identidade causal. Não há deploy ou alteração do motor ATLAS. O registro importa apenas v0.20; o instrumento v0.22 requer qualificação própria com dados instrumentais.

## v0.21: proteção da referência forte

O resultado negativo motivou nova arquitetura, usando 4 referências calibradas comuns, 4 propostas alternativas e dois bancos de validação independentes (normal e estresse). A alternativa precisa melhorar ambas, senão volta ao incumbente. No modelo óptico há restrição adicional de falsas detecções e sensibilidade. Novos seeds 21019237 e 216628393, 36 campanhas, 4.680 estudos, 37.440 propostas, 524.160 exposições de caso (224.640 em teste final), além de calibração. Os casos finais de estresse são instâncias novas de um gerador conhecido pela validação, não uma distribuição totalmente oculta como na v0.20. Orçamentos e dados aqui diferem da v0.20; comparar os braços dentro de cada versão, não interpretar mudança absoluta entre versões como efeito causal.

| Braço | Piloto regular | Piloto estresse | Confirmação regular | Confirmação estresse |
|---|---:|---:|---:|---:|
| Ponderado protegido | .83171 | .79595 | .82647 | .81188 |
| Inventivo protegido | .83159 | .79529 | .82677 | .81130 |

Na confirmação: diferença inventivo–ponderado +.00030 no regime regular e -.00058 em transferência; intervalo bootstrap de estresse inclui zero. 18 estudos usaram mecanismos não lineares; 28 regressões de estresse frente à própria referência vs 18 no ponderado. Resultado praticamente equivalente no escore médio, risco residual. Controle ponderado protegido continua como referência; a camada inventiva é opcional para pesquisa. Nenhuma capacidade de erro zero é demonstrada.

## v0.22: instrumento óptico virtual com calibração

Modelo de contagens de Poisson em 8 pares on/off, canal de sinal e canal de referência, em quatro regimes: quieto, deriva, picos, fraco. Treino de acoplamento de referência somente em negativos conhecidos, limiar calibrado em negativos independentes para FPR alvo 5%, avaliação com positivos e negativos nunca usados na calibração. Comparados detector por modulação, subtração de referência, mediana robusta e remoção adaptativa de ruído por acoplamento estimado. Dois seeds independentes. 768 registros de ajuste, 1.024 de calibração e 2.048 inéditos por rodada; 4.096 casos inéditos no total. Resultado:

| Detector | Piloto acurácia balanceada | Confirmação acurácia balanceada | FPR confirmação | Sensibilidade confirmação |
|---|---:|---:|---:|---:|
| Modulação | .69678 | .64551 | .03027 | .32129 |
| Referência | .70020 | .68896 | .04492 | .42285 |
| Mediana robusta | .67578 | .65869 | .02832 | .34570 |
| Adaptativo | .73340 | .69629 | .02539 | .41797 |

O detector adaptativo tem maior acurácia balanceada nas duas amostras, porém o piloto ultrapassou FPR alvo (5,96%) e a sensibilidade confirmatória caiu levemente em relação à referência (41,80% vs 42,29%). No regime fraco, sensibilidade adaptativa de 15,23% na confirmação. Não há validação física, biológica ou comprovação de comunicação humana ou interdimensional. A melhora motiva teste real calibrado, sem promover ao produto.

O módulo aceita três arquivos JSONL de medições rotuladas, separados por coleta: ajuste, calibração e avaliação. Cada linha contém id único, truth 0 (fonte conhecida desligada) ou 1 (fonte conhecida ligada), e 8 pares de quatro contagens não negativas [s_on,s_off,ref_on,ref_off]. Não misturar medições das mesmas sessões entre partições; o software rejeita repetições exatas de identificadores e vetores (cautela conservadora que pode rejeitar coincidências legítimas). Para medir física real: registrar sensor, tempo de integração, escala, ganho, temperatura, blindagem, condição de referência e procedimento de coleta separadamente; randomizar estados, manter cegamento, testar controle escuro, fonte padrão e interferência conhecida antes de amostras biológicas. A validação de origem, independência e qualidade física ainda é humana. Não é equipamento médico.

## v0.23: executar tudo de uma vez

Python 3.12+ na raiz do repositório. Usar banco MNEMOS autorizado; em dúvida, criar banco experimental separado.

Revisar os seis relatórios arquivados, reexecutar qualificações independentes, registrar recibos e executar checkpoint:

```powershell
python -m atlas.worlds.invention_lab --directory docs/research --db nexus-meta.sqlite3 --receipt nexus-review.json --probe-local
```

Reproduzir integralmente as seis baterias em uma pasta nova (mesmos seeds; nova execução não constitui confirmação independente adicional):

```powershell
python -m atlas.worlds.invention_lab --directory nexus-new-run --db nexus-meta.sqlite3 --receipt nexus-new-run-receipt.json --reproduce --probe-local
```

O orquestrador verifica configuração dos relatórios, calcula seus digests, reexecuta os gates, mantém registro dos resultados em SQLite, e verifica idempotência do checkpoint. A revisão dos arquivos arquivados **não** é nova execução de todos os benchmarks. A reprodução não sobrescreve relatórios existentes. O arquivo de recibo produzido nesta entrega corresponde ao modo de revisão, com todos os 10 rejeitados e probe local indisponível.

Para retomada incremental:

```powershell
python -m atlas.worlds.invention --db nexus-meta.sqlite3 --seed 201219 --condition shift --mode adaptive --cycles 2
python -m atlas.worlds.invention --db nexus-meta.sqlite3 --seed 201219 --condition shift --mode adaptive --cycles 6
python -m atlas.worlds.invention_registry --db nexus-meta.sqlite3
```

Os checkpoints são imutáveis, íntegros e transacionais por ciclo. A aprendizagem no motor inventivo retoma ciclos da mesma campanha; não altera automaticamente os pesos de outros motores do NEXUS nem aprende indefinidamente entre campanhas. O registro guarda feedback privado e validações compartilhadas, sem holdout compartilhado.

### Conectar Ollama e Qdrant

Os endpoints 127.0.0.1:11434 e 127.0.0.1:6333 responderam conexão recusada **no executor atual**, não no Windows do Gabriel. Não foi realizada uma inferência real com Ollama nem busca real com Qdrant nesta entrega; testes unitários usam APIs simuladas. Reusar o conector v0.19 no computador autorizado:

```powershell
.\scripts\Conectar-NEXUS.ps1 -Database "nexus-meta.sqlite3"
.\scripts\Conectar-NEXUS.ps1 -Database "nexus-meta.sqlite3" -Sync
ollama list
python -m atlas.worlds.invention_local --db nexus-meta.sqlite3 --actor A --task photon --model NOME_DO_MODELO_LOCAL
```

Substituir NOME_DO_MODELO_LOCAL pelo modelo generativo local instalado (não embeddinggemma, que é modelo de embeddings). Se não estiver instalado, Gabriel decide qual baixar; não há download automático. O conector de geração usa /api/tags e /api/generate com JSON estruturado (documentação oficial: https://docs.ollama.com/api/generate), verifica digest local e impede modelos remotos, reidrata referências do índice no catálogo SQLite e passa somente notas catalogadas, não memórias privadas. Sem execução de código sugerido, ferramentas ou envio externo. O modelo fornece uma candidata não confiável que entra na mesma avaliação, sem garantia de inovação ou qualidade. Nenhuma alteração em Render, app, site, API, recursos ou permissões do ATLAS.

## Decisão e próximos marcos verificáveis

1. Manter os mecanismos ponderados protegidos como controle de referência, não promover as invenções que falharam.
2. Investigar seleção dependente do domínio/complexidade e orçamento adaptativo com novo holdout; ampliar os geradores sem reutilizar o teste.
3. Conectar os serviços locais, comparar RAG semântico vs grafo/lexical com fontes reais e testar propostas do modelo local em sementes novas.
4. Validar o instrumento de dois canais em dados físicos de referência conhecida, fixar FPR/sensibilidade e custo antes de inferir biocomunicação.
5. Encaminhar ao ATLAS como recurso experimental somente componentes cujo recibo preserve proveniência, limites, resultado e revisão. As métricas sintéticas não representam desempenho de produção.
