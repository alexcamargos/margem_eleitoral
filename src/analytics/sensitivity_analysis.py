"""Recalcula a sensibilidade da previsão do Margem Eleitoral.

Args:
    Nenhum.

Returns:
    Nenhum.

Raises:
    Nenhuma exceção na importação do módulo.
"""

from collections.abc import Sequence
from dataclasses import replace
from datetime import timedelta

from src.analytics.predictive_model import (
    ElectionForecastResult,
    InstituteT1Calibration,
    PredictiveModelConfig,
    polls_available_at_cutoff,
    predict_election_outcome,
)
from src.transformations.schemas import (
    AbrangenciaEnum,
    PesquisaEleitoralSchema,
)


def run_sensitivity_analysis(
    polls: Sequence[PesquisaEleitoralSchema],
    baseline: ElectionForecastResult,
    config: PredictiveModelConfig,
    calibration: dict[str, InstituteT1Calibration] | None = None,
) -> dict[str, ElectionForecastResult]:
    """Compara hipóteses usando o mesmo modelo e a mesma data de corte.

    Args:
        polls: Pesquisas disponíveis para a disputa.
        baseline: Previsão de referência exibida.
        config: Configuração usada para gerar a referência.
        calibration: Calibração aplicada à referência, quando disponível.

    Returns:
        Execuções comparáveis por hipótese, incluindo a referência.

    Raises:
        ValueError: Se uma variante elegível não puder ser calculada.
    """
    eligible = polls_available_at_cutoff(polls, baseline.cutoff_date)
    recent_date = baseline.cutoff_date - timedelta(days=7)
    recent = [poll for poll in eligible if poll.data_fim_campo >= recent_date]
    national = [
        poll
        for poll in eligible
        if poll.abrangencia == AbrangenciaEnum.NACIONAL
    ]
    variants = (
        (
            "Decaimento duas vezes mais rápido",
            eligible,
            replace(config, tau_days=config.tau_days / 2),
        ),
        ("Fim de campo nos últimos 7 dias", recent, config),
        ("Apenas pesquisas nacionais", national, config),
    )
    results = {"Referência": baseline}
    for label, subset, variant_config in variants:
        if not subset or (
            len(subset) == len(eligible) and variant_config == config
        ):
            continue
        results[label] = predict_election_outcome(
            polls=subset,
            election_date=baseline.election_date,
            cutoff_date=baseline.cutoff_date,
            turno=baseline.turno,
            config=variant_config,
            calibration_t1=calibration,
        )
    return results
