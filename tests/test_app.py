"""Testes unitários para o módulo principal da aplicação Streamlit e o entrypoint main.py."""

import logging

import polars as pl
import pytest
from pytest_mock import MockerFixture

from src.presentation.app import (
    _load_dataset_safely,
    apply_custom_css,
    init_session_state,
    main,
    run,
)


def test_init_session_state(mocker: MockerFixture) -> None:
    """Verifica se o estado de sessão é inicializado corretamente.

    Args:
        mocker: Fixture do pytest-mock.
    """
    mock_state = {}
    mocker.patch("streamlit.session_state", mock_state)
    init_session_state()
    assert "polls_synced_r2" in mock_state
    assert mock_state["polls_synced_r2"] is False


def test_apply_custom_css(mocker: MockerFixture) -> None:
    """Verifica a aplicação de estilos CSS no Streamlit.

    Args:
        mocker: Fixture do pytest-mock.
    """
    mock_md = mocker.patch("streamlit.markdown")
    apply_custom_css()
    assert mock_md.called
    assert "stApp" in mock_md.call_args[0][0]


def test_main_render_flow(mocker: MockerFixture) -> None:
    """Verifica o fluxo completo de renderização da aplicação principal.

    Args:
        mocker: Fixture do pytest-mock.
    """
    mocker.patch("streamlit.set_page_config")
    mocker.patch("streamlit.session_state", {"polls_synced_r2": True})
    mocker.patch("streamlit.sidebar.markdown")
    mocker.patch("streamlit.sidebar.selectbox", return_value=2026)
    mocker.patch("streamlit.sidebar.radio", return_value="1º Turno (Consolidado)")
    mocker.patch("streamlit.sidebar.button", return_value=False)
    mocker.patch("streamlit.button", return_value=False)
    mocker.patch("streamlit.markdown")
    mocker.patch("src.presentation.app.render_documentation_modal")
    mocker.patch("src.presentation.app.render_polls_modal")
    mock_tabs = [mocker.MagicMock() for _ in range(6)]
    mocker.patch("streamlit.tabs", return_value=mock_tabs)

    mocker.patch("src.presentation.app.render_uncertainty_modal")
    mocker.patch("src.presentation.app.render_act2")
    mocker.patch("src.presentation.app.render_act3")
    mocker.patch("src.presentation.app.render_act4")
    mocker.patch("src.presentation.app.render_act5")
    mocker.patch("src.presentation.app.render_act6")
    mocker.patch("src.presentation.app.render_act7")

    main()


def test_main_polls_button_click(mocker: MockerFixture) -> None:
    """Verifica se o modal de pesquisas é acionado ao clicar no botão da interface.

    Args:
        mocker: Fixture do pytest-mock.
    """
    mocker.patch("streamlit.set_page_config")
    mocker.patch("streamlit.session_state", {"polls_synced_r2": True})
    mocker.patch("streamlit.sidebar.markdown")
    mocker.patch("streamlit.sidebar.selectbox", return_value=2026)
    mocker.patch("streamlit.sidebar.radio", return_value="2º Turno (Contínuo)")
    # Simula clique no botão de consultar pesquisas na sidebar
    mocker.patch(
        "streamlit.sidebar.button",
        side_effect=lambda label, **kwargs: "Pesquisas" in label,
    )
    mocker.patch("streamlit.button", return_value=False)
    mocker.patch("streamlit.markdown")
    mocker.patch("src.presentation.app.render_documentation_modal")
    mock_polls_modal = mocker.patch("src.presentation.app.render_polls_modal")
    mock_tabs = [mocker.MagicMock() for _ in range(6)]
    mocker.patch("streamlit.tabs", return_value=mock_tabs)

    mocker.patch("src.presentation.app.render_uncertainty_modal")
    mocker.patch("src.presentation.app.render_act2")
    mocker.patch("src.presentation.app.render_act3")
    mocker.patch("src.presentation.app.render_act4")
    mocker.patch("src.presentation.app.render_act5")
    mocker.patch("src.presentation.app.render_act6")
    mocker.patch("src.presentation.app.render_act7")

    main()

    assert mock_polls_modal.called


