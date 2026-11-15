"""Extrator e gerenciador dos resultados oficiais de totalização do TSE.

Processa a apuração oficial do TSE consumindo diretamente os endpoints da API oficial
de divulgação de resultados (resultados.tse.jus.br) e persistindo snapshots brutos em data/raw/{year}/presidente.
"""

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx

from src.ingestion.base import BaseElectionDataExtractor
from src.transformations.normalizer import TaxonomyNormalizer
from src.transformations.schemas import ResultadoOficialTSESchema


class TSEResultsExtractor(BaseElectionDataExtractor):
    """Extrator de resultados consolidados de urnas emitidos oficialmente pelo TSE."""

    TSE_API_URL_2026_T1 = (
        "https://resultados.tse.jus.br/oficial/ele2026/6257/dados/br/br-c0001-e006257-u.json"
    )
    TSE_API_URL_2026_T2 = (
        "https://resultados.tse.jus.br/oficial/ele2026/6258/dados/br/br-c0001-e006258-u.json"
    )

    def __init__(self, year: int, turno: int = 1, raw_base_dir: str | Path | None = None) -> None:
        """Inicializa o extrator para o ano e turno especificados.

        Args:
            year: Ano eleitoral (ex.: 2026, 2022).
            turno: Turno da eleição (1 ou 2).
            raw_base_dir: Diretório base opcional para os dados brutos.

        Raises:
            ValueError: Se o turno for inválido.
        """
        super().__init__(year=int(year), raw_base_dir=raw_base_dir)
        turno_val = int(turno)
        if turno_val not in (1, 2):
            raise ValueError(f"Turno eleitoral inválido: {turno}. Esperado 1 ou 2.")
        self.turno = turno_val
        self.normalizer = TaxonomyNormalizer()

    def fetch_from_tse_api(self) -> ResultadoOficialTSESchema:
        """Consome a API oficial de resultados do TSE para o ano e turno configurados.

        Baixa o arquivo JSON oficial de totalização (br-c0001-e006257-u.json ou br-c0001-e006258-u.json),
        salva o snapshot bruto em data/raw/2026/presidente/ e extrai os percentuais e votos oficiais.

        Returns:
            ResultadoOficialTSESchema: Contrato validado com os dados da apuração oficial.

        Raises:
            httpx.HTTPError: Se houver falha de rede ou timeout na requisição.
            ValueError: Se a estrutura JSON retornada pelo TSE for incompatível.
        """
        if self.year != 2026 or self.turno not in (1, 2):
            raise ValueError(
                f"Download da API do TSE implementado para o ciclo 2026 (T1 e T2). "
                f"Parâmetros informados: {self.year} (Turno {self.turno})."
            )

        election_code = "6257" if self.turno == 1 else "6258"
        api_url = self.TSE_API_URL_2026_T1 if self.turno == 1 else self.TSE_API_URL_2026_T2

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) margem_eleitoral/0.1.0",
            "Accept": "application/json, text/plain, */*",
        }

        with httpx.Client(timeout=15.0, follow_redirects=True) as client:
            resp = client.get(api_url, headers=headers)
            resp.raise_for_status()
            data: dict[str, Any] = resp.json()

        if str(data.get("ele")) != election_code or str(data.get("t")) != str(self.turno):
            raise ValueError("A resposta do TSE não corresponde à eleição e turno solicitados.")
        sections = data.get("s", {})
        try:
            total, totalizadas = int(sections["ts"]), int(sections["st"])
            if total <= 0 or not 0 <= totalizadas <= total:
                raise ValueError("Contagem de seções inválida")
            generated = datetime.strptime(f"{data['dg']} {data['hg']}", "%d/%m/%Y %H:%M:%S")
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Resposta do TSE sem indicadores de totalização válidos.") from exc
        if data.get("and") not in {"a", "f"}:
            raise ValueError("Estado da apuração do TSE ausente ou desconhecido.")
        completed = data["and"] == "f" and totalizadas == total
        collected = datetime.now(timezone(timedelta(hours=-3)))
        digest = hashlib.sha256(resp.content).hexdigest()

        # Parsing dos blocos de votação oficial
        v_block = data.get("v", {})
        e_block = data.get("e", {})
        try:
            total_validos = int(v_block["vv"])
            total_brancos = int(v_block["vb"])
            total_nulos = int(v_block["tvn"])
            total_abstencoes = int(e_block["a"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Resposta do TSE sem totais de votação válidos.") from exc

        carg_list = data.get("carg", [])
        if not carg_list:
            raise ValueError("Bloco 'carg' não encontrado na resposta oficial do TSE.")

        carg = carg_list[0]
        cands_raw: list[tuple[str, float, int]] = []

        for agr in carg.get("agr", []):
            for par in agr.get("par", []):
                for c in par.get("cand", []):
                    raw_name = c.get("nmu") or c.get("nm") or "DESCONHECIDO"
                    cand_name = self.normalizer.normalize_candidate(raw_name)
                    pct_val = float(c.get("pvap", "0.0").replace(",", "."))
                    votos_val = int(c.get("vap", 0))
                    cands_raw.append((cand_name, pct_val, votos_val))

        cands_raw.sort(key=lambda x: x[1], reverse=True)

        resultado_nominal: dict[str, float] = {}
        for name, pct, _ in cands_raw:
            if self.turno == 2:
                resultado_nominal[name] = pct
            elif pct >= 0.25:
                resultado_nominal[name] = pct

        if self.turno == 1:
            # Agrupa candidatos minoritários (< 0.25%) em Outros para fechar exatamente 100.0%
            soma_principais = sum(resultado_nominal.values())
            if round(100.0 - soma_principais, 2) > 0:
                resultado_nominal["Outros"] = round(100.0 - soma_principais, 2)

        result_obj = ResultadoOficialTSESchema(
            cargo="PRESIDENTE",
            turno=self.turno,
            ano=self.year,
            total_votos_validos=total_validos,
            total_brancos=total_brancos,
            total_nulos=total_nulos,
            total_abstencoes=total_abstencoes,
            resultado_nominal=resultado_nominal,
            apuracao_concluida=completed,
            fonte_url=api_url,
            fonte_gerada_em=generated.replace(tzinfo=timezone(timedelta(hours=-3))).isoformat(),
            coletado_em=collected.isoformat(),
            secoes_totalizadas_pct=100.0 * totalizadas / total,
            status_fonte=data["and"],
            snapshot_sha256=digest,
        )

        # O nome por hash preserva cada resposta exatamente como recebida.
        raw_api_file = self.raw_dir / f"br-c0001-e00{election_code}-u-{digest}.json"
        raw_api_file.write_bytes(resp.content)

        # Salva o arquivo de apuração normalizado em data/raw/2026/presidente/resultado_tse_2026_t{turno}.json
        local_target = self.raw_dir / f"resultado_tse_{self.year}_t{self.turno}.json"
        local_target.write_text(result_obj.model_dump_json(indent=2), encoding="utf-8")

        return result_obj

    def extract_and_transform(self) -> ResultadoOficialTSESchema | None:
        """Carrega, valida e retorna a totalização oficial do TSE para o ano e turno.

        Para 2026 (Turnos 1 e 2), consulta primeiramente a API oficial do TSE em tempo real
        com fallback para o snapshot bruto local caso a rede esteja indisponível.

        Returns:
            ResultadoOficialTSESchema: Contrato validado contendo a apuração oficial do TSE.

        Raises:
            FileNotFoundError: Se o snapshot de dados brutos da apuração não for localizado.
            ValueError: Se os dados brutos violarem os invariantes de validação.
        """
        if self.year == 2026 and self.turno in (1, 2):
            try:
                return self.fetch_from_tse_api()
            except (httpx.HTTPError, json.JSONDecodeError, ValueError, OSError):
                # Fallback para snapshot local se a requisição à API falhar
                pass

        json_filename = f"resultado_tse_{self.year}_t{self.turno}.json"
        raw_file = self.raw_dir / json_filename

        if not raw_file.exists():
            if int(self.year) == 2026 and int(self.turno) == 2:
                return ResultadoOficialTSESchema(
                    cargo="PRESIDENTE",
                    turno=2,
                    ano=2026,
                    total_votos_validos=0,
                    total_brancos=0,
                    total_nulos=0,
                    total_abstencoes=0,
                    resultado_nominal={},
                    apuracao_concluida=False,
                )
            raise FileNotFoundError(
                f"Arquivo de apuração oficial não encontrado em: {raw_file}. "
                f"Certifique-se de que o snapshot bruto correspondente exista em data/raw/{self.year}/presidente/."
            )

        with open(raw_file, encoding="utf-8") as f:
            raw_data = json.load(f)

        return ResultadoOficialTSESchema(**raw_data)

    def save_processed(
        self, dest_path: Path | None = None, result: ResultadoOficialTSESchema | None = None
    ) -> Path | None:
        """Exporta o resultado oficial processado para arquivo JSON padronizado.

        Args:
            dest_path: Caminho de destino opcional. Se None, utiliza data/processed/{year}/presidente/resultado_oficial_{year}_t{turno}.json.

        Returns:
            Path: Caminho do arquivo gravado.

        Raises:
            OSError: Se falhar a gravação em disco.
        """
        result = result if result is not None else self.extract_and_transform()
        if result is None:
            return None
        if dest_path is None:
            repo_root = Path(__file__).resolve().parent.parent.parent
            processed_dir = repo_root / "data" / "processed" / str(self.year) / "presidente"
            processed_dir.mkdir(parents=True, exist_ok=True)
            dest_path = processed_dir / f"resultado_oficial_{self.year}_t{self.turno}.json"

        dest_path.write_text(result.model_dump_json(indent=2), encoding="utf-8")
        return dest_path
