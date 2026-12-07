from __future__ import annotations

import logging
import os
from plyer import notification

from src.core.scheduler import PlanoDiario

logger = logging.getLogger(__name__)


def enviar_alerta(plano: PlanoDiario, micro_tarefa: str, usou_ia: bool) -> None:
    """Formata e dispara o alerta diário pelo canal configurado (console ou desktop)."""
    canal = os.getenv("NOTIFICATION_CHANNEL", "desktop").lower().strip()
    origem_tarefa = "IA" if usou_ia else "Cronograma Base"

    cabecalho = f"TCC Daily Pacer | Status: {plano.saude_cronograma} ({plano.percentual_concluido}%)"
    corpo = (
        f"Etapa: {plano.etapa_atual_titulo or 'Concluído'}\n"
        f"Tempo hoje: {plano.meta_diaria_min} min ({plano.blocos_pomodoro} Pomodoros)\n"
        f"Foco [{origem_tarefa}]: {micro_tarefa}"
    )

    if plano.alerta:
        corpo += f"\nALERTA: {plano.alerta}"

    print("\n" + "=" * 60)
    print(cabecalho)
    print("-" * 60)
    print(corpo)
    print("=" * 60 + "\n")

    if canal == "desktop":
        try:
            notification.notify(
                title=cabecalho[:64],
                message=corpo[:250],
                app_name="TCC Daily Pacer",
                timeout=15,
            )
        except Exception as exc:
            logger.warning("Não foi possível exibir notificação nativa do SO: %s", exc)