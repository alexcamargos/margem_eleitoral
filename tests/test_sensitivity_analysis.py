"""Verifica a sensibilidade recalculada pelo modelo local.

Args:
    Nenhum.

Returns:
    Nenhum.

Raises:
    Nenhuma exceção na importação do módulo.
"""

from datetime import date

from src.analytics.predictive_model import (
    PredictiveModelConfig,
    predict_election_outcome,
)
from src.analytics.sensitivity_analysis import run_sensitivity_analysis
from src.transformations.schemas import PesquisaEleitoralSchema


def test_sensitivity_reuses_cutoff_and_recomputes(
    sample_eve_polls_2026: list[PesquisaEleitoralSchema],
    sample_historical_campaign_polls_2026: list[PesquisaEleitoralSchema],
) -> None:
    """Compara execuções locais no mesmo corte de divulgação.

    Args:
        sample_eve_polls_2026: Pesquisas fictícias de véspera.
        sample_historical_campaign_polls_2026: Pesquisas fictícias de campanha.

    Returns:
        None.

    Raises:
        AssertionError: Se as projeções não usarem o mesmo corte.
    """
    polls = sample_eve_polls_2026 + sample_historical_campaign_polls_2026
    config = PredictiveModelConfig(n_simulations=200)
    forecast = predict_election_outcome(
        polls=polls,
        election_date=date(2026, 10, 4),
        cutoff_date=date(2026, 10, 3),
        turno=1,
        config=config,
    )
    results = run_sensitivity_analysis(polls, forecast, config)
    assert results["Referência"] is forecast
    assert len(results) >= 2
    assert all(
        item.cutoff_date == forecast.cutoff_date for item in results.values()
    )
    assert results["Decaimento duas vezes mais rápido"] is not forecast
