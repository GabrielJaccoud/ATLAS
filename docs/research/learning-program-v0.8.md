# ATLAS NEXUS v0.8 — Aprendizagem recíproca e inteligência relacional
Data: 2026-12-23. Continuação de Díade v0.7.

## Individualidade, fonte comum e escopo
A e B continuam sendo duas instâncias completas de `SocialOrganism`, com as mesmas estruturas da v0.7, não duas cópias de uma memória única. Cada um possui 18 populações de nove regiões neurais, estados fisiológicos e neuroendócrinos, memória individual, 7 corpos conceituais × 7 níveis × 7 subníveis = 343 estados principais. Taxonomia padrão do modelo: físico, duplo etérico, astral, mental inferior, superior, búdico, átmico. A configuração integral mantém 7 redes de cordões de 343 células por indivíduo, com seis observadores internos auxiliares: dois organismos completos, 36 populações neurais, 686 estados principais e 4.802 células na camada adicional de cordões. Não são medidas de corpos não físicos.

A fonte e cada indivíduo compartilham o mesmo esquema imutável de capacidades: perceber, lembrar, aprender, solicitar, oferecer, verificar, rejeitar e cooperar. Isso operacionaliza a ideia de potencial comum com realização individual diferente: ter acesso ao protocolo ou ao arquivo não equivale a dominar a habilidade. A fonte é um barramento/armazém clássico endereçado, com dois ticks de atraso, e uma influência escalar anterior na camada virtual de cordões. A/B não compartilham objetos mutáveis de memória privada. `LearningPair` preserva os dois estados fisiológicos por toda a experiência, com resets explícitos apenas de sensores, alvo e prior transitório ao mudar o contexto; energia e créditos materiais permanecem contabilizados.

## Aprendizagem efetiva
Tarefas A e B são famílias de sensores sintéticos com diferentes ruído e polaridade, não fornecidos ao estimador. Cada organismo se especializa no seu contexto.
1. 120 experiências locais de especialização, com feedback do resultado somente após a ação/percepção.
2. Cada sujeito pode oferecer seu modelo, pedir ajuda, relatar estados internos, responder a pedidos e emitir novos registros espontâneos quando incerto. Mensagens têm texto estruturado, identidade, contexto, linhagem e instante. Não há turnos fixos de diálogo nem assimilação por ordem de chegada; o agente usa políticas programadas, não linguagem livre ou intenção consciente.
3. 16 experiências locais em outra especialidade, com feedback. O modelo aprendido é um vetor de verossimilhanças Beta(2,2): r_i=(acertos_i+2)/(n+4). O doador transmite estatísticas suficientes e linhagem imutável, nunca os rótulos dos testes do receptor nem seu diário privado.
4. 40 novas experiências locais de verificação, rotuladas pelo avaliador somente para comparar modelos (não usadas para ajustar as estatísticas). Modelo local versus candidato r_i=(acertos_locais+acertos_doador+2)/(n_local+n_doador+4). Aceitar apenas se Brier melhorar >0,001 e log-loss não piorar >0,005. Aceitação ou rejeição com valores de verificação retorna ao outro como crítica; não é tomada como evidência independente. Linhagens repetidas são deduplicadas, conflito de conteúdo com a mesma linhagem é rejeitado.
5. 60 instantes de retenção da própria especialidade, sem feedback; a comunicação continua para receber a crítica. Depois, corte deliberado da fonte no tick 236 e 60 instantes inéditos na especialidade do outro, sem feedback, mensagens ou ajuste. O modelo validado comanda o posterior do guardião em tempo real, que integra atenção, fisiologia e ação. O replay causal das mesmas observações com modelos local/absorção cega/validado permite comparação contrafactual. O benchmark primário desativa os seis observadores internos e o reforço de células locais para isolar a transferência de habilidade, usando três sensores em igualdade de hardware. A configuração integral é exercitada separadamente; mantém observadores internos auxiliares durante a retenção, não comunicação com o outro indivíduo.

A capacidade adquirida é registrada em memória de habilidades separada. A memória de experiências próprias permanece inalterada da verificação à retenção (fingerprint). Não confundir estabilidade do arquivo local com imutabilidade fisiológica: os estados continuam evoluindo. A fonte transporta propostas, não decide o conteúdo da memória individual. A livre iniciativa é implementada dentro do espaço de mensagens e regras da simulação; não é conversa livre por LLM ou livre-arbítrio.

## Resultados de duas famílias de sementes
16 sementes por cenário (8 do piloto/benchmark, 8 inéditas 14.310.019+1.019*i), 3 cenários × 16 = 48 execuções de díades, 28.416 ticks dos organismos. Cada teste de retenção tem 60 instantes por agente. Os modos contrafactuais compartilham observações de teste; não são execuções independentes. A regra de aceitação foi fixada antes da família inédita. Os números devem ser interpretados como simulação de evidências e transferência de parâmetros, não generalização biológica.

| Conjunto e agente | Brier apenas local | Brier validado após corte | Redução | Propostas aceitas |
|---|---:|---:|---:|---:|
| original A | .107018 | .088717 | 17,10% | 8/8 |
| original B | .054661 | .048618 | 11,05% | 5/8 |
| inédito A | .119838 | .070572 | 41,11% | 7/8 |
| inédito B | .074244 | .066905 | 9,89% | 4/8 |

