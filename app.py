from __future__ import annotations

import streamlit as st

from src.agent import ask_portfolio_risk_agent
from src.sample_data import load_snapshots


st.set_page_config(page_title="Agente de Monitoramento de Risco de Carteira", layout="wide")
st.title("Agente de Monitoramento de Risco de Carteira")
st.caption("MVP com Google ADK para diagnóstico de risco, classificação e mitigação em carteiras de crédito.")

snapshots = load_snapshots()
options = snapshots.set_index("portfolio_id")["portfolio_name"].to_dict()

with st.sidebar:
    st.header("Stack Técnica")
    st.markdown(
        """
        - `Google ADK` para orquestração agentic
        - `Agent`, `Runner` e `InMemorySessionService`
        - tools de monitoramento e classificação de risco
        - fallback determinístico para execução local
        - `Streamlit` para inspeção do runtime e dos artefatos
        """
    )
    st.header("Premissas do MVP")
    st.markdown(
        """
        - foco em monitoramento de carteira
        - análise grounded no snapshot consultado
        - classificação heurística de risco
        - ações executivas de mitigação
        """
    )

portfolio_id = st.selectbox(
    "Selecione a carteira",
    options=list(options.keys()),
    format_func=lambda pid: f"{pid} - {options[pid]}",
)

question = st.text_area(
    "Pergunta do analista",
    value="Quais são os principais sinais de risco desta carteira e o que deveríamos fazer agora?",
    height=120,
)

if st.button("Executar agente", type="primary"):
    result = ask_portfolio_risk_agent(portfolio_id=portfolio_id, user_question=question)

    c1, c2, c3 = st.columns(3)
    c1.metric("Runtime mode", result["runtime_mode"])
    c2.metric("Nível de risco", result["classification"]["risk_level"])
    c3.metric("Score heurístico", result["classification"]["risk_score"])

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Mensagem final", "Métricas de risco", "Classificação e ações", "Snapshot estruturado"]
    )
    with tab1:
        st.markdown(result["final_message"])
    with tab2:
        st.write(result["risk_explanation"])
        st.json(result["risk_metrics"])
    with tab3:
        st.json(result["classification"])
        st.json(result["recommended_actions"])
    with tab4:
        st.json(result["snapshot"])

st.divider()
st.subheader("Arquitetura resumida")
st.code(
    """Analista -> Google ADK Agent -> tools de risco de carteira -> classificação + ações
          \\-> fallback determinístico local (sem GOOGLE_API_KEY / sem runtime ADK)""",
    language="text",
)
