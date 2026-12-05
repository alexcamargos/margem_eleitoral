"""Verifica o fechamento do gráfico com a estimativa local.

Args:
    Nenhum.

Returns:
    Nenhum.

Raises:
    Nenhuma exceção na importação do módulo.
"""

from dataclasses import replace
from datetime import date

import pytest

from src.analytics.predictive_model import (
    PredictiveModelConfig,
    predict_election_outcome,
)
from src.presentation.components.waterfall_projection_card import (
    create_waterfall_projection_chart,
)
from src.transformations.schemas import PesquisaEleitoralSchema


def test_waterfall_reconciles_with_the_prediction(
    sample_eve_polls_2026: list[PesquisaEleitoralSchema],
) -> None:
    """Os incrementos reproduzem a previsão e exigem etapas calculadas.

    Args:
        sample_eve_polls_2026: Pesquisas fictícias de véspera.

    Returns:
        None.

    Raises:
        AssertionError: Se a decomposição divergir da estimativa final.
    """
    forecast = predict_election_outcome(
        polls=sample_eve_polls_2026,
        election_date=date(2026, 10, 4),
        cutoff_date=date(2026, 10, 3),
        turno=1,
        config=PredictiveModelConfig(n_simulations=200),
    )
    fig = create_waterfall_projection_chart(forecast)
    assert fig is not None
    assert sum(fig.data[0].y) == pytest.approx(
        forecast.candidatos[0].voto_esperado
    )
    assert (
        create_waterfall_projection_chart(
            replace(forecast, etapas_projecao={})
        )
        is None
    )
