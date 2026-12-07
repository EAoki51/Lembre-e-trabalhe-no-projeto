# TCC Daily Pacer

Lembrete assistido por IA para execução diária de cronogramas de projetos, como o Trabalho de Conclusão de Curso (TCC). O sistema recalcula dinamicamente a carga horária diária necessária conforme o avanço real do aluno e gera micro-tarefas acionáveis enviadas via notificação.

## Estrutura do Projeto

- `docs/specs/project_spec.md`: Especificação formal de requisitos, regras de negócio, casos de erro e critérios de aceite.
- `AGENTS.md`: Regras de governança, isolamento arquitetural e proteção de dados (LGPD) aplicadas durante o desenvolvimento.
- `manifest.yaml`: Manifesto de entrada, saída e validação do artefato.
- `src/core/scheduler.py`: Motor determinístico de cálculo de dias úteis, redistribuição de atrasos e definição de blocos Pomodoro.
- `src/services/ai_advisor.py`: Integração com API de LLM (Gemini) com timeout e *fallback* determinístico offline.
- `src/services/notifier.py`: Camada de entrega de alertas (Console e Desktop).
- `tests/`: Suíte de testes unitários automatizados com `pytest`.

## Instalação e Configuração

1. Crie e ative um ambiente virtual Python (`>=3.10`):
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   .venv\Scripts\activate     # Windows
