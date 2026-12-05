"""Mostra as etapas da estimativa pontual calculada pelo modelo local.

Args:
    Nenhum.

Returns:
    Nenhum.

Raises:
    Nenhuma exceção na importação do módulo.
"""

import plotly.graph_objects as go
import streamlit as st

from src.analytics.predictive_model import ElectionForecastResult


def create_waterfall_projection_chart(
    forecast: ElectionForecastResult,
) -> go.Figure | None:
    """Plota mudanças que recompõem a estimativa apresentada na previsão.

    Args:
        forecast: Resultado da execução local do modelo.

    Returns:
        Gráfico reconciliado com a previsão, quando disponível.

    Raises:
        Nenhuma exceção própria.
    """
    leader = forecast.vencedor_previsto
    stages = [
        (name, round(estimates[leader], 2))
        for name, estimates in forecast.etapas_projecao.items()
        if leader in estimates
    ]
    if len(stages) < 2:
        return None

    estimate = next(
        (
            item.voto_esperado
            for item in forecast.candidatos
            if item.candidato == leader
        ),
        None,
    )
    if stages[-1][1] != estimate:
        return None

    labels, values = zip(*stages)
    changes = [values[0]] + [
        round(current - previous, 2)
        for previous, current in zip(values, values[1:])
    ]
    fig = go.Figure(
        go.Waterfall(
            x=[*labels[:-1], "Ajuste geográfico", labels[-1]],
            y=[*changes, 0.0],
            measure=["absolute", *(["relative"] * (len(stages) - 1)), "total"],
            text=[
                f"{values[0]:.2f}%",
                *[f"{v:+.2f} p.p." for v in changes[1:]],
                f"{values[-1]:.2f}%",
            ],
            textposition="outside",
        )
    )
    fig.update_layout(
        title_text=leader,
        yaxis_title="Votos válidos (%)",
        margin=dict(t=45, b=20, l=20, r=20),
    )
    return fig


def render_waterfall_projection_breakdown(
    forecast: ElectionForecastResult,
) -> None:
    """Exibe as etapas da própria previsão selecionada.

    Args:
        forecast: Previsão que alimenta os cartões do painel.

    Returns:
        None.

    Raises:
        Nenhuma exceção própria.
    """
    fig = create_waterfall_projection_chart(forecast)
    if fig is None:
        return
    st.markdown("### Como a projeção foi calculada")
    st.plotly_chart(fig, width="stretch")
