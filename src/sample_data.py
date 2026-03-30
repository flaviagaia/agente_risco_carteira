from __future__ import annotations

from pathlib import Path

import pandas as pd


RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
PORTFOLIO_PATH = RAW_DIR / "portfolio_snapshots.csv"


DEFAULT_SNAPSHOTS = [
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
        "notes": "Sinais de deterioração em inadimplência inicial e pressão em provisão.",
    },
    {
        "portfolio_id": "PORT-1002",
        "portfolio_name": "Carteira PME Sudeste",
        "period": "2026-03",
        "exposure_br": 28400000,
        "pd_pct": 3.4,
        "lgd_pct": 39.2,
        "npl_90_plus_pct": 4.1,
        "expected_loss_br": 378621,
        "provision_coverage_pct": 108.0,
        "sector_concentration_top1_pct": 26.0,
        "top10_borrowers_pct": 18.0,
        "early_delinquency_pct": 2.3,
        "restructured_loans_pct": 2.1,
        "vintage_12m_default_pct": 3.8,
        "macro_stress_index": 0.43,
        "notes": "Perfil estável, com cobertura confortável e baixo estresse macro relativo.",
    },
    {
        "portfolio_id": "PORT-1003",
        "portfolio_name": "Carteira Corporate Energia",
        "period": "2026-03",
        "exposure_br": 63200000,
        "pd_pct": 2.1,
        "lgd_pct": 44.7,
        "npl_90_plus_pct": 2.8,
        "expected_loss_br": 592970,
        "provision_coverage_pct": 91.0,
        "sector_concentration_top1_pct": 58.0,
        "top10_borrowers_pct": 46.0,
        "early_delinquency_pct": 1.4,
        "restructured_loans_pct": 4.8,
        "vintage_12m_default_pct": 2.9,
        "macro_stress_index": 0.62,
        "notes": "Baixa inadimplência corrente, mas concentração setorial e de grandes tomadores elevada.",
    },
]


def ensure_sample_data() -> pd.DataFrame:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if not PORTFOLIO_PATH.exists():
        pd.DataFrame(DEFAULT_SNAPSHOTS).to_csv(PORTFOLIO_PATH, index=False)
    return pd.read_csv(PORTFOLIO_PATH)


def load_snapshots() -> pd.DataFrame:
    return ensure_sample_data()


def load_snapshot(portfolio_id: str) -> dict:
    snapshots = ensure_sample_data()
    match = snapshots.loc[snapshots["portfolio_id"] == portfolio_id]
    if match.empty:
        raise KeyError(f"Portfolio id not found: {portfolio_id}")
    return match.iloc[0].to_dict()
