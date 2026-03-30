from __future__ import annotations

import json
from pathlib import Path

from src.agent import ask_portfolio_risk_agent
from src.sample_data import ensure_sample_data


def main() -> None:
    ensure_sample_data()
    result = ask_portfolio_risk_agent(
        portfolio_id="PORT-1001",
        user_question="Quais sinais justificam maior atenção nesta carteira neste mês?",
    )
    output_path = Path(__file__).resolve().parent / "data" / "processed" / "portfolio_risk_report.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Agente Risco Carteira")
    print(f"runtime_mode: {result['runtime_mode']}")
    print(f"portfolio_id: {result['portfolio_id']}")
    print(f"risk_level: {result['classification']['risk_level']}")
    print(f"risk_flags: {', '.join(result['risk_metrics']['risk_flags'])}")
    print(f"output_path: {output_path}")


if __name__ == "__main__":
    main()
