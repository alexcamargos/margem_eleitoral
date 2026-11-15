"""Verifica a origem e o estado de totalização sem depender da rede."""

import hashlib
import json
from pathlib import Path

import httpx
import pytest

from src.ingestion.tse_results import TSEResultsExtractor


def _payload() -> dict:
    snapshots = Path(__file__).resolve().parents[1] / "data/raw/2026/presidente"
    snapshot = next(snapshots.glob("br-c0001-e006258-u-*.json"))
    return json.loads(snapshot.read_bytes())


def _mock_response(monkeypatch: pytest.MonkeyPatch, payload: dict) -> bytes:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    class Client:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def get(self, url, **kwargs):
            return httpx.Response(200, content=body, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "Client", Client)
    return body


def test_completed_result_records_snapshot_and_source(tmp_path, monkeypatch):
    body = _mock_response(monkeypatch, _payload())
    extractor = TSEResultsExtractor(2026, 2, raw_base_dir=tmp_path)
    result = extractor.fetch_from_tse_api()
    assert result.apuracao_concluida
    assert result.secoes_totalizadas_pct == 100
    assert result.fonte_gerada_em == "2026-10-25T23:27:02-03:00"
    assert result.snapshot_sha256 == hashlib.sha256(body).hexdigest()
    assert next(tmp_path.rglob(f"*{result.snapshot_sha256}.json")).read_bytes() == body


def test_partial_result_is_not_completed(tmp_path, monkeypatch):
    payload = _payload()
    payload["and"] = "a"
    payload["s"]["st"] = str(int(payload["s"]["ts"]) - 1)
    _mock_response(monkeypatch, payload)
    result = TSEResultsExtractor(2026, 2, raw_base_dir=tmp_path).fetch_from_tse_api()
    assert not result.apuracao_concluida
    assert result.secoes_totalizadas_pct < 100


def test_missing_totalization_is_rejected(tmp_path, monkeypatch):
    payload = _payload()
    del payload["s"]["st"]
    _mock_response(monkeypatch, payload)
    with pytest.raises(ValueError, match="totalização"):
        TSEResultsExtractor(2026, 2, raw_base_dir=tmp_path).fetch_from_tse_api()
