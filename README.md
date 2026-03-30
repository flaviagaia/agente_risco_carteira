# Agente Risco Carteira

Um MVP de `Google ADK` para monitoramento de risco de carteira de crédito. O projeto foi desenhado para interpretar snapshots de carteira, calcular sinais sintéticos de risco, classificar o nível agregado e sugerir ações executivas de mitigação, sempre grounded nos dados consultados.

## Visão Geral

O sistema responde perguntas como:

- quais carteiras merecem atenção imediata?
- a inadimplência e a deterioração precoce estão convergindo?
- a cobertura está suficiente para o nível de risco observado?
- existem sinais de concentração ou estresse macro que exigem ação?

## Interface

![Interface do agente de risco de carteira](assets/agente_riscocarteira.jpg)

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

### Decisões de design

- `Agent`
  - usado como unidade central de instrução, tool-calling e consolidação da resposta final;
- `Runner`
  - escolhido para explicitar o ciclo de execução orientado a sessão do `Google ADK`;
- `InMemorySessionService`
  - suficiente para demonstração local, debug e portabilidade do MVP;
- `deterministic_fallback`
  - garante continuidade do contrato de saída mesmo quando o runtime ADK ou a `GOOGLE_API_KEY` não estão disponíveis;
- `snapshot grounding`
  - impede que a resposta do agente dependa de conhecimento externo não observado na carteira.

Esse desenho deixa o projeto organizado em:

- camada de snapshot;
- camada de analytics;
- camada agentic;
- camada de apresentação.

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

### Contrato funcional entre tools e agente

O fluxo foi desenhado para que a resposta final seja composta a partir de quatro estágios:

1. recuperação do `snapshot` da carteira;
2. derivação de métricas e `risk_flags`;
3. classificação agregada do risco;
4. consolidação da explicação e das ações.

Com isso, o agente atua como um `risk monitoring orchestrator`, não apenas como um gerador livre de texto.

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
- `top10_borrowers_pct >= 40`
  - sinaliza concentração relevante em grandes exposições
- `macro_stress_index >= 0.65`
  - sinaliza pressão macroeconômica relevante
- `restructured_loans_pct >= 5`
  - sinaliza aumento de reestruturações

### `classify_portfolio_risk`
Converte flags e thresholds em:

- `risk_score`
- `risk_level`

Formulação do score heurístico:

- `+2` para inadimplência material
- `+2` para deterioração precoce
- `+1` para cobertura abaixo do esperado
- `+2` para concentração setorial elevada
- `+1` para concentração em grandes exposições
- `+1` para pressão macro relevante

Mapeamento do score:

- `score >= 6` -> `alto`
- `3 <= score < 6` -> `moderado`
- `score < 3` -> `controlado`

### `generate_risk_explanation`
Resume o estado da carteira em linguagem executiva.

Essa camada cumpre o papel de `executive explainer`, aproximando métricas de risco de um formato mais útil para comitês, gestão e monitoramento tático.

### `suggest_risk_actions`
Propõe ações prioritárias de mitigação e monitoramento.

As ações são mapeadas diretamente a partir das `risk_flags`, preservando rastreabilidade entre:

- indicador observado;
- alerta classificado;
- ação recomendada.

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

### Semântica do retorno

- `runtime_mode`
  - identifica se a resposta veio do runtime ADK ou do fallback local;
- `snapshot`
  - dado canônico consultado no início do fluxo;
- `risk_metrics`
  - camada quantitativa derivada do snapshot;
- `classification`
  - nível agregado e score heurístico;
- `risk_explanation`
  - tradução executiva do quadro de risco;
- `recommended_actions`
  - lista priorizada de mitigação;
- `final_message`
  - resposta consolidada apresentada ao usuário.

Esse contrato único facilita integração posterior com APIs, persistência e trilhas de auditoria.

## Persistência e Artefatos

O script [main.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/agente_risco_carteira/main.py) gera o artefato:

- `data/processed/portfolio_risk_report.json`

Esse arquivo é produzido em runtime para auditoria local e não faz parte dos arquivos versionados do repositório.

Do ponto de vista arquitetural, esse artefato pode ser reaproveitado como:

- `audit trail`;
- `execution snapshot`;
- base de avaliação comparativa entre versões do agente;
- payload de integração com sistemas de monitoramento.

## Interface Streamlit

O app funciona como um `inspection console` para:

- selecionar a carteira;
- submeter uma pergunta do analista;
- inspecionar métricas, classificação e ações;
- comparar a mensagem final com os dados estruturados.

Na prática, o Streamlit funciona como uma `debuggable presentation layer`, permitindo:

- inspecionar coerência entre métricas e classificação;
- comparar flags e ações recomendadas;
- validar o contrato de retorno sem depender apenas do código;
- demonstrar o fluxo de monitoramento para times técnicos e de risco.

## Validação

Os testes em [tests/test_agent.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/agente_risco_carteira/tests/test_agent.py) verificam:

- presença de `risk_flags` nas métricas derivadas;
- retorno de nível de risco válido;
- existência de mensagem final consolidada.

Além disso, o projeto foi validado com:

```bash
python3 main.py
python3 -m unittest discover -s tests -v
python3 -m py_compile app.py src/agent.py src/tools.py src/sample_data.py main.py
```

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

## Roadmap Técnico

Possíveis evoluções para uma versão mais robusta:

- incluir histórico multi-período por carteira;
- adicionar detecção de tendência de deterioração;
- conectar benchmarks por segmento;
- adicionar explicabilidade por grupo de exposição;
- persistir execuções em banco de dados;
- integrar alertas operacionais com observabilidade e monitoramento contínuo.

## English Version

`Agente Risco Carteira` is a `Google ADK` MVP for portfolio risk monitoring. The project combines structured credit portfolio snapshots, heuristic risk analytics, and an agent orchestration layer to classify portfolio risk, explain the main drivers, and recommend mitigation actions. When the ADK runtime is unavailable, a deterministic fallback preserves the same output contract for local reproducibility.

## Interface

![Portfolio risk monitoring agent interface](assets/agente_riscocarteira.jpg)

### Technical Highlights

- `Agent`, `Runner`, and `InMemorySessionService` as the planned ADK runtime
- tool-based risk monitoring and classification
- deterministic fallback for local execution
- structured portfolio snapshots as the grounding layer
- Streamlit inspection console
- persisted runtime artifact generated at execution time in `data/processed/portfolio_risk_report.json`
- explicit separation between snapshot, analytics, orchestration, and presentation layers
- heuristic scoring for delinquency, coverage, concentration, and macro pressure
