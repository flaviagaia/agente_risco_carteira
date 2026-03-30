from __future__ import annotations

import json
from typing import Any

from .sample_data import load_snapshot


def get_portfolio_snapshot(portfolio_id: str) -> dict[str, Any]:
    """Retorna o snapshot canônico da carteira."""
    return load_snapshot(portfolio_id)


def compute_portfolio_risk_metrics(portfolio_id: str) -> dict[str, Any]:
    """Calcula indicadores sintéticos e flags de monitoramento."""
    snapshot = load_snapshot(portfolio_id)
    expected_loss_ratio = round(float(snapshot["expected_loss_br"]) / float(snapshot["exposure_br"]) * 100, 2)
    risk_flags: list[str] = []

    if float(snapshot["npl_90_plus_pct"]) >= 6:
        risk_flags.append("inadimplencia_material")
    if float(snapshot["early_delinquency_pct"]) >= 4:
        risk_flags.append("deterioracao_precoce")
    if float(snapshot["provision_coverage_pct"]) < 100:
        risk_flags.append("cobertura_abaixo_do_esperado")
    if float(snapshot["sector_concentration_top1_pct"]) >= 50:
        risk_flags.append("concentracao_setorial_elevada")
    if float(snapshot["top10_borrowers_pct"]) >= 40:
        risk_flags.append("concentracao_em_grandes_exposicoes")
    if float(snapshot["macro_stress_index"]) >= 0.65:
        risk_flags.append("pressao_macro_relevante")
    if float(snapshot["restructured_loans_pct"]) >= 5:
        risk_flags.append("reestruturacoes_em_alta")

    return {
        "portfolio_id": portfolio_id,
        "expected_loss_ratio_pct": expected_loss_ratio,
        "risk_flags": risk_flags,
        "pd_pct": float(snapshot["pd_pct"]),
        "lgd_pct": float(snapshot["lgd_pct"]),
        "npl_90_plus_pct": float(snapshot["npl_90_plus_pct"]),
    }


def classify_portfolio_risk(portfolio_id: str) -> dict[str, Any]:
    """Classifica o nível agregado de risco com base em thresholds heurísticos."""
    metrics = compute_portfolio_risk_metrics(portfolio_id)
    score = 0
    score += 2 if metrics["npl_90_plus_pct"] >= 6 else 0
    score += 2 if "deterioracao_precoce" in metrics["risk_flags"] else 0
    score += 1 if "cobertura_abaixo_do_esperado" in metrics["risk_flags"] else 0
    score += 2 if "concentracao_setorial_elevada" in metrics["risk_flags"] else 0
    score += 1 if "concentracao_em_grandes_exposicoes" in metrics["risk_flags"] else 0
    score += 1 if "pressao_macro_relevante" in metrics["risk_flags"] else 0

    if score >= 6:
        level = "alto"
    elif score >= 3:
        level = "moderado"
    else:
        level = "controlado"

    return {
        "portfolio_id": portfolio_id,
        "risk_level": level,
        "risk_score": score,
    }


def generate_risk_explanation(portfolio_id: str) -> str:
    """Gera explicação executiva grounded sobre o risco da carteira."""
    snapshot = load_snapshot(portfolio_id)
    metrics = compute_portfolio_risk_metrics(portfolio_id)
    classification = classify_portfolio_risk(portfolio_id)
    flags = ", ".join(metrics["risk_flags"]) if metrics["risk_flags"] else "sem sinais críticos"

    return (
        f"A carteira {snapshot['portfolio_name']} em {snapshot['period']} foi classificada como risco "
        f"{classification['risk_level']}. Os principais vetores observados foram: {flags}. "
        f"A perda esperada representa {metrics['expected_loss_ratio_pct']}% da exposição."
    )


def suggest_risk_actions(portfolio_id: str) -> dict[str, Any]:
    """Propõe ações prioritárias de monitoramento e mitigação."""
    metrics = compute_portfolio_risk_metrics(portfolio_id)
    classification = classify_portfolio_risk(portfolio_id)
    actions: list[str] = []

    if "inadimplencia_material" in metrics["risk_flags"] or "deterioracao_precoce" in metrics["risk_flags"]:
        actions.append("reforçar monitoramento de safras recentes e revisão de política de cobrança preventiva")
    if "cobertura_abaixo_do_esperado" in metrics["risk_flags"]:
        actions.append("reavaliar suficiência de provisão frente ao comportamento da carteira")
    if "concentracao_setorial_elevada" in metrics["risk_flags"] or "concentracao_em_grandes_exposicoes" in metrics["risk_flags"]:
        actions.append("aprofundar análise de concentração e revisar limites por setor e grupo econômico")
    if "pressao_macro_relevante" in metrics["risk_flags"]:
        actions.append("executar cenário de estresse adicional e revisar apetite de risco")
    if not actions:
        actions.append("manter rotina de monitoramento e acompanhar indicadores de estabilidade da carteira")

    return {
        "portfolio_id": portfolio_id,
        "risk_level": classification["risk_level"],
        "priority_actions": actions[:3],
    }


def build_fallback_report(portfolio_id: str, user_question: str) -> dict[str, Any]:
    snapshot = get_portfolio_snapshot(portfolio_id)
    metrics = compute_portfolio_risk_metrics(portfolio_id)
    classification = classify_portfolio_risk(portfolio_id)
    explanation = generate_risk_explanation(portfolio_id)
    actions = suggest_risk_actions(portfolio_id)

    final_message = (
        f"Pergunta do analista: {user_question}\n\n"
        f"Snapshot da carteira:\n{json.dumps(snapshot, ensure_ascii=False, indent=2)}\n\n"
        f"Métricas derivadas:\n{json.dumps(metrics, ensure_ascii=False, indent=2)}\n\n"
        f"Classificação:\n{json.dumps(classification, ensure_ascii=False, indent=2)}\n\n"
        f"Explicação executiva:\n{explanation}\n\n"
        f"Ações sugeridas:\n{json.dumps(actions, ensure_ascii=False, indent=2)}"
    )

    return {
        "portfolio_id": portfolio_id,
        "snapshot": snapshot,
        "risk_metrics": metrics,
        "classification": classification,
        "risk_explanation": explanation,
        "recommended_actions": actions,
        "final_message": final_message,
    }
