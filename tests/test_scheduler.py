from datetime import date
from pathlib import Path
import pytest

from src.core.scheduler import (
    CronogramaError,
    calcular_plano_diario,
    carregar_cronograma,
)


@pytest.fixture
def cronograma_sintetico() -> dict:
    """Cronograma mínimo de 5 dias úteis (Seg a Sex) com 10 horas pendentes."""
    return {
        "data_entrega_final": "2026-10-09",  # Sexta-feira
        "dias_semana_ativos": [0, 1, 2, 3, 4],
        "etapas": [
            {
                "id": "e1",
                "titulo": "Etapa Teste",
                "descricao_base": "Executar experimento sintético.",
                "horas_estimadas": 10.0,
                "horas_concluidas": 0.0,
                "status": "em_andamento",
            }
        ],
    }


def test_calculo_ritmo_normal(cronograma_sintetico: dict) -> None:
    # Segunda-feira (05/10) até Sexta (09/10) = 5 dias úteis -> 10h / 5 = 2h/dia (120 min)
    plano = calcular_plano_diario(cronograma_sintetico, data_referencia=date(2026, 10, 5))
    assert plano.status_geral == "ativo"
    assert plano.meta_diaria_min == 120
    assert plano.saude_cronograma == "No prazo"
    assert plano.blocos_pomodoro == 5


def test_redistribuicao_apos_atraso(cronograma_sintetico: dict) -> None:
    # Se o aluno pulou Segunda e Terça, na Quarta (07/10) restam 3 dias -> 10h / 3 = 200 min/dia
    plano = calcular_plano_diario(cronograma_sintetico, data_referencia=date(2026, 10, 7))
    assert plano.meta_diaria_min == 200
    assert plano.saude_cronograma == "Atenção"


def test_trava_teto_maximo_e_risco_atraso(cronograma_sintetico: dict) -> None:
    # Na Sexta (09/10), resta 1 dia para 10h (600 min) -> trava em 240 min com alerta
    plano = calcular_plano_diario(cronograma_sintetico, data_referencia=date(2026, 10, 9))
    assert plano.meta_diaria_min == 240
    assert plano.saude_cronograma == "Risco de Atraso"
    assert plano.alerta is not None


def test_caso_erro_e02_prazo_expirado(cronograma_sintetico: dict) -> None:
    # Data posterior à entrega (12/10)
    plano = calcular_plano_diario(cronograma_sintetico, data_referencia=date(2026, 10, 12))
    assert plano.status_geral == "prazo_expirado"
    assert plano.saude_cronograma == "Crítico"
    assert plano.meta_diaria_min == 120


def test_caso_erro_e04_todas_etapas_concluidas(cronograma_sintetico: dict) -> None:
    cronograma_sintetico["etapas"][0]["status"] = "concluida"
    cronograma_sintetico["etapas"][0]["horas_concluidas"] = 10.0
    plano = calcular_plano_diario(cronograma_sintetico, data_referencia=date(2026, 10, 5))
    assert plano.status_geral == "concluido"
    assert plano.percentual_concluido == 100.0


def test_caso_erro_e01_arquivo_inexistente(tmp_path: Path) -> None:
    with pytest.raises(CronogramaError, match="E01"):
        carregar_cronograma(tmp_path / "inexistente.yaml")