"""Recebe um feed externo e preserva pesquisas para conferência editorial.

Args:
    Nenhum.

Returns:
    Nenhum.

Raises:
    Nenhuma exceção na importação do módulo.
"""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import httpx


class WebPollExtractor:
    """Coleta uma versão do feed sem publicar suas estimativas derivadas.

    Args:
        year: Ano do pleito.
        feed_url: Endereço do feed de descoberta.
        data_dir: Raiz das camadas de dados, opcional em testes.

    Returns:
        Extrator configurado para o ciclo informado.

    Raises:
        ValueError: Se a URL não usar HTTPS.
    """

    def __init__(
        self,
        year: int,
        feed_url: str,
        data_dir: Path | None = None,
    ) -> None:
        """Configura os caminhos de coleta.

        Args:
            year: Ano do pleito.
            feed_url: Endereço HTTPS.
            data_dir: Raiz das camadas de dados.

        Returns:
            None.

        Raises:
            ValueError: Se a URL não usar HTTPS.
        """
        if not feed_url.startswith("https://"):
            raise ValueError("A URL do feed deve usar HTTPS.")
        self.year = year
        self.feed_url = feed_url
        self.data_dir = (
            data_dir or Path(__file__).resolve().parents[2] / "data"
        )

    def sync(self) -> Path:
        """Preserva a resposta e cria um inventário para conferência.

        Args:
            Nenhum.

        Returns:
            Caminho do inventário intermediário desta coleta.

        Raises:
            httpx.HTTPError: Se o download falhar.
            ValueError: Se o formato da resposta não for compatível.
            OSError: Se a coleta não puder ser gravada.
        """
        response = httpx.get(
            self.feed_url, timeout=30.0, follow_redirects=True
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or not isinstance(
            payload.get("pesquisas"), list
        ):
            raise ValueError("O feed precisa conter a lista pesquisas.")
        history = payload.get("primeiro_turno") or {}
        if not isinstance(history, dict) or not isinstance(
            history.get("pesquisas", []), list
        ):
            raise ValueError(
                "O histórico do primeiro turno precisa ser uma lista."
            )

        collected_at = datetime.now(UTC)
        digest = hashlib.sha256(response.content).hexdigest()
        version = f"{collected_at:%Y%m%dT%H%M%S%fZ}-{digest}"
        raw_dir = (
            self.data_dir
            / "raw"
            / str(self.year)
            / "presidente"
            / "feed_snapshots"
        )
        raw_dir.mkdir(parents=True, exist_ok=True)
        metadata = {
            "url": self.feed_url,
            "url_final": str(response.url),
            "coletado_em": collected_at.isoformat(),
            "sha256": digest,
            "atualizado_em_na_fonte": payload.get("atualizado_em"),
        }
        interim = self.data_dir / "interim" / str(self.year) / "presidente"
        interim.mkdir(parents=True, exist_ok=True)

        with TemporaryDirectory(dir=raw_dir) as temporary:
            staging = Path(temporary) / version
            staging.mkdir()
            (staging / "resposta.json").write_bytes(response.content)
            (staging / "coleta.json").write_text(
                json.dumps(metadata, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            staging.rename(raw_dir / version)

        inventory = interim / f"descoberta_{version}.json"
        result = {
            "coleta": metadata,
            "primeiro_turno_parcial": [
                _pick_fields(row, ("data", "instituto", "lula", "flavio", "n"))
                for row in history.get("pesquisas", [])
            ],
            "segundo_turno": [
                _pick_fields(row, DISCOVERY_FIELDS)
                for row in payload["pesquisas"]
            ],
        }
        with TemporaryDirectory(dir=interim) as temporary:
            output = Path(temporary) / inventory.name
            output.write_text(
                json.dumps(result, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            output.replace(inventory)
        return inventory


DISCOVERY_FIELDS = (
    "registro_tse",
    "instituto",
    "data_campo_inicio",
    "data_campo_fim",
    "data_divulgacao",
    "amostra_n",
    "margem_erro_pp",
    "nivel_confianca",
    "modo",
    "base_percentual",
    "pct_a",
    "pct_b",
    "pct_branco_nulo",
    "pct_indeciso",
    "urls",
)


def _pick_fields(
    row: dict[str, Any], fields: tuple[str, ...]
) -> dict[str, Any]:
    """Seleciona somente campos de pesquisa declarados pela fonte.

    Args:
        row: Entrada da lista de pesquisas.
        fields: Campos aceitos na etapa de descoberta.

    Returns:
        Campos disponíveis, com status inicial de conferência.

    Raises:
        ValueError: Se a entrada não for um objeto JSON.
    """
    if not isinstance(row, dict):
        raise ValueError("Cada pesquisa na lista deve ser um objeto JSON.")
    return {
        **{field: row[field] for field in fields if field in row},
        "conferencia": "pendente",
    }
