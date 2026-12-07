from unittest.mock import MagicMock, patch
from src.services.ai_advisor import gerar_micro_tarefa


def test_fallback_sem_api_key(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    tarefa, usou_ia = gerar_micro_tarefa(
        titulo_etapa="Modelagem",
        descricao_base="Treinar modelo baseline.",
        meta_minutos=60,
    )
    assert usou_ia is False
    assert tarefa == "Treinar modelo baseline."


@patch("src.services.ai_advisor.genai.Client")
def test_fallback_erro_api_e03(mock_client_cls, monkeypatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "chave-falsa-teste")
    mock_instance = MagicMock()
    mock_instance.interactions.create.side_effect = RuntimeError("Timeout simulado")
    mock_client_cls.return_value = mock_instance

    tarefa, usou_ia = gerar_micro_tarefa(
        titulo_etapa="Modelagem",
        descricao_base="Treinar modelo baseline.",
        meta_minutos=60,
    )
    assert usou_ia is False
    assert tarefa == "Treinar modelo baseline."


@patch("src.services.ai_advisor.genai.Client")
def test_geracao_micro_tarefa_com_sucesso(mock_client_cls, monkeypatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "chave-falsa-teste")
    mock_interaction = MagicMock()
    mock_interaction.output_text = "Implemente a divisão treino/teste e valide a distribuição das classes."
    mock_instance = MagicMock()
    mock_instance.interactions.create.return_value = mock_interaction
    mock_client_cls.return_value = mock_instance

    tarefa, usou_ia = gerar_micro_tarefa(
        titulo_etapa="Modelagem",
        descricao_base="Treinar modelo baseline.",
        meta_minutos=60,
    )
    assert usou_ia is True
    assert "divisão treino/teste" in tarefa