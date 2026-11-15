"""Verificações do conteúdo exibido no guia metodológico."""

from pytest_mock import MockerFixture

from src.presentation.components.documentation_modal import render_documentation_content


def test_render_documentation_content(mocker: MockerFixture) -> None:
    """O guia explica os critérios e as limitações das análises exibidas."""
    tabs = [mocker.MagicMock(), mocker.MagicMock()]
    mock_tabs = mocker.patch("streamlit.tabs", return_value=tabs)
    mock_md = mocker.patch("streamlit.markdown")
    mock_latex = mocker.patch("streamlit.latex")

    render_documentation_content()

    mock_tabs.assert_called_once()
    text = " ".join(call.args[0] for call in mock_md.call_args_list)
    assert "o próprio dia da eleição" in text
    assert "não uma contagem exata de 72 horas" in text
    assert "P_{25}" in text and "P_{75}" in text
    assert "não identificam suas causas" in text
    assert mock_latex.called
