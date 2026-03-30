from __future__ import annotations

import unittest

from src.agent import ask_portfolio_risk_agent
from src.sample_data import ensure_sample_data
from src.tools import classify_portfolio_risk, compute_portfolio_risk_metrics


class PortfolioRiskAgentTests(unittest.TestCase):
    def setUp(self) -> None:
        ensure_sample_data()

    def test_risk_metrics_expose_flags(self) -> None:
        metrics = compute_portfolio_risk_metrics("PORT-1001")
        self.assertIn("risk_flags", metrics)
        self.assertGreaterEqual(len(metrics["risk_flags"]), 1)

    def test_classification_returns_level(self) -> None:
        classification = classify_portfolio_risk("PORT-1003")
        self.assertIn(classification["risk_level"], {"alto", "moderado", "controlado"})

    def test_agent_returns_final_message(self) -> None:
        result = ask_portfolio_risk_agent(
            portfolio_id="PORT-1002",
            user_question="Como está o perfil de risco desta carteira?",
        )
        self.assertIn("runtime_mode", result)
        self.assertIn("final_message", result)
        self.assertIn("Explicação executiva", result["final_message"])


if __name__ == "__main__":
    unittest.main()
