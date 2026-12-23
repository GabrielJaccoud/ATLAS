# ATLAS NEXUS v0.1 — laboratório de hipóteses e limites da inferência

**Estado:** candidato experimental implementado em código, sem promoção operacional.
**Base:** ATLAS 1.9 Possible Worlds (commit 084c06a6c0dc3f51c728b12abf29cc2d60a000a7).
**Capacidade RIA:** RIA-NEXUS-001 (extensão da identificabilidade do Possible Worlds Lab, da auditoria de fontes e da biblioteca científica; não um substituto).

## Origem científica e escopo

Hayashi, Y. & Sato, R. (2026), *Neural organoids as a tool for advancing the science of consciousness: the Link Program and its epistemic limits*, https://doi.org/10.3389/fnmol.2026.2031019 (21/12/2026). Artigo teórico: propõe um ciclo de pesquisa em organoides para constranger mecanismos postulados por teorias concorrentes; não demonstra consciência em organoides e não oferece um critério independente de experiência subjetiva. Os autores já usam raciocínio bayesiano, reconhecem o problema de hipóteses auxiliares e propõem salvaguardas éticas.

NEXUS é uma **extensão metodológica computacional civil**, não uma replicação do artigo nem demonstração de superioridade científica. A expansão pretendida é a operacionalização do limite: comparar mecanismos em vários domínios, considerar observação imperfeita, testar diferenças de previsão e reconhecer quando nenhuma observação disponível distingue premissas ontológicas.

| Dimensão | Link Program | NEXUS v0.1 |
|---|---|---|
| Escopo | Pesquisa teórica/experimental proposta em organoides | Laboratório computacional genérico sem procedimentos físicos |
| Mecanismo vs. ligação à consciência | Distinção explícita | Premissa de ligação em campo textual, sem escore de consciência; pares equivalentes destacados |
| Bayes | Proposto pelos autores | Atualização multiclasse executável, em log-space, com rastreabilidade |
| Instrumento | Limitações reconhecidas | Modelo binário explícito de sensibilidade e especificidade, estresse discreto |
| Dependência | Questão geral de metodologia | Origem declarada, deduplicação e retenção de conflitos |
| Escolha de teste | Ciclo iterativo | Informação esperada e custo; nenhum teste físico disparado |
| Causalidade | Requer controles e hipóteses auxiliares | Simulador estrutural de confusão vs. intervenção virtual |
| Transferência | Extrapolação humano–organoide problemática | Protocolo genérico; nenhum resultado transferido automaticamente entre domínios |
| Validação | Proposta de pesquisa | Unitários, benchmark sintético e crosscheck do motor ATLAS; validação real pendente |

## Como usar agora (sem backend)

1. Baixe `apps/mobile/public/nexus.html` como arquivo bruto no GitHub e abra localmente em navegador com JavaScript. Não requer instalar bibliotecas, API, rede ou conta. O arquivo em si não está hospedado no site de produção.
2. Use o caso fictício ou escreva questão, controle, modelos alternativos e premissas de ligação. As cinco hipóteses padrão são caricaturas computacionais, não versões parametrizadas de teorias neurocientíficas estabelecidas.
3. Defina testes binários, previsões P(fenômeno positivo|H), sensibilidade/especificidade e custo comparável. As probabilidades do exemplo foram escolhidas apenas para ilustrar identificabilidade, não derivadas da literatura.
4. Exporte o desenho antes dos resultados documentais. Registre uma origem experimental por grupo, teste, resultado, fonte e declaração manual de independência. O identificador de desenho detecta alterações (não é hash criptográfico, nem registro externo com data certificada). Não insira dados pessoais. O modo documental não verifica as fontes.
5. Leia pesos, entropia, cenários de sensibilidade, os pares equivalentes e a fila de testes. Nenhum peso é probabilidade de existência de consciência. Um resultado retido não é apagado.
6. Exporte JSON com protocolo, análise e benchmark, quando executado. A importação recalcula o resultado e ignora a análise fornecida. O arquivo é **formato NEXUS**, não intake da API.
7. Crosscheck do desenho na base ATLAS, sem observações:

```bash
python -m atlas.worlds.nexus atlas-nexus-protocolo.json
node --test tests/nexus/nexus.test.cjs
python -m unittest discover -s tests/unit -p test_nexus_adapter.py
```

## Ciência e fórmulas

