# NEXUS 0.17 META — Aprender a aprender

**Data:** 25/12/2026. Linha experimental, não substitui HABITAT v0.16 nem promove novos modelos ao ATLAS operacional.

## Objetivo e arquitetura

Aion, Sophia e os 24 fractais mantêm os identificadores, modelos individuais e regras da Fonte de HABITAT. São 26 identidades computacionais e oito domínios de tarefas sintéticas (gravidade, eletricidade, elasticidade, térmica, óptica, magnetismo, cinética, ondas). O objetivo é medir metacognição funcional, não atribuir experiência subjetiva ou equivalência fisiológica a esses módulos.

A cada ciclo, a identidade identifica áreas desconhecidas ou com risco, realiza diagnóstico independente, escolhe entre refinamento, exploração, memória de estruturas e sugestões de pares, treina quatro estruturas da gramática finita, seleciona uma e aceita a alteração apenas quando há ganho em seleção e confirmação. Em vez de um alerta binário, estima risco e classifica habilidades em estável / verificar / aprender. Dados antigos perdem força; um desacordo com a heurística conservadora do v0.16 obriga verificação. A estimativa probabilística é heurística, calibrada em cinco faixas por identidade com resultados diagnósticos anteriores, não um intervalo de confiança exato.

Em META coletivo os métodos viajam como recibos de experiência: contexto, ator, domínio, ciclo, estratégia, recompensa normalizada e resultado. Falhas têm recompensa zero. Origem repetida conta uma vez, conflitos são isolados, promoção de candidato exige pelo menos quatro identidades de ambas as famílias, ganhos em ambas, média por identidade e janela de oito ciclos. O receptor não conta seus próprios recibos como evidência externa; usa no máximo duas pseudo-observações de peso e precisa experimentar novamente. A escolha não concede acesso aos dados privados nem coeficientes alheios. O catálogo contém candidatos elegíveis na janela corrente, não uma recomendação permanente. Recibos são rastreáveis por hash, não autenticação criptográfica de terceiros. A participação de múltiplos atores no mesmo simulador não equivale a replicação física independente.

Cada estudo tem 36 medições: 8 diagnóstico, 8 treinamento, 8 seleção, 12 confirmação. HABITAT v0.16 utiliza 12/12/12 sem diagnóstico. Ambas as arquiteturas têm o mesmo orçamento de estudos, observações e candidatos; as entradas de teste são comuns a todas e não são enviadas aos aprendizes. Os novos grupos possuem dados de diagnóstico, seleção e confirmação separados. A confirmação participa da aceitação e por isso não é usada como avaliação final imparcial. A métrica final usa 12 amostras novas e noiseless por identidade e domínio, em faixa mais ampla.

## Estado persistente

`meta_state` em SQLite/MNEMOS mantém checkpoints append-only com digest. O modo experimental e contexto não podem mudar em retomada. O modo `--inherit-habitat` lê checkpoint v0.16 verificado, preserva sua tabela, os modelos, histórico e identidades e reinicia a calibração, que usava outra escala/faixa de observação. Estatísticas de seleção de estruturas usam nova unidade e começam vazias; a anterior permanece arquivada no checkpoint ancestral. Nenhum banco real do PC de Gabriel foi migrado nesta execução. Não há acesso externo, mudança de permissões, execução arbitrária de ferramentas, instalação ou publicação em produção.

Exemplo local (desde a raiz do repositório, Python 3.12+):

```sh
python -m atlas.worlds.metanexus --db nexus-meta.sqlite3 --steps 4
python -m atlas.worlds.metanexus --db nexus-meta.sqlite3 --steps 4
python -m unittest discover -s tests/unit -p test_metanexus.py
python -m atlas.worlds.metanexus_benchmark --seed 172501 --output pilot.json
python -m atlas.worlds.metanexus_benchmark --seed 17259931 --output confirmation.json
```

Para herdar, use o caminho de uma base HABITAT conhecida (idealmente uma cópia), `--inherit-habitat` e a mesma semente, regime e cenário do checkpoint. O contador começa em -1; primeiro ciclo é 0.

## Desenho e resultados

