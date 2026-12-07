from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any
import yaml


class CronogramaError(Exception):
    """Exceção base para erros de validação ou leitura do cronograma."""


@dataclass(frozen=True)
class PlanoDiario:
    """Representa o resultado do cálculo diário de ritmo do TCC."""
    status_geral: str  # "concluido", "folga", "ativo", "prazo_expirado"
    saude_cronograma: str  # "No prazo", "Atenção", "Risco de Atraso", "Crítico"
    etapa_atual_id: str | None
    etapa_atual_titulo: str | None
    descricao_base: str
    meta_diaria_min: int
    blocos_pomodoro: int
    percentual_concluido: float
    alerta: str | None = None


def carregar_cronograma(caminho: Path) -> dict[str, Any]:
    """Lê e valida a estrutura básica do arquivo YAML do cronograma."""
    if not caminho.exists():
        raise CronogramaError(f"E01 - Arquivo de cronograma não encontrado: {caminho}")

    try:
        with caminho.open("r", encoding="utf-8") as f:
            dados = yaml.safe_load(f)
    except yaml.YAMLError as exc:
        raise CronogramaError(f"E01 - Erro de sintaxe no YAML: {exc}") from exc

    if not isinstance(dados, dict):
        raise CronogramaError("E01 - Estrutura raiz do cronograma inválida.")

    campos_obrigatorios = {"data_entrega_final", "dias_semana_ativos", "etapas"}
    if not campos_obrigatorios.issubset(dados.keys()):
        faltantes = campos_obrigatorios - set(dados.keys())
        raise CronogramaError(f"E01 - Campos obrigatórios ausentes: {faltantes}")

    return dados


def contar_dias_uteis(
    data_inicio: date, data_fim: date, dias_ativos: list[int]
) -> int:
    """Conta quantos dias ativos existem entre data_inicio (inclusive) e data_fim (inclusive)."""
    if data_inicio > data_fim:
        return 0

    dias_set = set(dias_ativos)
    total = 0
    atual = data_inicio
    while atual <= data_fim:
        if atual.weekday() in dias_set:
            total += 1
        atual += timedelta(days=1)
    return total


def calcular_plano_diario(
    dados: dict[str, Any], data_referencia: date | None = None
) -> PlanoDiario:
    """Calcula a meta diária de estudo e seleciona a próxima etapa do TCC."""
    hoje = data_referencia or date.today()

    try:
        data_entrega = date.fromisoformat(str(dados["data_entrega_final"]))
    except ValueError as exc:
        raise CronogramaError("E01 - Formato inválido para 'data_entrega_final'. Use YYYY-MM-DD.") from exc

    dias_ativos: list[int] = dados["dias_semana_ativos"]
    etapas: list[dict[str, Any]] = dados["etapas"]

    total_estimado = sum(float(e.get("horas_estimadas", 0.0)) for e in etapas)
    total_concluido = sum(float(e.get("horas_concluidas", 0.0)) for e in etapas)
    percentual = round((total_concluido / total_estimado * 100), 1) if total_estimado > 0 else 100.0

    # Seleciona etapa em andamento ou próxima pendente
    etapas_pendentes = [e for e in etapas if e.get("status") != "concluida"]
    if not etapas_pendentes:
        return PlanoDiario(
            status_geral="concluido",
            saude_cronograma="No prazo",
            etapa_atual_id=None,
            etapa_atual_titulo=None,
            descricao_base="Todas as etapas do TCC foram concluídas!",
            meta_diaria_min=0,
            blocos_pomodoro=0,
            percentual_concluido=100.0,
        )

    etapa_atual = next(
        (e for e in etapas_pendentes if e.get("status") == "em_andamento"),
        etapas_pendentes[0],
    )

    horas_restantes = sum(
        max(0.0, float(e["horas_estimadas"]) - float(e["horas_concluidas"]))
        for e in etapas_pendentes
    )

    dias_uteis = contar_dias_uteis(hoje, data_entrega, dias_ativos)

    # Caso E02: Prazo final expirado com horas pendentes
    if dias_uteis <= 0:
        return PlanoDiario(
            status_geral="prazo_expirado",
            saude_cronograma="Crítico",
            etapa_atual_id=etapa_atual["id"],
            etapa_atual_titulo=etapa_atual["titulo"],
            descricao_base=etapa_atual["descricao_base"],
            meta_diaria_min=120,
            blocos_pomodoro=5,
            percentual_concluido=percentual,
            alerta="E02 - Prazo final expirado com tarefas pendentes. Bloco de recuperação sugerido.",
        )

    # Verifica se hoje é dia de folga
    if hoje.weekday() not in dias_ativos:
        return PlanoDiario(
            status_geral="folga",
            saude_cronograma="No prazo",
            etapa_atual_id=etapa_atual["id"],
            etapa_atual_titulo=etapa_atual["titulo"],
            descricao_base="Dia de descanso programado no cronograma.",
            meta_diaria_min=0,
            blocos_pomodoro=0,
            percentual_concluido=percentual,
        )

    meta_bruta_min = round((horas_restantes / dias_uteis) * 60)
    alerta: str | None = None

    if meta_bruta_min > 240:
        meta_final_min = 240
        saude = "Risco de Atraso"
        alerta = (
            f"Carga necessária ({meta_bruta_min} min/dia) excede o teto seguro de 240 min/dia. "
            "Considere adicionar dias extras de estudo."
        )
    elif meta_bruta_min > 150:
        meta_final_min = meta_bruta_min
        saude = "Atenção"
    else:
        meta_final_min = max(25, meta_bruta_min)  # Mínimo de 1 Pomodoro
        saude = "No prazo"

    pomodoros = max(1, round(meta_final_min / 25))

    return PlanoDiario(
        status_geral="ativo",
        saude_cronograma=saude,
        etapa_atual_id=etapa_atual["id"],
        etapa_atual_titulo=etapa_atual["titulo"],
        descricao_base=etapa_atual["descricao_base"],
        meta_diaria_min=meta_final_min,
        blocos_pomodoro=pomodoros,
        percentual_concluido=percentual,
        alerta=alerta,
    )