from __future__ import annotations

import logging
import os
from typing import Any

from google import genai

logger = logging.getLogger(__name__)


def gerar_micro_tarefa(
    titulo_etapa: str,
    descricao_base: str,
    meta_minutos: int,
    ultimo_registro: dict[str, Any] | None = None,
) -> tuple[str, bool]:
    """
    Gera uma micro-tarefa acionável usando a Interactions API do Gemini.
    Retorna uma tupla (texto_tarefa, usou_ia). Em caso de erro ou ausência de chave,
    aciona o fallback determinístico retornando a descricao_base.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        logger.info("GEMINI_API_KEY não configurada. Acionando fallback determinístico.")
        return descricao_base, False

    contexto_anterior = (
        f"Última sessão registrada: {ultimo_registro.get('notas', 'Sem notas')} "
        f"({ultimo_registro.get('minutos_dedicados', 0)} min)."
        if ultimo_registro
        else "Esta é a primeira sessão nesta etapa."
    )

    prompt = (
        f"Você é um orientador de produtividade acadêmica. O aluno tem {meta_minutos} minutos hoje "
        f"para trabalhar na etapa '{titulo_etapa}' do seu TCC.\n"
        f"Objetivo geral da etapa: {descricao_base}\n"
        f"{contexto_anterior}\n"
        "Gere uma micro-tarefa específica, prática e mensurável para ele executar exclusivamente "
        "nesta sessão de hoje. Responda em no máximo 3 frases diretas, sem saudações."
    )

    try:
        client = genai.Client(api_key=api_key)
        interaction = client.interactions.create(
    model="gemini-3.5-flash-lite",
    input=prompt,
    )
        texto = (interaction.output_text or "").strip()
        if not texto:
            raise ValueError("Resposta vazia recebida da API de IA.")
        return texto, True

    except Exception as exc:
        logger.warning("E03 - Falha na API de IA (%s). Acionando fallback.", exc)
        return descricao_base, False