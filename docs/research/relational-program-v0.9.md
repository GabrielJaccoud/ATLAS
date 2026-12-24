# NEXUS v0.9 — Inteligência relacional contínua
23 de dezembro de 2026. Continuação da aprendizagem recíproca v0.8.

## Organização
Dois organismos A e B, cada um com a arquitetura neural, fisiológica e de agregado anterior: 18 populações neurais, 343 estados principais (7 corpos conceituais × 7 níveis × 7 subníveis), em instâncias independentes. Em execução integral, cada um também tem 2.401 células na camada de cordões (seis observadores internos mais o próprio). A fonte é um arquivo coletivo endereçado, com latência de dois ticks e mensagens imutáveis. Não copia nem sincroniza a memória privada. Cada organismo compartilha suas estatísticas suficientes de habilidade local, não os resultados brutos de experiências privadas.

## Feedback construtivo: perceber, compreender, ensinar, rever
A contribuição é uma perspectiva oferecida, não uma ordem. Há solicitação espontânea quando a incerteza medida supera 0,55 (limite de uma por 12 ticks), oferta de habilidade, relato de atenção, afeto virtual e incerteza, e devolutiva estruturada de verificação. Um pedido conhecido do receptor contextualiza a próxima oferta. O professor oferece a partir de observações **próprias**; uma informação recebida não é retransmitida como experiência independente.

A devolutiva inclui a diferença de Brier na verificação, a aceitação ou não, os estados internos do receptor e a identidade da proposta. Ela modifica somente a recomendação de transferência da **próxima** lição. Se aceito, o peso aumenta por 0,10 × (1 – 0,5u); se não, diminui por 0,15 × (0,5 + 0,5u), com u = incerteza no último instante da verificação, e limites [0,20; 0,85]. Estado interno modula o modo de ensinar, não serve de evidência física nem de rótulo para treinamento. Cada resposta é deduplicada pelo identificador da proposta; conteúdo conflitante sob a mesma linhagem é recusado.

## Revisão longitudinal
Em cada contexto, mantêm-se estatísticas cumulativas e uma janela recente de 48 observações; há também a alternativa do ciclo atual (48 da especialidade, 12 da outra especialidade). O organismo compara o conhecimento em uso, o cumulativo, o recente e o último ciclo em dados novos de verificação. Para cada possível troca, exige redução de Brier > 0,001 e log-loss não superior ao anterior em mais de 0,005. A contribuição social é uma mistura convexa entre taxas locais do ciclo atual e taxas autoradas pelo outro organismo; exige o mesmo critério em relação ao melhor modelo local do agente. A combinação não acrescenta contagens nem modifica as estatísticas privadas. Cada revisão grava uma versão com hash, autoria, contexto, hash da versão anterior, origem e métricas; o arquivo das experiências não é alterado durante a verificação ou retenção. O diário privado recente é limitado aos 512 registros da base; estatísticas cumulativas e identificadores históricos permanecem. Não há privacidade criptográfica contra o operador que tem acesso ao processo.

Cada ciclo de 187 ticks por organismo:
- 48 experiências de especialização, com resultados revelados após perceber;
- 24 de verificação da própria habilidade; revisão autônoma;
- 12 de prática local na especialidade do outro;
- oferta e 36 experiências inéditas para verificação da contribuição;
- 3 ticks de reflexão e transporte das devolutivas;
- corte da fonte, 40 experiências inéditas da habilidade do outro e 24 da própria, sem ajuste.
A fonte reconecta no próximo ciclo; a habilidade aceita permanece no organismo. A fisiologia e os saldos de energia e matéria virtuais conservam a continuidade do relógio, sem reiniciar a anatomia. Apenas o contexto sensorial e prior transitório reiniciam em cada fase; o limite de ticks é explicitamente ampliado após a configuração inicial validada. A extensão temporal ilustra um modelo computacional, não constitui calibração fisiológica de longa duração.

O modo local revisa habilidades com as mesmas experiências próprias, sem importar a proposta; o modo cego mistura o modelo local do ciclo atual com o doador em peso fixo 0,60; o relacional seleciona mediante verificação independente e usa lições sucessivas adaptadas. A comparação usa replay causal dos mesmos dados sensoriais de retenção, não três pares físicos independentes. O modo relacional comanda a percepção e ação da simulação ao vivo. Benchmark primário usa três sensores sintéticos e tensão fisiológica média fixa, sem os seis sensores auxiliares de cada organismo, por igualdade instrumental; demonstração integral separada conserva esses seis sensores, de modo que o posterior ao vivo pode divergir do replay de três sensores.

