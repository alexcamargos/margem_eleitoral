"""Ponto de entrada unificado do projeto Margem Eleitoral.

Centraliza a inicialização da aplicação interativa Streamlit (inclusive via
`streamlit run main.py` ou Streamlit Community Cloud) e o despacho dos
subcomandos da CLI (`status`, `sync`, `add-poll`, `audit`, `process`,
`predict` e `collect`).
"""

import importlib
import sys
from collections.abc import Sequence
from pathlib import Path

# Garante que a raiz do repositório esteja no sys.path para o Streamlit Cloud
_repo_root = Path(__file__).resolve().parent
if str(_repo_root) not in sys.path:
    sys.path.insert(0, str(_repo_root))

import streamlit as st  # noqa: E402

import src.presentation.app as _app_mod  # noqa: E402
from src.cli import CLI_SUBCOMMANDS  # noqa: E402
from src.cli import main as cli_main  # noqa: E402


def _run_streamlit_runtime() -> None:
    """Renderiza a página ativa quando executada dentro de um runtime Streamlit."""
    if "pytest" not in sys.modules:
        for name, mod in list(sys.modules.items()):
            if name.startswith("src.") and mod is not None:
                try:
                    importlib.reload(mod)
                except (ImportError, ModuleNotFoundError):
                    pass
    _app_mod.main()


def _print_help() -> None:
    """Exibe a ajuda unificada dos modos de execução disponíveis em main.py."""
    subcommands = ", ".join(CLI_SUBCOMMANDS)
    print(
        "Uso: uv run python main.py [app | <subcomando>] [opções]\n\n"
        "Modos de execução:\n"
        "  (sem argumentos) ou app  Inicia a aplicação interativa Streamlit\n"
        f"  <subcomando>             Executa a CLI margem ({subcommands})\n\n"
        "Exemplos:\n"
        "  uv run python main.py\n"
        "  uv run python main.py app --server.port 8502\n"
        "  uv run streamlit run main.py\n"
        "  uv run python main.py collect --cargos presidente governador senador\n"
        "  uv run python main.py status --year 2026 --turno 2\n"
    )


def main(argv: Sequence[str] | None = None) -> None:
    """Despacha a execução entre o runtime Streamlit e os subcomandos da CLI.

    Args:
        argv: Lista opcional de argumentos de linha de comando. Quando omitida,
            utiliza ``sys.argv[1:]``.

    Raises:
        SystemExit: Ao finalizar a execução do servidor Streamlit ou da CLI.
    """
    if st.runtime.exists():
        _run_streamlit_runtime()
        return

    args = list(sys.argv[1:] if argv is None else argv)

    if args and args[0] in {"-h", "--help"}:
        _print_help()
        return

    if args and args[0] in CLI_SUBCOMMANDS:
        sys.argv = [sys.argv[0], *args]
        cli_main()
        return

    if args and args[0] in {"app", "ui"}:
        sys.argv = [sys.argv[0], *args[1:]]
    elif argv is not None:
        sys.argv = [sys.argv[0], *args]

    print(
        "Iniciando Margem Eleitoral (Auditoria e Storytelling Científico de Pesquisas Eleitorais)..."
    )
    _app_mod.run()


if __name__ == "__main__":
    main()