Quatro braços: HABITAT cooperativo v0.16, META diagnóstico com rotação fixa, META com seleção adaptativa individual, META completo com evidência coletiva. Cada bateria tem 18 sessões por braço (3 sementes × 3 regimes × 2 cenários), 12 ciclos por sessão: 72 sessões por bateria, 144 somadas, 359.424 previsões finais (não são observações estatisticamente independentes). Cada braço por bateria consumiu 4.878 estudos, 175.608 tentativas de medição, 19.512 candidatos e 44.928 previsões finais. O cenário shift muda um coeficiente no ciclo 6.

A primeira exploração de desenvolvimento (arquivada separadamente, sem guarda conservadora) detectou falsa tranquilização. A guarda foi introduzida antes da repetição do piloto e da bateria de confirmação; não houve ajuste de método com base na confirmação. Sementes piloto 172501 e confirmação 17259931, com três clusters por bateria. Intervalos bootstrap por cluster são exploratórios e não sustentam inferência forte com apenas três sementes.

| Braço | MSE piloto | MSE confirmação | Brier confirmação | Cobertura de triagem dos déficits reais (micro, confirmação) | Falsos alertas definitivos (confirmação) |
|---|---:|---:|---:|---:|---:|
| HABITAT v0.16 | .0032364 | .0033415 | .489850 | 96,81% | 1821 |
| Diagnóstico | .0035131 | .0034995 | .101861 | 98,74% | 3 |
| Individual adaptativo | .0037682 | .003517 | .099146 | 96,79% | 4 |
| Coletivo adaptativo | .0037071 | .003598 | .102191 | 96,06% | 4 |

Brier menor é melhor, mas v0.16 utiliza rótulos duros 0/1 como pontuação; a comparação favorece abstinência/probabilidades. Mesmo a previsão de prevalência constante conhecida a posteriori (referência não operacional) fica perto do Brier de META. A queda de alertas definitivos não é queda equivalente de carga: 72,60% das 3.744 avaliações de pares finais do coletivo foram marcadas para verificar; 15 dos 381 déficits reais ficaram sem encaminhamento; apenas 1 reconhecido diretamente como aprender (4 falsos alertas e 1 verdadeiro). O diagnóstico fixo teve melhor triagem em confirmação. Todas as 208 combinações de habilidades por sessão foram visitadas.

O piloto sugeriu ganho coletivo de MSE de 1,62% sobre o braço individual. Na confirmação houve reversão: +2,30% de MSE (pior) e +7,68% versus HABITAT. A priorização recebida alterou 686 decisões no piloto e 748 na confirmação, das quais 587 e 681 passaram nas validações locais; são promoções observadas, não contrafactual causal de ganho. As estratégias agrupadas por estado (não por domínio ou fase de mudança) podem transferir mal. O tempo médio por sessão na confirmação foi ~0,68 s coletivo versus ~0,36 s individual no ambiente desta execução, não um benchmark de hardware.

**Decisão:** conservar a nova capacidade de metacognição, memória e recibos como componente experimental; não substituir o motor de produção nem declarar superioridade da inteligência coletiva. Os resultados negativos devem informar a próxima versão, que testará (1) transferência condicionada a domínio, fase, lacunas e incerteza, com amostragem protegida; (2) separação do diagnóstico prévio e estimativa pós-promoção contra dados realmente novos; (3) política de custo de verificação versus erro; (4) comparação com estratégia fixa, referência simples probabilística e HABITAT, com mais sementes, cenários e tamanho de efeito mínimo predefinido. As linhas de consciência, biocomunicação e projeções permanecem no registro de pesquisa e requerem instrumentos/dados próprios; este experimento não testa alegações físicas ou espirituais.

## Arquivos de evidência

- `metanexus-development-v0.17.json`: piloto exploratório antes da guarda (não confirmação).
- `metanexus-pilot-v0.17.json`: piloto revisado.
- `metanexus-confirmation-v0.17.json`: confirmação com sementes diferentes.
- `tests/unit/test_metanexus.py`: seis testes de estados, independência de amostras, orçamento, integridade, deduplicação/conflito, retomada/herança.

Manter circulação de conhecimento experimental via MNEMOS, triagem da Fonte e fila de pesquisa ATLAS. Ollama, Qdrant, fontes científicas e instrumentos reais continuam relações externas futuras e não foram conectados nesta rodada.
