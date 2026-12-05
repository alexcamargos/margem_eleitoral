"""Gera a edição presidencial a partir da conferência das fontes originais.

Args:
    Nenhum.

Returns:
    Nenhum.

Raises:
    Nenhuma exceção na importação do módulo.
"""

import hashlib
import json
from datetime import UTC, date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

import polars as pl

from src.ingestion.pesqele_collector import PesqEleCollector
from src.transformations.normalizer import TaxonomyNormalizer
from src.transformations.schemas import PesquisaEleitoralSchema
from src.transformations.valid_votes import calculate_valid_votes


def build_edition(
    year: int, reviews_path: Path, data_dir: Path | None = None
) -> Path:
    """Valida, identifica e grava as pesquisas aprovadas para uma edição.

    Args:
        year: Ano da edição presidencial.
        reviews_path: JSON com as decisões editoriais e os dados conferidos.
        data_dir: Raiz opcional dos artefatos de saída.

    Returns:
        Caminho do Parquet publicado localmente.

    Raises:
        KeyError: Se faltar um campo de conferência obrigatório.
        ValueError: Se uma decisão ou uma pesquisa não for válida.
        OSError: Se o manifesto ou o Parquet não puderem ser acessados.
    """
    if year != 2026:
        raise ValueError(
            "A curadoria por manifesto está configurada para 2026."
        )
    contents = reviews_path.read_bytes()
    reviews = json.loads(contents.decode("utf-8-sig"))
    reviewed_on = date.fromisoformat(reviews["conferido_em"])
    reviewer = reviews["responsavel"].strip()
    if int(reviews["ano"]) != year or not reviewer:
        raise ValueError("Confira o ano e o responsável pela revisão.")
    if not isinstance(reviews["pesquisas"], list):
        raise ValueError("O manifesto precisa listar as pesquisas.")

    normalizer = TaxonomyNormalizer()
    registry_rows = PesqEleCollector(year).get_tse_registration_census()
    if registry_rows.is_empty():
        raise ValueError("O censo presidencial do PesqEle está indisponível.")
    census = {
        item["id_registro_tse"]: item
        for item in registry_rows.iter_rows(named=True)
    }
    polls = []
    protocols = set()
    for row in reviews["pesquisas"]:
        if row["situacao"] != "aprovada":
            continue

        payload = dict(row["dados"])
        protocol = payload["id_registro_tse"]
        source = urlsplit(payload["url_fonte_publicacao"])
        registry = urlsplit(payload["url_tse_pesqele"])
        if (
            protocol in protocols
            or not protocol.endswith(f"/{year}")
            or source.scheme != "https"
            or not source.hostname
            or not source.path.strip("/")
            or registry.scheme != "https"
            or registry.hostname != "pesqele.tse.jus.br"
            or parse_qs(registry.query).get("id") != [protocol]
            or not row["conferencia_registro"].strip()
            or not row["conferencia_publicacao"].strip()
        ):
            raise ValueError(
                f"Conferência ou identidade incompleta em {protocol}."
            )

        for field in ("votos_totais", "votos_validos"):
            votes = {
                normalizer.normalize_candidate(key): value
                for key, value in payload.get(field, {}).items()
            }
            if len(votes) != len(payload.get(field, {})) or any(
                not 0 <= value <= 100 for value in votes.values()
            ):
                raise ValueError(
                    f"Percentuais ou nomes inválidos em {protocol}."
                )
            payload[field] = votes

        total = payload["votos_totais"]
        valid = payload["votos_validos"]
        payload["validos_publicados"] = bool(valid)
        if sum(total.values()) > 102 or (
            total and valid and total.keys() != valid.keys()
        ):
            raise ValueError(
                f"Cenários de totais e válidos incompatíveis em {protocol}."
            )
        if not valid and total:
            payload["votos_validos"] = calculate_valid_votes(
                total,
                payload["percentual_brancos_nulos"] or 0.0,
                payload["percentual_indecisos"] or 0.0,
            )
        elif not 98 <= sum(valid.values()) <= 102:
            raise ValueError(f"Votos válidos incompletos em {protocol}.")

        poll = PesquisaEleitoralSchema.model_validate(
            {
                **payload,
                "ano": year,
                "cargo": "PRESIDENTE",
                "verificado_tse": True,
            }
        )
        record = census.get(protocol)
        if record is None or not record["uf_registro"]:
            raise ValueError(
                f"Protocolo ou unidade ausente do censo em {protocol}."
            )
        same_metadata = (
            poll.tamanho_amostra == record["tamanho_amostra"]
            and poll.data_inicio_campo.isoformat()
            == record["data_inicio_campo"]
            and poll.data_fim_campo.isoformat() == record["data_fim_campo"]
            and poll.instituto_nome_fantasia
            == record["instituto_nome_fantasia"]
            and poll.uf == record["uf_registro"]
        )
        if (
            not same_metadata
            and not row.get("divergencia_registro", "").strip()
        ):
            raise ValueError(
                f"Documente as diferenças em relação ao PesqEle em {protocol}."
            )
        if poll.turno == 2 and set(poll.votos_validos) != {
            "Lula",
            "Flávio Bolsonaro",
        }:
            raise ValueError(
                f"Finalistas incompatíveis com a edição de 2026 em {protocol}."
            )
        if poll.data_divulgacao > reviewed_on:
            raise ValueError(
                f"Conferência anterior à divulgação em {protocol}."
            )
        if poll.turno == 1 and not row.get("cenario_completo"):
            raise ValueError(
                f"Cenário de primeiro turno incompleto em {protocol}."
            )
        protocols.add(protocol)
        polls.append(poll)

    if not polls:
        raise ValueError("A edição precisa de ao menos uma pesquisa aprovada.")

    digest = hashlib.sha256(contents).hexdigest()
    generated_at = datetime.now(UTC).isoformat()
    frame = PesqEleCollector.polls_to_polars(polls).with_columns(
        pl.lit(generated_at).alias("edicao_gerada_em"),
        pl.lit(digest).alias("edicao_sha256"),
        pl.lit(reviewed_on).alias("conferencia_em"),
    )
    root = data_dir or Path(__file__).resolve().parents[2] / "data"
    output_dir = root / "processed" / str(year) / "presidente"
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / f"edicao_{year}.parquet"
    with TemporaryDirectory(dir=output_dir) as temporary:
        staging = Path(temporary) / destination.name
        frame.write_parquet(staging)
        staging.replace(destination)
    return destination
