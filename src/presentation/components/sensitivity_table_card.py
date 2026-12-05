"""Mostra como a estimativa muda sob outras hipóteses do modelo local.

Args:
    Nenhum.

Returns:
    Nenhum.

Raises:
    Nenhuma exceção na importação do módulo.
"""

from collections.abc import Mapping

import streamlit as st

from src.analytics.predictive_model import ElectionForecastResult


def render_sensitivity_analysis_section(
    forecasts: Mapping[str, ElectionForecastResult],
) -> None:
    """Exibe a referência e as variantes calculadas no mesmo corte.

    Args:
        forecasts: Execuções do modelo por cenário, com a referência primeiro.

    Returns:
        None.

    Raises:
        Nenhuma exceção própria.
    """
    if len(forecasts) < 2:
        return
    baseline = next(iter(forecasts.values()))
    records = []
    for scenario, forecast in forecasts.items():
        estimates = {p.candidato: p.voto_esperado for p in forecast.candidatos}
        record = {
            "Hipótese": scenario,
            "Pesquisas": forecast.n_pesquisas_utilizadas,
        }
        for candidate in baseline.candidatos[:2]:
            value = estimates.get(candidate.candidato)
            record[candidate.candidato] = (
                f"{value:.2f}%" if value is not None else "N/D"
            )
        records.append(record)

    st.markdown("### Sensibilidade da projeção")
    st.caption(
        f"Corte em {baseline.cutoff_date:%d/%m/%Y}. Cada linha recalcula "
        "a projeção com uma mudança em relação à referência."
    )
    st.dataframe(records, hide_index=True, width="stretch")
