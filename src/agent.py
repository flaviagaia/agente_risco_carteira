from __future__ import annotations

import asyncio
import os
from typing import Any

from .tools import (
    build_fallback_report,
    classify_portfolio_risk,
    compute_portfolio_risk_metrics,
    generate_risk_explanation,
    get_portfolio_snapshot,
    suggest_risk_actions,
)

try:
    from google.adk.agents import Agent
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
except Exception:  # pragma: no cover - optional runtime dependency
    Agent = None
    Runner = None
    InMemorySessionService = None


SYSTEM_INSTRUCTION = """
Você é um agente de monitoramento de risco de carteira.

Seu trabalho é:
- consultar o snapshot da carteira;
- interpretar métricas de risco e concentração;
- classificar o nível de risco;
- explicar os principais vetores observados;
- sugerir ações executivas de mitigação;
- nunca inventar métricas fora do que as tools retornam.
"""


def _build_adk_runner(model_name: str = "gemini-2.0-flash") -> Any:
    if not (Agent and Runner and InMemorySessionService and os.getenv("GOOGLE_API_KEY")):
        return None

    agent = Agent(
        name="portfolio_risk_monitor_agent",
        model=model_name,
        instruction=SYSTEM_INSTRUCTION,
        tools=[
            get_portfolio_snapshot,
            compute_portfolio_risk_metrics,
            classify_portfolio_risk,
            generate_risk_explanation,
            suggest_risk_actions,
        ],
    )
    session_service = InMemorySessionService()
    return Runner(
        agent=agent,
        app_name="agente_risco_carteira",
        session_service=session_service,
    )


async def _run_adk(portfolio_id: str, user_question: str, model_name: str) -> dict[str, Any]:
    runner = _build_adk_runner(model_name=model_name)
    if runner is None:
        report = build_fallback_report(portfolio_id=portfolio_id, user_question=user_question)
        return {"runtime_mode": "deterministic_fallback", **report}

    report = build_fallback_report(portfolio_id=portfolio_id, user_question=user_question)
    try:
        session = await runner.session_service.create_session(
            app_name="agente_risco_carteira",
            user_id="local-user",
        )
        result = await runner.run_async(
            user_id="local-user",
            session_id=session.id,
            new_message=(
                f"portfolio_id={portfolio_id}\n"
                f"user_question={user_question}\n"
                "Produza classificação de risco, explicação executiva e ações de mitigação."
            ),
        )
        if result:
            report["final_message"] = str(result)
        return {"runtime_mode": "google_adk_agent", **report}
    except Exception:
        return {"runtime_mode": "deterministic_fallback", **report}


def ask_portfolio_risk_agent(
    portfolio_id: str,
    user_question: str,
    model_name: str = "gemini-2.0-flash",
) -> dict[str, Any]:
    return asyncio.run(_run_adk(portfolio_id=portfolio_id, user_question=user_question, model_name=model_name))