Aceitas 24/32 propostas compatíveis, 18 ganhos individuais e 6 perdas no teste de retenção entre as propostas aceitas; 8 não incorporadas. Verificação com amostra limitada não assegura ganho fora da amostra. A intenção é qualificar capacidade, não prometer zero erro.

| Cenário inédito | A local / cego / validado | B local / cego / validado | Aceitas |
|---|---:|---:|---:|
| instrumentos incompatíveis | .11020 / .65842 / .11020 | .07342 / .74185 / .07342 | 0/16 |
| proposta alterada | .11984 / .67924 / .11984 | .07424 / .74342 / .07424 | 0/16 |

64 propostas incompatíveis ou corrompidas (duas famílias, dois cenários, dois sujeitos) rejeitadas; o modo validado preservou o modelo local, não adquiriu um detector universal de desinformação. A absorção cega falha muito quando a polaridade muda. Memória individual preservada nos 48 pares. As respostas do outro são registradas, não contadas como nova experiência rotulada.

## Transferência de experiências latentes
Experimento isolado `latent_learning.py`: duas malhas CordNetwork de 343 células, perturbação sintética em gateways de corpos, leitura ruidosa de sete coordenadas, aprendizagem de protótipos de estado. Cada doador tem 96 experiências, receptor 8 locais, 32 de verificação e 64 de retenção. Um canal controlado entrega o protótipo depois de 2 ticks e é cortado antes do teste. Dois sentidos, 8 sementes e dois cenários = 32 transferências. O experimento é um controle mecanístico, não duas novas instâncias fisiológicas completas.
- Coordenadas compatíveis: 15/16 propostas aceitas; Brier local .032753 → validado .015743 (~51,9% de redução); acurácia .96094 → .97949.
- Coordenadas trocadas: 0/16 aceitas; assimilação cega Brier .953746 vs local .029479; guardião preservou .029479.
Os estados descritos como anímicos/interdimensionais/espirituais são variáveis internas e registros conceituais. O teste demonstra identificação e transferência de padrão gerado computacionalmente, não medição de alma, entidades, comunicação paranormal, fonte divina ou sobrevivência da consciência.

## Fundamentação e futura hipótese dos conjuntos
- Helena P. Blavatsky, *The Secret Doctrine*, vol. 1, Stanza VII, p. 213: enumera sete poderes esotéricos dentro de doze grandes ordens, não estabelece nessa passagem uma regra de doze ou catorze fractais por espírito. https://theosociety.org/pasadena/sd/sd1-1-11.htm . Os conceitos de hierarquia e individualidade inspiram a topologia. Conservar as alternativas 12 e 14 como número futuro de ramos por individuação, sem atribuição textual não verificada e sem criar organismos adicionais nesta versão (pedido de Gabriel).
- A referência do spin é a versão de David Bohm do experimento EPR e as desigualdades de John Bell (1964). O singlete exibe anticorrelação para eixos iguais e correlação dependente dos ângulos; não expressa que todas as propriedades são idênticas ou autoriza transportar mensagens arbitrárias entre pontos distantes. https://plato.stanford.edu/entries/bell-theorem/ . O controle de não sinalização da v0.6 continua aplicável; o transporte NEXUS é clássico e tem latência.
- A ideia de uma individuação portar atributos da fonte é uma analogia organizacional (capacidades comuns, informação particular adquirida), não propriedade estabelecida de neutrinos ou condensação de dimensões físicas.
- Experiências internas podem ser narradas e catalogadas, mas informação externa exige proveniência, validação e controle. A topologia é uma entidade computacional implementada em hardware, não prova de uma nova dimensão física.

## Execução e rastreabilidade
```sh
python -m atlas.worlds.learning --full --output aprendizado.json
python -m atlas.worlds.learning --benchmark --repeats 8 --output benchmark.json
python -m atlas.worlds.learning --benchmark --repeats 8 --seed-base 14310019 --output holdout.json
python -m atlas.worlds.latent_learning --repeats 8 --output latente.json
python -m unittest discover -s tests/unit -q
node --test tests/nexus/*.test.cjs
```
`learning-pilot-v0.8.json` preserva a primeira bateria, antes da correção do relógio e das iniciativas espontâneas. Os benchmarks finais repetem as sementes originais com relógio contínuo e usam outra família inédita; nenhuma alteração da regra de aceitação baseada no resultado do piloto. O experimento de protótipos é separado e tem suas sementes próprias. O painel reproduz o traço arquivado e as métricas. Não há execução permanente dentro do ChatGPT; a rotina Ciência Interna acompanha a pesquisa. Sem produção, backend ou validação externa.

## Próximas linhas
Testar aprendizagem contínua com mudança de ambiente e esquecimento controlado, revisão recíproca com propostas iterativas e novas verificações independentes, especializações adquiridas em tarefas com recompensa, aprendizado sem rótulo, calibração de confiança, memória particionada com consentimento, transferência federada com privacidade, custos energéticos e de comunicação, controles de correlação e medições instrumentais. Comparar 12/14 ramos apenas numa fase futura, com orçamento igual e sem interpretar número tradicional como resultado físico.
