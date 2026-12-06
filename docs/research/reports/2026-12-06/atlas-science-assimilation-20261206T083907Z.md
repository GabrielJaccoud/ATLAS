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

## Adendo de validação

CI inicial Python/lint/API/Vite passou. Ingestão do pacote inicial confirmada pelo workflow 47628999477. Replay completo dos 322 pacotes, 130 registros e 120 identidades no baseline. A primeira versão agrupava indevidamente feeds mutáveis e relatórios multi-hipótese; após correção, 114 identidades, 16 duplicações, seis agrupamentos adicionais vs baseline, zero conflitos detectados. Sete testes locais passaram; CI da revisão pendente. Commit de revisão: 0314c37c25199e3406df09c06afa11c7edb5153e. Validação física e publicação em produção pendentes.

## Verificações finais

- CI da revisão: sucesso (push 47629245458 e PR 47629248951).
- Build Android debug da revisão: sucesso, artefato atlas-1.9-android-debug, workflow 47629248962.
- Ingestão da revisão JSON: sucesso, workflow 47629287571.
- PR #17 aberto, pronto para revisão; merge e deploy não executados. Render exige confirmação de workspace antes de verificar a branch de produção. Sem validação instrumental física.
- Fechamento e Ciência Interna receberam continuidade explícita do PR, sem criar novas rotinas.
