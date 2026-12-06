# Biblioteca científica operacional v1 — candidato à assimilação

Base: branch atlas-evidence-consistency-v0.1. Não altera autenticação, permissões ou configuração do Render.

## RIA e rastreabilidade
- Identidade global de fontes: DOI, URL conservadora, ID estável ou hash exato como último recurso. Todas as rotinas usam a mesma ingestão; registros originais e observações por pacote são preservados. Conflitos de aliases ficam explícitos, sem exclusão automática. Origem comum não implica independência estatística. A auditoria histórica é somente leitura; não reescreve registros legados.
- Atomicidade: lock transacional PostgreSQL ou SQLite, persistência de achados e pacote na mesma transação. Sem migração destrutiva. Escala: leitura do histórico por lote; indexação materializada é futura se latência medida justificar.
- ASAS: cria cápsula com referências, incertezas, invariantes e plano de revisão por ministério; não executa ações externas nem concede autoridade.
- Biblioteca: ABBA4/8, poder sob viés limitado, separação de intervalos preditivos e calibração linear. Versão e premissas no catálogo, cálculos em endpoint autenticado e interface React compartilhada pelo site/PWA/Capacitor.
- API: GET/POST /research/science-library; GET /research/global-dedup. Endpoint de ingestão e campos anteriores mantidos.
- Benchmark histórico: amostra sistemática de 32 entre 322 pacotes de um commit imutável; 15 registros, 15 identidades pelo método antigo e 15 pelo novo, zero duplicados detectados nessa amostra. Nenhuma demonstração de ganho histórico; testes sintéticos cobrem aliases. Lista de caminhos em science-library-benchmark-v1.json.
- Instrumental: calibração computacional de dois pontos; para qualificação futura, registrar sensor, série, certificado/validade, temperatura, timestamps, valores de referência, incertezas e leituras brutas. Fixar tolerância antes da medição, usar referências independentes de ajuste, replicar em ordem aleatória, guardar deriva e erro máximo. Sucesso: erro e incerteza dentro da tolerância predefinida em todos os pontos de validação; falha: exceder tolerância; inconclusivo: ausência de certificado, repetições ou controle. Nenhum instrumento físico foi medido.
- ABBA4 cancela deriva linear, ABBA8 cancela também quadrática quando equidistante. Não estima incerteza sem replicações. Poder: hipótese normal com erro padrão conhecido; H0 pior viés positivo e H1 pior viés negativo; limiar b+z*SE e poder Phi((efeito-2b)/SE-z). Identificabilidade: intervalos disjuntos condicionados a premissas, sem inferência causal automática.

## Validação e rollback
Seis testes unitários locais passaram; compilação Python passou. Dependências indisponíveis para teste API e build frontend no ambiente local; CI deve executar pytest, ruff e Vite antes de promoção. Teste ponta a ponta adicionado. Não promover até CI e deploy verificados. Rollback por revert do commit/PR; dados já gravados permanecem compatíveis e rastreáveis. Não remover históricos.