- Medição: q_i = P(resultado+|H_i) = s p_i + (1-c)(1-p_i). s = sensibilidade, c = especificidade. Erros condicionais constantes assumidos. Se s=c=0,5, nenhum dado binário distingue as hipóteses.
- Bayes: w'_i proporcional a w_i multiplicado pela verossimilhança por origem experimental aceita. Evidência condicionalmente independente entre origens declaradas; não é uma garantia de independência. Atualização em log-space; se todos os modelos dão probabilidade zero, interromper em vez de impor epsilon.
- Ranking: I(H;O)=H(P(O))-Σ_i w_i H(P(O|H_i)); resultados binários, pesos normalizados. Eficiência ilustrativa I/custo; não há calibração de custo nem execução.
- Identificabilidade: para cada par, max_j |q_ij−q_kj|. Zero numérico significa indistinguibilidade sob o desenho atual; diferença abaixo do limiar operacional não implica impossibilidade matemática. Não é cálculo de poder estatístico.
- Estresse: 9 combinações discretas de sensibilidade/especificidade (± delta, zero, truncadas a [0,1]) e alteração individual do peso a priori pelos fatores 0,5 e 2; não há intervalo de confiança. Combinações impossíveis são reportadas.
- Causalidade: no exemplo binário U é causa comum de X e Y; P(Y=1|X,U)=0,1+efeito·X+confusão·U. O contraste de intervenção resulta do modelo especificado, não de uma intervenção no mundo. Sem efeito direto e confusão 0,4, associação = 0,24 e intervenção = 0.
- A classe 'documentary' exige identidade do desenho vigente, independentemente da validade externa. Alterações retêm evidências; a identidade é um detector local não criptográfico. Revisões pós-dados são exploratórias.
- Fonte repetida com origens divergentes é retida; mesma origem com resultados/testes divergentes, ou sem revisão de dependência, também é retida. Cópias da mesma origem com mesmo teste/outcome contam uma vez. DOI normalizado; IDs e URLs conservadoramente tratados. Conhecimento de origens é responsabilidade humana; este módulo não substitui a deduplicação global de pesquisa do ATLAS.

## Benchmark e limitações

Benchmark gerador conhecido em 2.000 cenários sintéticos, seed 73424. Cada cenário amostra um modelo e gera uma observação por teste; a origem do primeiro teste aparece em cinco cópias. O controle ingênuo e o método auditado têm os mesmos priors e modelo de medição; diferem apenas na multiplicidade de evidências. Brier multiclasse (soma dos quadrados, menor melhor), log loss (nats, menor melhor) e acurácia top-1 (maior melhor). Resultados em `nexus-benchmark-v0.1.json`.

| Métrica | Auditada | Ingênua |
|---|---:|---:|
| Brier | 0,636739 | 0,794320 |
| Log loss | 1,2679999 | 1,9458013 |
| Acurácia | 47,40% | 43,65% |

O gerador é conhecido e favorece premissas corretas. Não é validação externa, experimento de consciência, prova de ganho sobre a implementação operacional do ATLAS ou comparação direta de desempenho com o Link Program. Há dois modelos observacionalmente equivalentes no caso fictício: evidência não muda suas chances relativas. Essa limitação integra o resultado, não é falha a ser escondida.

**Testes executados:** 14 testes JavaScript (incluindo sintaxe da interface), 5 testes Python do adaptador, paridade 3/3 no ranking pré-dados do caso demonstrativo entre navegador e PossibleWorldsLab (tolerância 1e-10). Teste real de UI em Chromium foi tentado, mas o binário não estava instalado no ambiente. Não afirmar validação visual ou ponta a ponta. Não executados: CI integral, benchmark instrumental, estudo histórico fora da amostra, replicação ou deployment.

## Roadmap e critérios de promoção RIA

1. Inclusão prospectiva de estudos públicos sobre correlatos neurais da consciência, organização em redes e sinal óptico biológico. Níveis micro/macro devem declarar unidades, dimensões, mecanismos e transformações de escala; analogias não são causalidade. Em biofótons, comparar mecanismo físico, ruído e hipótese alternativa sem pressupor comunicação cognitiva. Tradições e hipóteses psi permanecem classe separada.
2. Curadoria de dados documentais anonimizados e públicos, com origem, versão, data de disponibilidade, população e modalidade. Não confundir correlações, relato subjetivo, modelos de medição e experiência.
3. Pré-especificar hipóteses, testes e parâmetros; reservar dados externos e executar testes de sensibilidade, nulidade, calibração, confusão e vazamento. Medir Brier, log loss, calibração, falsos positivos e custo por redução de incerteza; comparar com PossibleWorldsLab sem as extensões.
4. Inferência com variáveis latentes e gráficos causais: só estimar efeitos em dados observacionais se pressupostos forem justificados. Avaliar robustez em vários modelos causais. Se os resultados não discriminam os mecanismos, registrar inconclusão.
5. Integração candidata com Evidence Graph, Ciência Interna, ASAS e RIA: compartilhar apenas protocolo e resultados rotulados, sem publicar dados pessoais; revisão científica independente e humana antes de promoção. Se não houver ganho externo, não promover.
6. Política adaptativa: seleção de experimentos mediante ganho de informação, custo, risco, segurança e valor científico; por enquanto ranking apenas custo e informação, não decisão clínica/operacional.
7. **Rollback:** não há migração, configuração de servidor ou mudança de permissão; retirar a página e o adaptador ou reverter seus commits. Histórico preservado.

O Programa Anímico–Parapsicológico permanece como linha de pesquisa; nenhuma hipótese é promovida. Não se autoriza intervenções em pessoas, animais, células, organoides ou dispositivos. Backend, API de produção, site e app instalados permanecem inalterados.