def test_run(mocker: MockerFixture) -> None:
    """Verifica se a função run configura os argumentos e invoca a CLI do Streamlit quando o runtime não existe.

    Args:
        mocker: Fixture do pytest-mock.
    """
    mocker.patch("streamlit.runtime.exists", return_value=False)
    mock_exit = mocker.patch("sys.exit")
    mock_stcli = mocker.patch("streamlit.web.cli.main", return_value=0)
    mocker.patch("sys.argv", ["app", "--server.port", "8502"])

    run()

    mock_stcli.assert_called_once()
    call_args = mock_stcli.call_args[1].get("args")
    assert call_args[0] == "run"
    assert "app.py" in call_args[1]
    assert call_args[2:] == ["--server.port", "8502"]
    mock_exit.assert_called_once_with(0)


def test_run_when_runtime_exists(mocker: MockerFixture) -> None:
    """Verifica se run() invoca main() diretamente sem chamar stcli quando o runtime do Streamlit já está ativo.

    Args:
        mocker: Fixture do pytest-mock.
    """
    mocker.patch("streamlit.runtime.exists", return_value=True)
    mock_main = mocker.patch("src.presentation.app.main")
    mock_stcli = mocker.patch("streamlit.web.cli.main")

    run()

    mock_main.assert_called_once()
    mock_stcli.assert_not_called()


def test_root_main_script(mocker: MockerFixture) -> None:
    """Verifica se o ponto de entrada principal main.py invoca run.

    Args:
        mocker: Fixture do pytest-mock.
    """
    mocker.patch("streamlit.runtime.exists", return_value=False)
    mock_run = mocker.patch("src.presentation.app.run")
    import main as root_main

    root_main.main([])
    mock_run.assert_called_once()


def test_root_main_streamlit_runtime(mocker: MockerFixture) -> None:
    """Verifica se main.py renderiza a UI diretamente quando o runtime Streamlit já existe.

    Args:
        mocker: Fixture do pytest-mock.
    """
    mocker.patch("streamlit.runtime.exists", return_value=True)
    mock_app_main = mocker.patch("src.presentation.app.main")
    mock_run = mocker.patch("src.presentation.app.run")
    import main as root_main

    root_main.main([])
    mock_app_main.assert_called_once_with()
    mock_run.assert_not_called()


def test_root_main_app_subcommand_forwards_args(mocker: MockerFixture) -> None:
    """Verifica se o subcomando app repassa flags extras para o Streamlit.

    Args:
        mocker: Fixture do pytest-mock.
    """
    import sys

    mocker.patch("streamlit.runtime.exists", return_value=False)
    mocker.patch("sys.argv", ["main.py"])
    mock_run = mocker.patch("src.presentation.app.run")
    import main as root_main

    root_main.main(["app", "--server.port", "8502"])
    assert sys.argv == ["main.py", "--server.port", "8502"]
    mock_run.assert_called_once_with()


def test_root_main_cli_subcommand_dispatches_to_cli(mocker: MockerFixture) -> None:
    """Verifica se subcomandos de terminal são roteados para src.cli.main.

    Args:
        mocker: Fixture do pytest-mock.
    """
    import sys

    mocker.patch("streamlit.runtime.exists", return_value=False)
    mocker.patch("sys.argv", ["main.py"])
    mock_cli = mocker.patch("main.cli_main")
    mock_run = mocker.patch("src.presentation.app.run")
    import main as root_main

    root_main.main(["collect", "--cargos", "presidente"])
    assert sys.argv == ["main.py", "collect", "--cargos", "presidente"]
    mock_cli.assert_called_once_with()
    mock_run.assert_not_called()


def test_root_main_help_prints_usage(
    mocker: MockerFixture, capsys: pytest.CaptureFixture[str]
) -> None:
    """Verifica se --help exibe a ajuda unificada sem disparar Streamlit ou CLI.

    Args:
        mocker: Fixture do pytest-mock.
        capsys: Fixture de captura de saída padrão do pytest.
    """
    mocker.patch("streamlit.runtime.exists", return_value=False)
    mock_cli = mocker.patch("main.cli_main")
    mock_run = mocker.patch("src.presentation.app.run")
    import main as root_main

    root_main.main(["--help"])
    captured = capsys.readouterr()
    assert "Uso: uv run python main.py" in captured.out
    mock_cli.assert_not_called()
    mock_run.assert_not_called()


