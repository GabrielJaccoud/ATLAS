# ATLAS Fechamento Estratégico — 01/12/2026

Radar matinal recuperado do GitHub: atlas-radar-matinal-20261201T100034Z. Brent fevereiro 94,79 versus 90,44 (+4,81%); WTI janeiro 86,41 versus 82,40 (+4,87%), Reuters e WSJ confirmam preços reportados, não causas: https://www.reuters.com/business/energy/oil-edges-higher-mideast-disruptions-counter-supply-glut-concern-2026-12-01/ e https://www.wsj.com/finance/commodities-futures/oil-prices-rise-as-middle-east-supply-disruption-concerns-persist-2b344e78 . Alegação iraniana de três petroleiros atingidos por minas sem confirmação independente específica: https://www.reuters.com/world/middle-east/iran-says-three-tankers-hit-naval-mines-near-strait-hormuz-2026-12-01/ . UKMTO aviso 207-26 de 16/11 documenta incidente anterior com projétil desconhecido, não prova minas hoje: https://www.ukmto.org/-/media/ukmto/products/20261116-ukmto_warning_207-26.pdf . Hipóteses concorrentes: prêmio de risco, demanda, oferta; incentivos de barganha e seguros, não causalidade comprovada. Importações asiáticas 28,4 milhões b/d e exportações regionais -16% já no Radar, não duplicadas. NOAA boletim 12:30 UTC revisou máximo Kp de 1,67 para 3,33 até 03/12, sem G1; S1+ 1%, R1-R2 5%, R3+ 1% ao dia. Série observada 00–18 UTC: 0,67/0,33/0/0,33/0/1,33/1,67; máximo parcial 1,67. 30/11 máximo final 2. Sem rede independente. China PMI e visita Kim sem nova apuração. Busca científica ampla sem artigo novo elegível; cobertura parcial. Sem imagens ópticas/SAR, AIS bruto, geolocalização ou on-chain. Sem recalibração própria: 72h vigiar preços e avisos, 7d fluxos, 30d chegadas, 90d benchmark, 1 ano calibração. RIA candidato: separar data de evento, publicação e revisão de previsão; baseline sobrescrita, H0 não reduz erros de auditoria; teste sintético de versões, métrica vazamento temporal e falsos alertas, custo baixo estimado, compatibilidade metadados, rollback desativar módulo; não testado. Deduplicação contra Radar e edição anterior apenas; global pendente. Alertas sem promoção, revisão humana e custos de falso alarme/omissão/atraso não quantificados. Nenhuma intervenção. Glossário: Kp índice geomagnético; G1 tempestade leve; SAR radar de abertura sintética; AIS identificação automática de embarcações; PMI índice de gerentes de compras; H0 hipótese nula; RIA pesquisa e engenharia reversa. API não verificada.

## Achado primário

{
  "source_id": "https://services.swpc.noaa.gov/text/3-day-forecast.txt#2026-12-01T12:30:00Z",
  "title": "NOAA revisa máximo geomagnético previsto para 3,33",
  "summary": "Boletim oficial de 12:30 UTC revisa máximo de 1,67 para 3,33 até 03/12; não prevê G1.",
  "source_url": "https://services.swpc.noaa.gov/text/3-day-forecast.txt",
  "published_at": "2026-12-01T12:30:00Z",
  "source_type": "official_report",
  "ministry_id": "research_evolution",
  "hypothesis_ids": [],
  "tags": [
    "space_weather",
    "forecast_revision"
  ],
  "confidence": 0.98,
  "priority": 0.65,
  "evidence_class": "primary_source",
  "what_happened": "Revisão da previsão, não tempestade observada.",
  "background": "Radar matinal registrou máximo previsto 1,67.",
  "why_it_matters": "Permite auditar versões sem vazamento temporal.",
  "implications": "Maior intensidade prevista, ainda abaixo de G1.",
  "glossary": {
    "Kp": "Índice planetário de perturbação geomagnética",
    "G1": "Tempestade geomagnética leve"
  },
  "recommended_action": "Preservar versões e comparar com observações finais.",
  "limits": "Boletim dinâmico, sem segunda rede independente; deduplicação global incompleta."
}