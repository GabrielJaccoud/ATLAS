# ATLAS — Assimilação operacional

Data UTC: 2026-12-06T08:39:07Z

Edição de implementação operacional, sem novas fontes científicas: cinco automações atualizadas; deduplicação global conservadora, biblioteca científica v1, ASAS e API/UI em branch candidata; seis testes locais e compilação passaram; replay histórico 32/322 pacotes, 15 registros e zero duplicados; validação instrumental não executada. CI e promoção pendentes; nenhuma implantação ou ingestão confirmada neste momento.

Commit de código: [212cc011](https://github.com/GabrielJaccoud/ATLAS/commit/212cc01136b0e2482e25f5ec8cafb1586d44d766). PR [#17](https://github.com/GabrielJaccoud/ATLAS/pull/17). 

## Escopo e restrições
- Cinco rotinas existentes atualizadas sem alterar agendas; consolidação às 19h de Brasília.
- DOI e aliases de URL, preservação de observações e conflitos, transação e integração ASAS sem promoção automática.
- ABBA 4/8, poder com viés, intervalos de hipóteses e calibração de dois pontos; versão, premissas e interface compartilhada. Testes matemáticos não são experimento físico.
- Benchmark histórico: 15 achados em 32 pacotes arquivados, nenhuma duplicata, ganho inconclusivo. Não houve novos achados científicos externos: findings vazio.
- Limitações: instalação local de dependências API/Vite bloqueada; CI pendente. Medições físicas e verificação produto final pendentes. Sem modificações de permissões. Rollback por revert.
- Próximos passos: CI, revisar conflitos, verificar branch real de produção e implantação; benchmark instrumental com dados certificados e holdout.
