# ATLAS Vigilância Crítica — auditoria de decisão adaptativa e revisão independente

- Edição: 2026-12-15T16:30:07Z (UTC), pesquisa civil interna solicitada diretamente.
- Modo: arquivo GitHub, sem backend; nenhuma alteração na branch operacional, permissões, site ou app.
- Baseline fixado: [084c06a6c0dc3f51c728b12abf29cc2d60a000a7](https://github.com/GabrielJaccoud/ATLAS/commit/084c06a6c0dc3f51c728b12abf29cc2d60a000a7).
- ID de capacidade já existente: RIA/decisão adaptativa (proposta de refinamento da capacidade, não novo módulo operacional).
- Arquivo de referência: [ARQUIVO.md](https://github.com/GabrielJaccoud/ATLAS/blob/atlas-research-data/docs/research/ARQUIVO.md).

## Inventário e contexto

Foram lidos os módulos `atlas/research/adaptive_decision.py` (baseline A), `atlas/adaptive_decision_experimental.py` (baseline B), `atlas/research/evidence_consistency.py`, `atlas/research/source_identity.py`, os testes de decisão e consistência, o backlog e a documentação científica. A árvore operacional retornou 204 entradas sem truncamento; a árvore do arquivo 1.026 entradas sem truncamento no momento da consulta. Não foi reavaliado todo o corpus de achados. O módulo de coerência já separa modalidade, escopo, versão, tempo e procedência; a biblioteca científica já registra replay histórico de identidade de 322 pacotes e seis agrupamentos adicionais, sem rótulo independente de precisão. Evitamos recriar essas funções. A presente execução enfocou a política adaptativa existente, não busca de novas tecnologias externas; nenhum DOI ou hipótese externa foi criado.

## Apuração ativa: mecanismo e falhas reproduzidas

Os baselines transformam razão de verossimilhança (LR) em contribuição logarítmica ponderada pela confiabilidade, agregam uma contribuição por origem e computam uma estimativa. A regra A exige dois grupos declarados, mas conta grupos neutros, fontes com peso zero e grupos contraditórios; também admite NaN no custo de falso alarme e infinito no custo de atraso. A regra B valida custos finitos, identifica conflitos, mas não exige corroboração para encaminhar alerta. Ambas são heurísticas não calibradas, não provas de verdade. Etiquetas de grupo não garantem independência; uma fonte repetida não é outra observação.

Triagem: hipótese nula H0 = a alteração não reduz a perda observável em dados externos cronológicos com rótulos independentes; H1 = melhor triagem sem sacrificar cobertura, com custo aceitável. Hipóteses concorrentes: artefato de fonte duplicada; uma origem forte verdadeira; erro de medição; conflito real; seleção/viés. Pré-promoção: manter origens, data de disponibilidade, escopo, versões e divergências; congelar custo e horizonte; testar sem vazamento temporal.

## Teste executado e resultados

Python 3.12.16, biblioteca padrão, sem instalação ou acesso externo. Comparação das funções reais obtidas do commit fixado. 20 verificações do script passaram (inclui uma verificação agrupada de 8 casos da segunda variante). Não executamos a suíte pytest do repositório (dependência ausente), CI integral, API nem dados/sensores físicos.

| Caso sintético | A | B | C1 (duas origens positivas verificadas) | C2 (triagem diferenciada) |
|---|---|---|---|---|
| Uma forte + uma neutra | revisão alerta | revisão alerta | monitorar | revisão de uma origem |
| Segunda fonte com confiabilidade zero | revisão alerta | revisão alerta | monitorar | revisão de uma origem |
| Dez cópias da mesma origem | monitorar | revisão alerta | monitorar | revisão de uma origem |
| Duas origens positivas | revisão alerta | revisão alerta | revisão alerta | revisão alerta |
| Conflito no mesmo grupo + evidência forte | revisão alerta | revisão | revisão | revisão |
| Segunda origem não verificada | revisão alerta | revisão alerta | revisão | revisão |
| Origem contrária e uma favorável, prior elevado | revisão alerta | revisão alerta | monitorar | revisão de uma origem |
| Sem evidência, prior elevado | monitorar | revisão alerta | monitorar | monitorar |

C1 e C2 preservam as contribuições conhecidas, não multiplicam duplicatas, descontam grupo conflitante, não consideram grupo informativamente neutro como apoio e bloqueiam entradas não finitas. C2 separa sinal de uma origem de corroboração. A classificação de independência continua sendo fornecida por uma pessoa/curadoria: o algoritmo não a infere. Nenhum aviso foi enviado.

### Simulação controlada, 60.000 casos (20.000 por cenário; sementes 20261215–20261217)

Evento binário artificial, prior 0,25; custo ilustrativo de falso positivo = 4, omissão = 1. Sensibilidade/taxa de falso positivo sintéticas: cenário 1 (0,90/0,05 mais dois grupos 0,5/0,5); cenário 2 (três grupos 0,75/0,15); cenário 3 (três grupos 0,90/0,05). Condicionalmente independentes por construção. Mesmos casos para todas as políticas. Perda hipotética por caso = (4 FP + FN)/N. Não é custo real de trabalho humano e não inclui atraso.

| Cenário | A e B | C1 (alerta revisão) | C2 (qualquer revisão) | C2 (corroboração) |
|---|---:|---:|---:|---:|
| Uma forte + duas neutras | 0,17100 | 0,24425 | 0,17100 | 0,24425 |
| Três moderadas | 0,15325 | 0,15325 | 0,15325 | 0,15325 |
| Três fortes | 0,02910 | 0,02910 | 0,02910 | 0,02910 |

Resultado negativo importante: C1 piora a perda simulada em 42,84% no primeiro cenário, omitindo 4.885 eventos (recall zero) ante 500 omissões e 730 falsos positivos nos baselines. C2 recupera a cobertura de revisão (4.385 verdadeiros positivos e 730 casos negativos sinalizados) sem rotular sinais de uma origem como corroborados. Não reduz a perda dos baselines nesses cenários. Brier (erro quadrático probabilístico) é igual nos três modelos por cenário, aproximadamente 0,055451, 0,065788 e 0,011467 respectivamente; não há ganho de calibração. O objetivo é a distinção operacional de estado da evidência, não desempenho empírico. Simulações não substituem histórico rotulado; independência e LR são concedidos pelo gerador e não aprendidos. Os resultados detalhados incluem matriz de confusão.

## RIA — registro de evolução, não promoção

- Capacidade: aprimoramento da decisão adaptativa já existente. C1 não deve substituir a política; C2 é proposta experimental para avaliação. Nenhuma revisão de crença sobre fenômenos físicos/anímicos.
- Fórmulas e premissas: log-odds = log(p/(1-p)) + soma das contribuições representativas de origens verificadas; contribuição = confiabilidade × log(LR); grupos conflitantes excluídos e marcados. Limiar de perda imediata C_FA/(C_FA+C_OM). Atraso separado como custo; limite superior do valor de informação perfeita = min((1-p)C_FA, p C_OM). O valor de informação real requer estimar informação e tempo. A lógica de duas origens é política de classificação/revisão, não requisito universal da ciência.
- Gate: replay cronológico de eventos reais previamente rotulados; comparar curvas de precisão/recall, perda sensível ao custo, Brier, latência e carga humana. Segregar eventos e origens entre desenvolvimento e validação; incluir fontes únicas confiáveis, contradições, duplicatas, dados ausentes e eventos não ocorridos. Critério de conclusão: perda externa menor que melhor baseline com intervalo de incerteza, cobertura mínima e custo de revisão aceitos previamente por humano. Sem alegação de ganho operacional.
- Custo: teste local sem serviços pagos; custo de curadoria/histórico/revisão desconhecido. Dependências: Python stdlib, dois baselines no SHA fixo, rótulos, tempo de disponibilidade, agrupamento independente realmente verificado e custos por domínio.
- Compatibilidade: mesma representação log-LR dos módulos existentes, mas retorno de C2 possui estado adicional; exigiria adaptar consumidores e tests antes de qualquer integração. Segurança: sem ações externas; não inferir independência de nomes distintos, validar dados não finitos e manter escopo/tempo.
- Rollback: não houve código operacional integrado; versão experimental arquivada pode simplesmente não ser importada. Eventual integração futura via alteração isolada reversível, sem migração e com histórico preservado.
- Programa Anímico–Parapsicológico: preservado; H0 chance/artefato para ensaios psi, controles cegos, pré-registro e replicação independente permanecem requisitos. Nenhuma hipótese psi/UAP elevada nesta execução.

## Revisão independente com Claude — proposta para Gabriel

O GitHub deve ser fonte compartilhada de verdade, não dois agentes gravando simultaneamente na mesma branch. Claude pode ler repositórios e arquivos em chats/projetos (documentação oficial: https://support.claude.com/en/articles/10167454-use-the-github-integration). Recomendo revisão adversarial inicialmente somente leitura; Claude registra contraexemplos, código/testes ausentes, efeitos colaterais e limitações, e o ATLAS conserva relatório, decisões e resolução. Se futuramente autorizado, propostas via PR (pull request) em branch isolada, com um responsável por consolidação, testes, revisão humana, aprovação explícita e rollback. Dois modelos podem compartilhar fontes/erros: concordância não equivale a replicação. Não alterar permissões, instalar integração, acionar Claude ou autorizar custos nesta sessão. Não enviar dados privados a serviços externos; nunca usar tokens ou credenciais em arquivos públicos.

Prompt sugerido: "Revise o commit de pesquisa indicado e os baselines fixados; procure contraexemplos, vieses, dependência de fontes e riscos de regressão. Reexecute o script localmente, compare resultados; não faça deploy, não altere permissões, não escreva na branch compartilhada e não promova código. Entregue revisão com achados, testes, gravidade, evidência e recomendações reversíveis."

## Artefatos e reprodução

- Script: [benchmark.py](../../experiments/atlas-vigilancia-critica-20261215T163007Z/benchmark.py)
- Saída integral: [results.json](../../experiments/atlas-vigilancia-critica-20261215T163007Z/results.json)
- Reexecutar com Python 3.12 em checkout isolado do SHA operacional, `python benchmark.py /caminho/checkout`. Sem network.
- SHA-256 baseline A: 129551950cde6e2751a68b571cb688fd8f1456624170d1c136e73824a2d087c7
- SHA-256 baseline B: fbb9f7e23f516bd31da286ec59b5df9a4a25e72d8c537823e0b9f04dc26ab388
- SHA-256 script: 3c402200e78ad5bb8fee6b413b0692f4d01b8ec1ed860c71f56a78837793f532
- SHA-256 resultados: e7a3c89af985262ea596361cfdf79f01116d3dbb00faffcfb4a6e9434d0570c6

Glossário: LR = razão de verossimilhança; prior = probabilidade anterior; posterior/score = estimativa condicional (neste caso heurística); H0 = hipótese nula; RIA = regra de investigação/assimilação; Brier = média de (p−y)²; PR = proposta de alteração revisável; CI = integração contínua. ASAS/ZAZA empregados como orientação qualitativa de hipóteses concorrentes, consequências e revisão; não alegada execução de motores.

Arquivo-only: intake sem achados externos; mantém referência à pesquisa interna. A inspeção do workflow confirmou que o job de ingestão contém condição sempre falsa; não se consultou Render nem o ATLAS API. A entrega operacional permanece em espera.
