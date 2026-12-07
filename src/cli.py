from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from src.core.scheduler import (
    CronogramaError,
    calcular_plano_diario,
    carregar_cronograma,
)
from src.services.ai_advisor import gerar_micro_tarefa
from src.services.notifier import enviar_alerta

CAMINHO_CRONOGRAMA = Path("data/cronograma.yaml")
CAMINHO_LOG = Path("data/log_progresso.json")


def carregar_ultimo_log(caminho: Path) -> dict | None:
    if not caminho.exists():
        return None
    try:
        registros = json.loads(caminho.read_text(encoding="utf-8"))
        return registros[-1] if isinstance(registros, list) and registros else None
    except json.JSONDecodeError:
        return None


def registrar_sessao(caminho: Path, etapa_id: str, minutos: int, notas: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    registros = []
    if caminho.exists():
        try:
            registros = json.loads(caminho.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            registros = []

    registros.append(
        {
            "data": date.today().isoformat(),
            "etapa_id": etapa_id,
            "minutos_dedicados": minutos,
            "notas": notas,
        }
    )
    caminho.write_text(json.dumps(registros, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> int:
    load_dotenv()

    try:
        dados = carregar_cronograma(CAMINHO_CRONOGRAMA)
        plano = calcular_plano_diario(dados)
    except CronogramaError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    if plano.status_geral in {"concluido", "folga"}:
        enviar_alerta(plano, plano.descricao_base, usou_ia=False)
        return 0

    ultimo_log = carregar_ultimo_log(CAMINHO_LOG)
    micro_tarefa, usou_ia = gerar_micro_tarefa(
        titulo_etapa=plano.etapa_atual_titulo or "",
        descricao_base=plano.descricao_base,
        meta_minutos=plano.meta_diaria_min,
        ultimo_registro=ultimo_log,
    )

    enviar_alerta(plano, micro_tarefa, usou_ia=usou_ia)

    # Modo interativo opcional para registrar progresso ao final da execução
    if "--log" in sys.argv and plano.etapa_atual_id:
        try:
            mins = int(input("Quantos minutos você dedicou hoje? ").strip())
            notas = input("Resumo curto do que foi feito: ").strip()
            registrar_sessao(CAMINHO_LOG, plano.etapa_atual_id, mins, notas)
            print("Progresso salvo em data/log_progresso.json!")
        except ValueError:
            print("Valor de minutos inválido. Registro ignorado.")

    return 0


if __name__ == "__main__":
    sys.exit(main())