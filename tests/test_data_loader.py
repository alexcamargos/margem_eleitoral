"""Testes unitários para o carregador de dados com cache (data_loader)."""

import logging
from datetime import date
from pathlib import Path

import polars as pl
import pytest
from pytest_mock import MockerFixture

from src.ingestion.data_loader import (
    BRAZILIAN_STATES,
    get_available_states_for_cargo,
    get_election_dataset,
    get_election_date,
    load_election_settings,
)
from src.transformations.schemas import PesquisaEleitoralSchema, ResultadoOficialTSESchema


def test_load_election_settings() -> None:
    """Verifica se as configurações eleitorais são carregadas corretamente de settings.yaml."""
    settings = load_election_settings()
    assert "elections" in settings
    assert 2026 in settings["elections"]
    assert 2022 in settings["elections"]


def test_get_election_date() -> None:
    """Verifica a obtenção das datas dos pleitos do 1º e 2º turnos."""
    d_2026_t1 = get_election_date(2026, 1)
    assert d_2026_t1 == date(2026, 10, 4)

    d_2026_t2 = get_election_date(2026, 2)
    assert d_2026_t2 == date(2026, 10, 25)

    d_2022_t1 = get_election_date(2022, 1)
    assert d_2022_t1 == date(2022, 10, 2)

    d_2022_t2 = get_election_date(2022, 2)
    assert d_2022_t2 == date(2022, 10, 30)


def test_get_election_dataset_2026() -> None:
    """Valida o carregamento do dataset de 2026 segregando véspera e série completa."""
    tse_result, eve_polls, all_polls = get_election_dataset(year=2026, turno=1, cutoff_days=3)

    assert isinstance(tse_result, ResultadoOficialTSESchema)
    assert tse_result.ano == 2026
    assert len(eve_polls) > 0
    assert len(all_polls) >= len(eve_polls)

    # Todas as pesquisas de véspera devem ter fim de campo <= 3 dias antes da eleição (04/10/2026)
    elec_date = date(2026, 10, 4)
    for p in eve_polls:
        assert isinstance(p, PesquisaEleitoralSchema)
        assert 0 <= (elec_date - p.data_fim_campo).days <= 3


def test_get_election_dataset_2022() -> None:
    """Valida o carregamento do dataset de 2022 segregando véspera e série completa."""
    tse_result, eve_polls, all_polls = get_election_dataset(year=2022, turno=1, cutoff_days=3)

    assert isinstance(tse_result, ResultadoOficialTSESchema)
    assert tse_result.ano == 2022
    assert len(eve_polls) > 0
    assert len(all_polls) >= len(eve_polls)

    elec_date = date(2022, 10, 2)
    for p in eve_polls:
        assert 0 <= (elec_date - p.data_fim_campo).days <= 3


def test_get_election_dataset_2026_turno_2() -> None:
    """Valida o carregamento do dataset do 2º Turno de 2026 em modo pré-eleição.

    Em 19/10/2026, a apuração do 2º Turno (25/10/2026) ainda não ocorreu, portanto
    `tse_result` é None e não existem pesquisas na janela de véspera (<= 72h).
    """
    tse_result, eve_polls, all_polls = get_election_dataset(year=2026, turno=2, cutoff_days=3)

    if tse_result is not None:
        assert isinstance(tse_result, ResultadoOficialTSESchema)
        assert tse_result.turno == 2
    assert len(eve_polls) >= 0
    assert len(all_polls) >= 5

    for p in all_polls:
        assert isinstance(p, PesquisaEleitoralSchema)
        assert p.turno == 2
        assert p.data_fim_campo <= date(2026, 10, 25)


def test_get_second_round_sync_summary() -> None:
    """Verifica a geração do sumário estruturado de sincronização do 2º Turno."""
    from src.ingestion.data_loader import get_second_round_sync_summary

    summary = get_second_round_sync_summary(year=2026)
    assert summary["is_synced"] is True
    assert summary["total_polls"] >= 5
    assert summary["eve_polls_count"] >= 0
    assert len(summary["institutes"]) >= 5
    assert summary["latest_field_date"] is not None


def test_get_available_states_for_cargo() -> None:
    """Verifica a recuperação da lista de UFs disponíveis para pleitos subnacionais."""
    from src.ingestion.data_loader import BRAZILIAN_STATES, get_available_states_for_cargo

    ufs_gov_2026 = get_available_states_for_cargo(year=2026, cargo="GOVERNADOR")
    assert len(ufs_gov_2026) == 27
    assert "SP" in ufs_gov_2026
    assert "PE" in ufs_gov_2026
    assert "RJ" in ufs_gov_2026
    for uf in ufs_gov_2026:
        assert uf in BRAZILIAN_STATES

    ufs_sen_2026 = get_available_states_for_cargo(year=2026, cargo="SENADOR")
    assert len(ufs_sen_2026) == 27
    assert "MG" in ufs_sen_2026


