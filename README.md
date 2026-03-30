# Agente Risco Carteira

Um MVP de `Google ADK` para monitoramento de risco de carteira de crédito. O projeto foi desenhado para interpretar snapshots de carteira, calcular sinais sintéticos de risco, classificar o nível agregado e sugerir ações executivas de mitigação, sempre grounded nos dados consultados.

## Visão Geral

O sistema responde perguntas como:

- quais carteiras merecem atenção imediata?
- a inadimplência e a deterioração precoce estão convergindo?
- a cobertura está suficiente para o nível de risco observado?
- existem sinais de concentração ou estresse macro que exigem ação?

## Arquitetura

```mermaid
flowchart LR
    A["Analista"] --> B["Google ADK Agent"]
    B --> C["get_portfolio_snapshot"]
    B --> D["compute_portfolio_risk_metrics"]
    B --> E["classify_portfolio_risk"]
    B --> F["generate_risk_explanation"]
    B --> G["suggest_risk_actions"]
    C --> H["Mensagem final"]
    D --> H
    E --> H
    F --> H
    G --> H
    B --> I["Fallback determinístico"]
    I --> H
```

## Topologia de Execução

O projeto foi estruturado em quatro camadas:

1. `portfolio snapshot layer`
   - carrega o retrato consolidado da carteira;
2. `risk analytics layer`
   - deriva métricas, flags e classificação heurística;
3. `agent orchestration layer`
   - usa `Google ADK` com `Agent` e `Runner` quando o runtime está disponível;
4. `presentation layer`
   - expõe o fluxo via `CLI` e `Streamlit`.

## Estrutura do Projeto

- [src/sample_data.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/agente_risco_carteira/src/sample_data.py)
  - snapshots demo de carteira.
- [src/tools.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/agente_risco_carteira/src/tools.py)
  - ferramentas de risco, classificação e ação.
- [src/agent.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/agente_risco_carteira/src/agent.py)
  - orquestração com `Google ADK` e fallback.
- [app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/agente_risco_carteira/app.py)
  - console de inspeção técnica em `Streamlit`.
- [main.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/agente_risco_carteira/main.py)
  - execução rápida e persistência do relatório.
- [tests/test_agent.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/agente_risco_carteira/tests/test_agent.py)
  - validação do fluxo central.

## Como o Google ADK foi modelado

O runtime planejado usa:

- `Agent`
  - encapsula instruções e tools do agente de risco;
- `Runner`
  - executa o agente sobre uma sessão;
- `InMemorySessionService`
  - armazena sessões em memória para o MVP.

### Tools registradas

- `get_portfolio_snapshot`
- `compute_portfolio_risk_metrics`
- `classify_portfolio_risk`
- `generate_risk_explanation`
- `suggest_risk_actions`

### Runtime modes

1. `google_adk_agent`
   - usado quando o pacote `google-adk` e `GOOGLE_API_KEY` estão disponíveis;
2. `deterministic_fallback`
   - usado para execução local reprodutível sem dependências externas.

## Ferramentas de Risco

### `compute_portfolio_risk_metrics`
Calcula:

- `expected_loss_ratio_pct`
- `risk_flags`
- `pd_pct`
- `lgd_pct`
- `npl_90_plus_pct`

Heurísticas principais:

- `npl_90_plus_pct >= 6`
  - sinaliza inadimplência material
- `early_delinquency_pct >= 4`
  - sinaliza deterioração precoce
- `provision_coverage_pct < 100`
  - sinaliza cobertura abaixo do esperado
- `sector_concentration_top1_pct >= 50`
  - sinaliza concentração setorial elevada

### `classify_portfolio_risk`
Converte flags e thresholds em:

- `risk_score`
- `risk_level`

### `generate_risk_explanation`
Resume o estado da carteira em linguagem executiva.

### `suggest_risk_actions`
Propõe ações prioritárias de mitigação e monitoramento.

## Modelo de Dados

Os snapshots demo incluem:

- `portfolio_id`
- `portfolio_name`
- `period`
- `exposure_br`
- `pd_pct`
- `lgd_pct`
- `npl_90_plus_pct`
- `expected_loss_br`
- `provision_coverage_pct`
- `sector_concentration_top1_pct`
- `top10_borrowers_pct`
- `early_delinquency_pct`
- `restructured_loans_pct`
- `vintage_12m_default_pct`
- `macro_stress_index`
- `notes`

## Exemplo de Snapshot

```json
{
  "portfolio_id": "PORT-1001",
  "portfolio_name": "Carteira Consumo Varejo",
  "period": "2026-03",
  "exposure_br": 14500000,
  "pd_pct": 6.2,
  "lgd_pct": 48.5,
  "npl_90_plus_pct": 7.8,
  "expected_loss_br": 436015,
  "provision_coverage_pct": 83.0,
  "sector_concentration_top1_pct": 34.0,
  "top10_borrowers_pct": 22.0,
  "early_delinquency_pct": 5.1,
  "restructured_loans_pct": 6.4,
  "vintage_12m_default_pct": 8.6,
  "macro_stress_index": 0.71,
  "notes": "Sinais de deterioração em inadimplência inicial e pressão em provisão."
}
```

## Contrato de Saída

`ask_portfolio_risk_agent()` retorna:

```json
{
  "runtime_mode": "google_adk_agent | deterministic_fallback",
  "portfolio_id": "PORT-1001",
  "snapshot": {},
  "risk_metrics": {},
  "classification": {},
  "risk_explanation": "texto",
  "recommended_actions": {},
  "final_message": "texto final"
}
```

## Persistência e Artefatos

O script [main.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/agente_risco_carteira/main.py) gera o artefato:

- `data/processed/portfolio_risk_report.json`

Esse arquivo é produzido em runtime para auditoria local e não faz parte dos arquivos versionados do repositório.

## Interface Streamlit

O app funciona como um `inspection console` para:

- selecionar a carteira;
- submeter uma pergunta do analista;
- inspecionar métricas, classificação e ações;
- comparar a mensagem final com os dados estruturados.

## Execução Local

### Pipeline principal

```bash
python3 main.py
```

### Testes

```bash
python3 -m unittest discover -s tests -v
```

### Interface

```bash
streamlit run app.py
```

## Limitações

- base demo pequena;
- classificação heurística e não calibrada estatisticamente;
- runtime real depende de `Google ADK` e `GOOGLE_API_KEY`;
- fallback determinístico para portabilidade local.

## English Version

`Agente Risco Carteira` is a `Google ADK` MVP for portfolio risk monitoring. The project combines structured credit portfolio snapshots, heuristic risk analytics, and an agent orchestration layer to classify portfolio risk, explain the main drivers, and recommend mitigation actions. When the ADK runtime is unavailable, a deterministic fallback preserves the same output contract for local reproducibility.

### Technical Highlights

- `Agent`, `Runner`, and `InMemorySessionService` as the planned ADK runtime
- tool-based risk monitoring and classification
- deterministic fallback for local execution
- structured portfolio snapshots as the grounding layer
- Streamlit inspection console
- persisted runtime artifact generated at execution time in `data/processed/portfolio_risk_report.json`
