# AGENTS.md — Regras de Desenvolvimento e Governança de IA

Este arquivo define as diretrizes, restrições de escopo e políticas de segurança que devem ser seguidas por assistentes e agentes de IA durante o desenvolvimento e manutenção deste repositório.

## 1. Arquitetura e Separação de Responsabilidades
- **Desacoplamento Obrigatório:** Nunca misture regras de negócio (cálculo de datas, horas e metas) com camadas de I/O (leitura de arquivos, chamadas de API externa ou disparos de notificação desktop).
- **Estrutura de Diretórios:**
  - `src/core/`: Lógica pura e determinística (cálculo de ritmo, validação de cronograma).
  - `src/services/`: Integrações externas (cliente LLM, notificações desktop/webhook).
  - `src/cli.py`: Ponto de entrada e interação com o usuário.
  - `tests/`: Testes unitários isolados usando `pytest`.

## 2. Regras de Proteção de Dados e Segurança (LGPD)
- **Credenciais:** Nunca escreva chaves de API (`GEMINI_API_KEY`, tokens de webhook) diretamente no código ou em arquivos de exemplo. Utilize exclusivamente `os.getenv()` carregado via `python-dotenv`.
- **Privacidade:** Não inclua caminhos absolutos do sistema operacional do usuário (ex: `C:\Users\Nome...` ou `/home/usuario/...`) nem dados pessoais reais nos arquivos de teste ou exemplos do repositório. Utilize sempre caminhos relativos (`pathlib.Path`) e cronogramas fictícios nos testes.
- **Artefatos Ignorados:** Garanta que `.env`, `data/cronograma.yaml` (dados reais do usuário) e `data/log_progresso.json` estejam listados no `.gitignore`, mantendo versionados apenas arquivos `.example`.

## 3. Diretrizes para Uso de IA como Componente
- **Saída Controlada:** Ao gerar prompts para o modelo de linguagem que sugere a micro-tarefa diária, instrua o modelo a responder em texto conciso (máximo de 3 frases acionáveis), evitando respostas longas que quebrem o layout das notificações do sistema operacional.
- **Resiliência (Fallback):** Toda chamada a modelos de linguagem deve estar envolvida em blocos `try/except` com timeout máximo de 10 segundos, garantindo retorno imediato para a descrição padrão da tarefa em caso de falha.

## 4. Padrões de Qualidade e Testes
- **Tipagem e Docstrings:** Todas as funções públicas em `src/` devem conter *type hints* (Python 3.10+) e docstrings curtas explicando parâmetros e retornos.
- **Testes Unitários:** Sempre que uma regra de cálculo em `src/core/` for criada ou alterada, gere ou atualize os testes correspondentes em `tests/` utilizando `pytest` e `unittest.mock` para simular datas (`datetime`) e chamadas de API.