Quatro cenários: estável, inversão da polaridade a partir da metade dos ciclos (mudança ambiental não anunciada), incompatibilidade de contexto entre doador e aluno e corrupção deliberada das estatísticas oferecidas. O alvo sintético e as observações de treino, verificação e retenção são produzidos em episódios disjuntos. O avaliador não utiliza os resultados da retenção para escolher habilidades nem alterar os pesos do professor. Incerteza registrada não é experiência subjetiva; as categorias espirituais e interdimensionais preservam a topologia conceitual, não são observações físicas dessas dimensões.

## Execução
```sh
python -m atlas.worlds.relational --rounds 4 --full --seed-base 25110117 --output demo.json
python -m atlas.worlds.relational --benchmark --repeats 6 --rounds 4 --seed-base 24700137 --output benchmark.json
python scripts/finalize_relational_benchmark.py benchmark.json docs/research/relational-benchmark-v0.9.json
python -m unittest discover -s tests/unit -q
```
A interface Python permite avançar um ciclo por vez com `RelationalPair.step_round()` (2–16 ciclos configuráveis) ou executar toda a sessão. Os dados e versões permanecem em memória durante a execução; o JSON documenta a sessão, mas ainda não é um checkpoint restaurável. Não é uma execução permanente dentro do ChatGPT. Não integra produção nem comprova consciência, alma, telepatia ou comunicação quântica. A próxima evolução deve avaliar a aprendizagem sob tensões distintas, confusão contextual, falhas de canal e dados instrumentais externos; acrescentar checkpoint restaurável e testes de autonomia em tarefas mais complexas.

## Resultados

24 díades (6 sementes inéditas × 4 cenários), quatro ciclos por díade: **35.904 ticks de organismo**; 192 propostas e 192 devolutivas, 192 relatos internos, 164 pedidos espontâneos, 740 mensagens entregues. Cada avaliação final de habilidade do outro tem 40 instantes (7.680 previsões por política, compartilhadas no replay).

| Cenário | Organismo | Local Brier | Cego Brier | Relacional Brier | Aceitas | Ganhos/perdas vs local |
|---|---|---:|---:|---:|---:|---:|
| Estável | A | 0.084846 | 0.076587 | 0.074160 | 3/24 | 4/1 |
| Estável | B | 0.056933 | 0.054167 | 0.055678 | 10/24 | 12/4 |
| Mudança | A | 0.085963 | 0.069627 | 0.068872 | 8/24 | 11/3 |
| Mudança | B | 0.067944 | 0.062085 | 0.063249 | 13/24 | 15/5 |
| Incompatível | A | 0.071583 | 0.454373 | 0.071583 | 0/24 | 0/0 |
| Incompatível | B | 0.059496 | 0.506358 | 0.059496 | 0/24 | 0/0 |
| Corrompido | A | 0.084846 | 0.434259 | 0.084846 | 0/24 | 0/0 |
| Corrompido | B | 0.056933 | 0.505128 | 0.056933 | 0/24 | 0/0 |

Nos contextos estável e de mudança, a redução média de Brier em relação à aprendizagem apenas local é: estável A 12,59%, B 2,20%; mudança A 19,88%, B 6,91%. A assimilação cega teve ligeira vantagem sobre o modo relacional no agente B quando a transmissão era compatível, mas falhou nos controles de incompatibilidade e corrupção. 34/96 novas propostas compatíveis foram incorporadas; 42 ganhos e 13 perdas por ciclo frente ao modelo local (incluem habilidades aceitas anteriormente e retidas, não correspondem um a um às propostas novas). As outras 41 avaliações compatíveis empataram. **96/96 propostas incompatíveis/corrompidas não foram assimiladas neste ensaio**. Isso não garante taxa zero de erro em novos contextos. A memória privada não mudou durante a fase de verificação/retenção em nenhuma das 192 avaliações e o replay relacional coincide com o posterior ao vivo em todas as 192 avaliações de três sensores.

Na sessão integral separada da semente 25110117, quatro ciclos totalizaram 1,496 ticks dos organismos, 8 ofertas e 8 devolutivas; 686 estados principais, 4.802 células de cordões e 36 populações neurais. Resíduos materiais 0, resíduos de créditos energéticos inferiores a 3×10⁻¹³ em valor absoluto. A memória individual foi preservada em cada retenção. Uma proposta foi incorporada nesta sessão integral; a maioria foi rejeitada pela verificação. Não se usaram seus resultados integrais para estimar ganho de três sensores.

O resumo e os resultados emparelhados estão em `relational-benchmark-v0.9.json`, o diálogo, versões e medidas da sessão integral em `relational-demo-v0.9.json`. O painel estático `apps/mobile/public/relational-lab.html` reproduz esses arquivos (não é uma sessão neural ativa ou deployment).
