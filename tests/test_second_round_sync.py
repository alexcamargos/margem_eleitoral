"""Testes unitários para o serviço de sincronização automática de pesquisas do 2º Turno junto ao TSE."""

from pathlib import Path
from shutil import copyfile

import httpx
import polars as pl
import pytest
from pytest_mock import MockerFixture

from src.ingestion.pesqele_collector import PesqEleCollector
from src.transformations.schemas import PesquisaEleitoralSchema


@pytest.fixture
def local_collector(tmp_path: Path, mocker: MockerFixture) -> PesqEleCollector:
    """Prepara uma cópia descartável da base usada pela sincronização legada.

    Args:
        tmp_path: Diretório temporário do teste.
        mocker: Redireciona as gravações do coletor.

    Returns:
        Coletor com entradas e saídas isoladas.

    Raises:
        OSError: Se a cópia dos arquivos não for possível.
    """
    raw = Path(__file__).resolve().parents[1] / "data" / "raw" / "2026"
    copyfile(
        raw / "presidente" / "pesquisas_publicadas_2026.csv",
        tmp_path / "pesquisas_publicadas_2026.csv",
    )
    copyfile(
        raw / "compartilhado" / "tse_pesqele_registros_2026.csv",
        tmp_path / "tse_pesqele_registros_2026.csv",
    )
    collector = PesqEleCollector(2026, raw_base_dir=tmp_path)
    save = collector.save_processed
    mocker.patch.object(
        collector,
        "save_processed",
        side_effect=lambda: save(tmp_path / "pesquisas_2026.parquet"),
    )
    return collector


def test_sync_official_second_round_polls_structure(
    local_collector: PesqEleCollector,
) -> None:
    """Valida a estrutura e conformidade dos dados de 2º Turno sincronizados do TSE."""
    polls = local_collector.sync_official_second_round_polls(force_download=False)

    assert len(polls) >= 5
    for p in polls:
        assert isinstance(p, PesquisaEleitoralSchema)
        assert p.turno == 2
        assert p.ano == 2026
        assert p.cargo == "PRESIDENTE"
        assert "Flávio Bolsonaro" in p.votos_validos
        assert "Lula" in p.votos_validos
        assert p.tamanho_amostra >= 500
        assert p.margem_erro_declarada > 0.0
        assert p.deff_estimado >= 1.2

        # Valida invariante de votos válidos somando 100%
        soma_validos = sum(p.votos_validos.values())
        assert 99.8 <= soma_validos <= 100.2


def test_sync_second_round_polls_invalid_year() -> None:
    """Verifica se anos incompatíveis levantam ValueError na sincronização do 2º Turno."""
    collector = PesqEleCollector(year=2022)
    try:
        collector.sync_official_second_round_polls()
        assert False, "Deveria ter levantado ValueError para ano diferente de 2026."
    except ValueError as e:
        assert "2026" in str(e)


def test_sync_second_round_polls_network_fallback(
    mocker: MockerFixture, local_collector: PesqEleCollector
) -> None:
    """Valida a resiliência a falhas de rede com fallback local caso o CDN do TSE falhe.

    Args:
        mocker: Fixture do pytest-mock para interceptação de chamadas externas.
    """
    mocker.patch(
        "src.ingestion.pesqele_collector.PesqEleCollector.download_official_tse_pesqele_data",
        side_effect=httpx.ConnectError(
            "Simulação de indisponibilidade no CDN de Dados Abertos do TSE"
        ),
    )

    polls = local_collector.sync_official_second_round_polls(force_download=True)

    assert len(polls) >= 5
    assert all(p.turno == 2 for p in polls)


def test_sync_second_round_polls_persistence(
    local_collector: PesqEleCollector, tmp_path: Path
) -> None:
    """Valida a persistência do Parquet em um diretório isolado.

    Args:
        local_collector: Coletor com entradas e saídas isoladas.
        tmp_path: Diretório que recebe o Parquet.

    Returns:
        None.

    Raises:
        AssertionError: Se a sincronização não persistir o Parquet esperado.
    """
    parquet_path = tmp_path / "pesquisas_2026.parquet"
    local_collector.sync_official_second_round_polls(force_download=False)
    assert parquet_path.exists()
    df = pl.read_parquet(parquet_path)
    assert "turno" in df.columns
    assert df.filter(pl.col("turno") == 2).height >= 5