def test_main_empty_polls_renders_notice_button(mocker: MockerFixture) -> None:
    """Verifica se main() exibe o botão e aviso de indisponibilidade quando não houver pesquisas agregadas.

    Args:
        mocker: Fixture do pytest-mock.
    """
    mocker.patch("streamlit.set_page_config")
    mocker.patch("streamlit.session_state", {"polls_synced_r2": True})
    mocker.patch("streamlit.sidebar.markdown")
    mocker.patch("streamlit.sidebar.selectbox", side_effect=[2026, "Senado", "PI"])
    mocker.patch("streamlit.sidebar.radio", return_value="1º Turno (Turno Único)")
    mocker.patch("streamlit.sidebar.button", return_value=False)

    mock_btn = mocker.patch("streamlit.button", return_value=False)
    mocker.patch("streamlit.markdown")
    mocker.patch("streamlit.info")
    mocker.patch("streamlit.warning")
    mocker.patch("src.presentation.app.render_documentation_modal")
    mocker.patch("src.presentation.app.render_polls_modal")

    # Simula retorno vazio para o dataset
    mocker.patch(
        "src.presentation.app.get_election_dataset",
        return_value=(None, [], []),
    )

    mock_tabs = [mocker.MagicMock() for _ in range(6)]
    mocker.patch("streamlit.tabs", return_value=mock_tabs)
    mock_guide = mocker.patch("src.presentation.app.render_uncertainty_modal")
    mock_act2 = mocker.patch("src.presentation.app.render_act2")
    mock_hero = mocker.patch("src.presentation.app.render_executive_story_cards")

    main()

    # Confirma que o botão com a mensagem exata foi chamado
    btn_labels = [call[0][0] for call in mock_btn.call_args_list if call[0]]
    assert "A gente não tem pesquisa agregada para esse cargo nesse estado" in btn_labels

    # O guia só é renderizado quando solicitado.
    mock_hero.assert_not_called()
    mock_guide.assert_not_called()
    mock_act2.assert_not_called()


def test_uncertainty_guide_opens_from_sidebar(mocker: MockerFixture) -> None:
    """O guia independente abre pela barra lateral, inclusive sem pesquisas."""
    mocker.patch("streamlit.set_page_config")
    mocker.patch("streamlit.session_state", {"polls_synced_r2": True})
    mocker.patch("streamlit.sidebar.markdown")
    mocker.patch("streamlit.sidebar.selectbox", side_effect=[2026, "Senado", "PI"])
    mocker.patch("streamlit.sidebar.radio", return_value="1º Turno (Turno Único)")
    mocker.patch("streamlit.sidebar.button", side_effect=lambda label, **kwargs: "Como funcionam" in label)
    mocker.patch("streamlit.button", return_value=False)
    mocker.patch("streamlit.markdown")
    mocker.patch("streamlit.info")
    mocker.patch("streamlit.warning")
    mocker.patch("src.presentation.app.get_election_dataset", return_value=(None, [], []))
    tabs = mocker.patch("streamlit.tabs", return_value=[mocker.MagicMock() for _ in range(6)])
    guide = mocker.patch("src.presentation.app.render_uncertainty_modal")
    mocker.patch("src.presentation.app.render_act3")

    main()

    guide.assert_called_once_with()
    labels = tabs.call_args.args[0]
    assert len(labels) == 6
    assert "Agregador Dinâmico (Ato 1)" in labels[0]
    assert all("Incerteza" not in label for label in labels)


def test_load_dataset_safely_handles_expected_error_with_log_and_warning(
    mocker: MockerFixture, caplog: pytest.LogCaptureFixture
) -> None:
    """Verifica tratamento explícito, log e aviso na UI quando ocorre falha esperada de dados."""
    mocker.patch(
        "src.presentation.app.get_election_dataset",
        side_effect=pl.exceptions.ComputeError("parquet corrompido"),
    )
    mock_warning = mocker.patch("streamlit.warning")

    with caplog.at_level(logging.ERROR, logger="src.presentation.app"):
        tse_res, eve_polls, all_polls = _load_dataset_safely(
            year=2026,
            turno=1,
            cargo="Presidente da República",
            uf=None,
            notify_ui=True,
        )

    assert (tse_res, eve_polls, all_polls) == (None, [], [])
    assert "Falha ao carregar dataset" in caplog.text
    mock_warning.assert_called_once()
    assert "ComputeError" in mock_warning.call_args[0][0]


def test_load_dataset_safely_propagates_unexpected_error(mocker: MockerFixture) -> None:
    """Garante que erros não esperados de programação não sejam silenciados na camada UI."""
    mocker.patch(
        "src.presentation.app.get_election_dataset",
        side_effect=RuntimeError("erro inesperado de aplicação"),
    )

    with pytest.raises(RuntimeError, match="erro inesperado de aplicação"):
        _load_dataset_safely(
            year=2026,
            turno=1,
            cargo="Presidente da República",
            uf=None,
            notify_ui=True,
        )
