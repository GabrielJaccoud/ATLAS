# ATLAS Radar Matinal — 12/12/2026

Auditoria: ingestão de 11/12 confirmada pelo workflow 48759283352 (418), sucesso; JSON anterior recuperado. README da arquitetura 1.9 prevê mundos possíveis, seleção de experimentos e backlog; inventário global não verificado. Reuters 11/12: Brent fechou 84,77 USD (-6%), WTI 77,20 (-5,75%); https://www.reuters.com/world/middle-east/oil-falls-after-us-house-vote-curb-iran-war-netanyahu-ouster-2026-12-11/ . Irã anuncia fechamento de instituições por escassez de gás e influenza, segundo Reuters https://www.reuters.com/world/middle-east/iran-announces-second-shutdown-saturday-face-gas-shortages-flu-spread-2026-12-11/ ; AP https://apnews.com/article/f03f37209ff8d72b30ebb10b2fc0210a também relata fechamento, mas declarações oficiais compartilhadas não são medições independentes. Queda de preço não prova normalização física. NOAA boletim 12/12 00:30 UTC https://services.swpc.noaa.gov/text/3-day-forecast.txt : Kp observado máximo 3; previsão máxima 1,67/3,67/3,67 para 12–14/12; R1–R2 20/15/15%, R3+ e S1+ 1% diariamente; sem blecautes observados nas 24h anteriores. Sem tempestade G1 prevista. Ciência: Hwang et al., 11/12, estudo animal com imagem de cálcio/voltagem e optogenética, atividade parietal associada a exploração e manipulação bidirecional altera escolhas e aprendizagem em camundongos; não demonstra benefício humano. DOI 10.1038/s41467-026-80028-3, versão aceita. Candidato RIA: extensão da seleção de experimentos existente, exploração adaptativa quando evidências coerentes porém pouco discriminantes. H0: ganho de Brier por custo não supera política fixa; controle: mesmos eventos, orçamento, fontes e horizonte; dados faltantes: previsões datadas, resultados independentes, custos e ações de pesquisa, proveniência e latência. Teste não executado; ASAS/ZAZA conceitual, motor não executado. Métrica Brier e custo, rollback retornar política fixa, compatibilidade a verificar, custo a medir. Teste documental: diferença Brent desde cotação matinal anterior 84,77-86,90=-2,13 USD; não é retorno diário. Alertas NOAA fonte única; falso alarme mobiliza, omissão expõe comunicações, atraso reduz preparação; custos não quantificados, revisão humana. Prioridades 72h: fluxos físicos e Kp; 7d: inventário e ingestão; 30d: benchmark; 90d: validação prospectiva; 1 ano: calibração. Sem probabilidades próprias calibradas. Triagem seletiva de neurociência, optogenética, IA e biotecnologia; nenhum outro artigo qualificado; clima terrestre, ciber, UAP e Brasil sem cobertura dedicada. Sem replicação, teste físico, código, CI, deploy ou verificação site/app. Deduplicação local por DOI, novidade global pendente. Glossário: PPC córtex parietal posterior; optogenética controle de células sensíveis à luz; H0 hipótese nula; Brier erro quadrático probabilístico; Kp índice geomagnético; NOAA agência oceânica e atmosférica dos EUA; RIA pesquisa e inovação; API interface de programação; CI integração contínua. Registro de hoje preparado para arquivamento; ingestão ainda não verificada.

## Achado

{
  "source_id": "10.1038/s41467-026-80028-3",
  "title": "Enhancing posterior parietal cortex activity improves exploratory learning in aged mice",
  "summary": "Estudo animal com imagem de cálcio e voltagem e manipulação optogenética; atividade parietal altera exploração e aprendizagem em tarefa específica.",
  "source_url": "https://doi.org/10.1038/s41467-026-80028-3",
  "published_at": "2026-12-11",
  "source_type": "scientific_paper",
  "ministry_id": "research_evolution",
  "hypothesis_ids": [],
  "tags": [
    "neuroscience",
    "optogenetics",
    "exploration"
  ],
  "confidence": 0.8,
  "priority": 0.8,
  "evidence_class": "primary_source",
  "what_happened": "Manipulação bidirecional da atividade parietal alterou escolhas exploratórias em camundongos.",
  "background": "Exploração permite descobrir estratégias alternativas e pode diminuir com idade.",
  "why_it_matters": "Referência para investigar políticas de exploração adaptativa.",
  "implications": "Candidato computacional, não equivalência biológica.",
  "glossary": {
    "PPC": "Córtex parietal posterior",
    "optogenética": "Controle de células sensíveis à luz"
  },
  "recommended_action": "Comparar política adaptativa e fixa com orçamento igual e dados históricos independentes.",
  "limits": "Animais, tarefa específica, versão aceita; sem replicação independente; novidade global pendente; escores heurísticos."
}