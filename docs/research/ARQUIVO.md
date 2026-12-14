# Arquivo de pesquisa do ATLAS: operação sem backend

Estado em 14 de dezembro de 2026: GitHub preserva o histórico de pesquisa, mas não substitui a API nem o banco de produção. A importação externa foi pausada em [Research Intake](../../.github/workflows/research-intake.yml). Nenhum recurso do Render foi apagado ou contratado nesta transição.

## O que está preservado

- [Relatórios Markdown](reports/) e [pacotes JSON](intake/) ficam na branch atlas-research-data, com o histórico de commits mantido.
- O inventário antes desta recuperação tinha 455 relatórios Markdown e 456 pacotes JSON com identificadores únicos. Dois pacotes antigos referenciam o mesmo relatório, portanto as contagens não são iguais.
- Foram recuperados mais 26 relatórios e 26 pacotes a partir das edições disponíveis, sem alterar os arquivos anteriores.
- O [código operacional](https://github.com/GabrielJaccoud/ATLAS/tree/atlas-1.9-possible-worlds) continua versionado. Arquivar não é publicar o app ou a API.
- Este inventário não é uma cópia do Postgres: não cobre dados que só estavam naquele banco. Não foi possível exportar o banco suspenso. O repositório é público; não deve receber dumps, chaves, sessões ou dados pessoais.

## Edições recuperadas

- [atlas-vigilancia-critica-20261214T084235Z](intake/atlas-vigilancia-critica-20261214T084235Z.json)
- [atlas-vigilancia-critica-20261214T134223Z](intake/atlas-vigilancia-critica-20261214T134223Z.json)
- [atlas-vigilancia-critica-20261214T114221Z](intake/atlas-vigilancia-critica-20261214T114221Z.json)
- [atlas-vigilancia-critica-20261214T184221Z](intake/atlas-vigilancia-critica-20261214T184221Z.json)
- [atlas-vigilancia-critica-20261214T194220Z](intake/atlas-vigilancia-critica-20261214T194220Z.json)
- [atlas-vigilancia-critica-20261214T154221Z](intake/atlas-vigilancia-critica-20261214T154221Z.json)
- [atlas-fechamento-estrategico-20261202T215521Z](intake/atlas-fechamento-estrategico-20261202T215521Z.json)
- [atlas-fechamento-estrategico-20261205T220308Z](intake/atlas-fechamento-estrategico-20261205T220308Z.json)
- [atlas-fechamento-estrategico-20261208T220258Z](intake/atlas-fechamento-estrategico-20261208T220258Z.json)
- [atlas-fechamento-estrategico-20261211T215549Z](intake/atlas-fechamento-estrategico-20261211T215549Z.json)
- [atlas-fechamento-estrategico-20261212T220430Z](intake/atlas-fechamento-estrategico-20261212T220430Z.json)
- [atlas-fechamento-estrategico-20261213T220434Z](intake/atlas-fechamento-estrategico-20261213T220434Z.json)
- [atlas-vigilancia-critica-20261214T214220Z](intake/atlas-vigilancia-critica-20261214T214220Z.json)
- [atlas-vigilancia-critica-20261214T224220Z](intake/atlas-vigilancia-critica-20261214T224220Z.json)

- [atlas-ciencia-interna-20261214T180340Z](intake/atlas-ciencia-interna-20261214T180340Z.json)
- [atlas-vigilancia-critica-20261214T124220Z](intake/atlas-vigilancia-critica-20261214T124220Z.json)
- [atlas-vigilancia-critica-20261214T094220Z](intake/atlas-vigilancia-critica-20261214T094220Z.json)
- [atlas-vigilancia-critica-20261214T064220Z](intake/atlas-vigilancia-critica-20261214T064220Z.json)
- [atlas-ciencia-interna-20261211T182538Z](intake/atlas-ciencia-interna-20261211T182538Z.json)
- [atlas-ciencia-interna-20261212T180520Z](intake/atlas-ciencia-interna-20261212T180520Z.json)
- [atlas-radar-matinal-20261206T095630Z](intake/atlas-radar-matinal-20261206T095630Z.json)
- [atlas-radar-matinal-20261207T095723Z](intake/atlas-radar-matinal-20261207T095723Z.json)
- [atlas-fronteira-20261130T183637Z](intake/atlas-fronteira-20261130T183637Z.json)
- [atlas-fronteira-20261206T183927Z](intake/atlas-fronteira-20261206T183927Z.json)
- [atlas-fronteira-20261211T184011Z](intake/atlas-fronteira-20261211T184011Z.json)
- [atlas-fronteira-20261213T190642Z](intake/atlas-fronteira-20261213T190642Z.json)

## Próximas edições e restauração

1. Arquivar cada nova edição com Markdown e JSON em um único commit na branch de pesquisa. Usar batch_id estável; preservar timestamp, produtor e report_path, inclusive para edições sem achados. Registrar o commit; não declarar ingestão na API.
2. Ao escolher um backend, validar persistência, autenticação e limites. Importar em teste a partir de um commit fixo, preservando os identificadores. Não reaplicar pacotes já presentes.
3. Comparar total de pacotes únicos, referências a relatórios, amostras do conteúdo e estado dos pacotes sem achados. Verificar o segundo processamento com o mesmo identificador antes de liberar a carga completa.
4. Só religar a ingestão depois de validar o novo backend, a carga de teste, o controle de revisões e a recuperação. Manter o GitHub como arquivo independente.
