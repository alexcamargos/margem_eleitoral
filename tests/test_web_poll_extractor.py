"""Verifica a coleta e a publicação de pesquisas em diretórios de teste.

Args:
    Nenhum.

Returns:
    Nenhum.

Raises:
    Nenhuma exceção na importação do módulo.
"""

import hashlib
import json
from pathlib import Path

import httpx
import polars as pl
from pytest_mock import MockerFixture

from src.ingestion.curated_edition import build_edition
from src.ingestion.data_loader import polars_to_polls
from src.ingestion.web_poll_extractor import WebPollExtractor
from src.transformations.schemas import PesquisaEleitoralSchema


def test_collect_feed_preserves_bytes_and_keeps_partial_history(
    tmp_path: Path, mocker: MockerFixture
) -> None:
    """A coleta preserva os dados declarados e não promove registros.

    Args:
        tmp_path: Diretório temporário do teste.
        mocker: Substitui a chamada HTTP por uma resposta controlada.

    Returns:
        None.

    Raises:
        AssertionError: Se a coleta completar campos ou alterar a resposta.
    """
    url = "https://example.com/pesquisas.json"
    raw = (
        b'{ "pesquisas":[{"registro_tse":"BR-12345/2026","pct_a":49,'
        b'"base_percentual":"votos_validos","p_validos_a":0.49,'
        b'"verificado":true}], "primeiro_turno":{"pesquisas":'
        b'[{"lula":42,"flavio":39,"data":"2026-09-20"}]}, "hoje":{} }\n'
    )
    mocker.patch(
        "src.ingestion.web_poll_extractor.httpx.get",
        return_value=httpx.Response(
            200, content=raw, request=httpx.Request("GET", url)
        ),
    )

    inventory = WebPollExtractor(2026, url, tmp_path).sync()
    result = json.loads(inventory.read_text(encoding="utf-8"))
    assert result["segundo_turno"] == [
        {
            "registro_tse": "BR-12345/2026",
            "pct_a": 49,
            "base_percentual": "votos_validos",
            "conferencia": "pendente",
        }
    ]
    assert result["primeiro_turno_parcial"] == [
        {
            "data": "2026-09-20",
            "lula": 42,
            "flavio": 39,
            "conferencia": "pendente",
        }
    ]
    assert "hoje" not in result
    assert result["coleta"]["sha256"] == hashlib.sha256(raw).hexdigest()
    assert next(tmp_path.rglob("resposta.json")).read_bytes() == raw
    assert not list(tmp_path.rglob("*.parquet"))


def test_edition_preserves_valid_only_and_ignores_pending_rows(
    tmp_path: Path,
    mocker: MockerFixture,
    sample_eve_polls_2026: list[PesquisaEleitoralSchema],
) -> None:
    """O Parquet só recebe dados conferidos com sua base original.

    Args:
        tmp_path: Diretório temporário do teste.
        mocker: Substitui a leitura do censo.
        sample_eve_polls_2026: Pesquisas fictícias usadas exclusivamente no teste.

    Returns:
        None.

    Raises:
        AssertionError: Se a edição promover uma pesquisa pendente ou criar totais.
    """
    poll = sample_eve_polls_2026[0]
    data = poll.model_dump(mode="json")
    data.update(
        votos_totais={},
        percentual_brancos_nulos=None,
        percentual_indecisos=None,
        url_fonte_publicacao="https://example.com/relatorio",
        url_tse_pesqele=f"https://pesqele.tse.jus.br/pesqele-consulta?id={poll.id_registro_tse}",
    )
    mocker.patch(
        "src.ingestion.curated_edition.PesqEleCollector.get_tse_registration_census",
        return_value=pl.DataFrame(
            [
                {
                    "id_registro_tse": poll.id_registro_tse,
                    "uf_registro": "BR",
                    "tamanho_amostra": poll.tamanho_amostra,
                    "data_inicio_campo": poll.data_inicio_campo.isoformat(),
                    "data_fim_campo": poll.data_fim_campo.isoformat(),
                    "instituto_nome_fantasia": poll.instituto_nome_fantasia,
                }
            ]
        ),
    )
    reviews = tmp_path / "revisao.json"
    reviews.write_text(
        json.dumps(
            {
                "ano": 2026,
                "conferido_em": "2026-11-26",
                "responsavel": "Fixture",
                "pesquisas": [
                    {
                        "situacao": "aprovada",
                        "dados": data,
                        "cenario_completo": True,
                        "conferencia_registro": "Conferido na fixture",
                        "conferencia_publicacao": "Conferido na fixture",
                    },
                    {"situacao": "pendente"},
                ],
            }
        ),
        encoding="utf-8",
    )
    edition = build_edition(2026, reviews, tmp_path)
    [published] = polars_to_polls(pl.read_parquet(edition))
    assert published.votos_totais == {}
    assert published.votos_validos == poll.votos_validos
    assert published.validos_publicados is True
    assert published.percentual_indecisos is None