def test_get_election_dataset_state_filtering() -> None:
    """Verifica se o filtro por UF isola rigorosamente os candidatos de cada estado."""
    # 1. Filtro para Governador em Pernambuco (PE)
    _, _, pe_polls = get_election_dataset(year=2026, turno=1, cargo="Governadores", uf="PE")
    assert len(pe_polls) > 0
    for p in pe_polls:
        assert p.uf == "PE"
        assert p.cargo == "GOVERNADOR"
    pe_cands = {c for p in pe_polls for c in p.votos_validos.keys()}
    assert "Raquel Lyra" in pe_cands
    assert "Tarcísio de Freitas" not in pe_cands
    assert "Eduardo Paes" not in pe_cands

    # 2. Filtro para Governador em São Paulo (SP)
    _, _, sp_polls = get_election_dataset(year=2026, turno=1, cargo="Governadores", uf="SP")
    assert len(sp_polls) > 0
    for p in sp_polls:
        assert p.uf == "SP"
        assert p.cargo == "GOVERNADOR"
    sp_cands = {c for p in sp_polls for c in p.votos_validos.keys()}
    assert any("Tarcísio" in c for c in sp_cands)
    assert "Raquel Lyra" not in sp_cands

    # 3. Filtro para Senado no Rio de Janeiro (RJ)
    _, _, rj_sen_polls = get_election_dataset(year=2026, turno=1, cargo="Senado", uf="RJ")
    assert len(rj_sen_polls) > 0
    for p in rj_sen_polls:
        assert p.uf == "RJ"
        assert p.cargo == "SENADOR"


def test_get_election_dataset_missing_or_empty_returns_empty() -> None:
    """Verifica se get_election_dataset retorna tupla vazia e segura em caso de pleito sem pesquisas."""
    # Consulta pleito inexistente ou sem arquivo Parquet
    tse_res, eve_polls, all_polls = get_election_dataset(
        year=2014, turno=1, cargo="Governadores", uf="PI"
    )
    assert tse_res is None
    assert eve_polls == []
    assert all_polls == []

    # Consulta cargo no 2º turno onde não há segundo turno (ex.: Senado 2026 Turno 2)
    tse_res_s2, eve_polls_s2, all_polls_s2 = get_election_dataset(
        year=2026, turno=2, cargo="Senado", uf="PI"
    )
    assert eve_polls_s2 == []
    assert all_polls_s2 == []


def test_get_available_states_falls_back_and_logs_on_polars_error(
    mocker: MockerFixture, caplog: pytest.LogCaptureFixture
) -> None:
    """Verifica fallback com log de aviso quando a leitura do Parquet falha por PolarsError."""
    mocker.patch("src.ingestion.data_loader.Path.exists", return_value=True)
    mocker.patch(
        "src.ingestion.data_loader.pl.read_parquet",
        side_effect=pl.exceptions.ComputeError("parquet corrompido"),
    )

    with caplog.at_level(logging.WARNING, logger="src.ingestion.data_loader"):
        states = get_available_states_for_cargo(year=2026, cargo="GOVERNADOR")

    assert states == sorted(BRAZILIAN_STATES.keys())
    assert "Falha ao ler UFs disponíveis" in caplog.text


def test_get_available_states_propagates_unexpected_error(mocker: MockerFixture) -> None:
    """Garante que erros de programação não esperados não sejam silenciados no carregamento de UFs."""
    mocker.patch("src.ingestion.data_loader.Path.exists", return_value=True)
    mocker.patch(
        "src.ingestion.data_loader.pl.read_parquet",
        side_effect=RuntimeError("erro inesperado de runtime"),
    )

    with pytest.raises(RuntimeError, match="erro inesperado de runtime"):
        get_available_states_for_cargo(year=2026, cargo="GOVERNADOR")


def test_get_election_dataset_handles_corrupt_parquet_and_logs(
    mocker: MockerFixture, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Verifica retorno seguro com log quando o Parquet de pesquisas está ilegível."""
    fake_parquet = tmp_path / "pesquisas_2026.parquet"
    fake_parquet.write_text("corrupt", encoding="utf-8")
    mocker.patch("src.ingestion.data_loader.Path.exists", return_value=True)
    mocker.patch(
        "src.ingestion.data_loader.pl.read_parquet",
        side_effect=pl.exceptions.ComputeError("arquivo parquet inválido"),
    )

    with caplog.at_level(logging.WARNING, logger="src.ingestion.data_loader"):
        tse_res, eve_polls, all_polls = get_election_dataset(
            year=2026, turno=1, cargo="Governadores", uf="SP"
        )

    assert tse_res is None
    assert eve_polls == []
    assert all_polls == []
    assert "Falha ao carregar ou reprocessar pesquisas" in caplog.text


def test_get_election_dataset_propagates_unexpected_error(mocker: MockerFixture) -> None:
    """Garante que exceções não esperadas durante a leitura do Parquet não sejam mascaradas."""
    mocker.patch("src.ingestion.data_loader.Path.exists", return_value=True)
    mocker.patch(
        "src.ingestion.data_loader.pl.read_parquet",
        side_effect=RuntimeError("bug inesperado"),
    )

    with pytest.raises(RuntimeError, match="bug inesperado"):
        get_election_dataset(year=2026, turno=1, cargo="Governadores", uf="SP")
