# Especificação de Projeto: TCC Daily Pacer (Motor de Execução Diária de Cronograma)

## 1. Objetivo
Desenvolver um artefato computacional em Python que atue como um planejador dinâmico e sistema de alerta diário para o desenvolvimento do Trabalho de Conclusão de Curso (TCC). O sistema deve calcular diariamente o ritmo necessário de trabalho com base nas entregas pendentes e no prazo final, gerando uma micro-tarefa acionável e o tempo estimado de dedicação para o dia corrente.

## 2. Entradas (Inputs)
1. **Arquivo de Cronograma (`data/cronograma.yaml`):**
   - `data_entrega_final`: String no formato ISO (`YYYY-MM-DD`).
   - `dias_semana_ativos`: Lista de inteiros (`0` a `6`, onde `0` = Segunda-feira) indicando os dias em que o aluno estuda.
   - `etapas`: Lista de objetos contendo:
     - `id`: Identificador único (string).
     - `titulo`: Nome da etapa (ex: "Revisão Bibliográfica", "Modelagem de Dados").
     - `descricao_base`: Resumo do que precisa ser feito na etapa.
     - `horas_estimadas`: Float representando o esforço total previsto.
     - `horas_concluidas`: Float representando o esforço já realizado.
     - `status`: String (`pendente`, `em_andamento`, `concluida`).
2. **Histórico de Execução (`data/log_progresso.json`):**
   - Registro cronológico das sessões anteriores (data, etapa trabalhada, minutos dedicados e notas de progresso).
3. **Variáveis de Ambiente (`.env`):**
   - `GEMINI_API_KEY` (Opcional): Chave de acesso para geração de micro-tarefas via LLM.
   - `NOTIFICATION_CHANNEL`: Canal de saída (`desktop`, `console` ou `webhook`).

## 3. Processamento
1. **Validação de Estado:** Verificar se a data atual (`datetime.date.today()`) é um dia ativo configurado e se ainda existem etapas não concluídas antes da `data_entrega_final`.
2. **Cálculo Dinâmico de Ritmo (Determinístico):**
   - Calcular o total de `horas_restantes` somando `(horas_estimadas - horas_concluidas)` de todas as etapas com status `!= concluida`.
   - Contar a quantidade de `dias_uteis_restantes` entre a data atual e a `data_entrega_final` filtrando apenas pelos `dias_semana_ativos`.
   - Definir a meta diária em minutos: `meta_diaria_min = (horas_restantes / dias_uteis_restantes) * 60`.
   - Aplicar trava de segurança (teto máximo de 240 minutos/dia) emitindo alerta de risco de atraso caso o valor ultrapasse esse limite.
3. **Geração de Plano Acionável (Componente de IA + Fallback):**
   - Selecionar a primeira etapa com status `em_andamento` (ou a próxima `pendente`).
   - Se `GEMINI_API_KEY` estiver configurada e a rede disponível, enviar o título da etapa, a descrição base, o último registro do `log_progresso.json` e a `meta_diaria_min` para o modelo de linguagem gerar uma instrução objetiva para a sessão de hoje.
   - Caso a API falhe ou não esteja configurada, utilizar o modo *fallback* determinístico retornando a `descricao_base` da etapa.

## 4. Saídas (Outputs)
1. **Alerta Diário:** Notificação estruturada contendo:
   - Etapa atual do cronograma e percentual geral de conclusão do TCC.
   - Micro-tarefa recomendada para hoje.
   - Tempo sugerido de foco (em minutos e blocos Pomodoro de 25 min).
   - Indicador de saúde do cronograma (`No prazo`, `Atenção` ou `Risco de Atraso`).
2. **Registro de Sessão:** Atualização no `data/log_progresso.json` após confirmação do usuário via CLI.

## 5. Casos de Erro e Exceções
- **E01 - Arquivo de cronograma ausente ou malformado:** Encerrar execução com código de erro `1` e exibir mensagem clara apontando o campo inválido.
- **E02 - Prazo final expirado (`dias_uteis_restantes <= 0` com horas pendentes):** Não dividir por zero; emitir alerta crítico de prazo estourado e sugerir bloco padrão de recuperação de 120 minutos.
- **E03 - Falha de comunicação com API de IA (Timeout / Erro HTTP / Cota):** Capturar exceção sem interromper o programa, registrar warning no log e acionar automaticamente o *fallback* determinístico.
- **E04 - Todas as etapas concluídas:** Exibir mensagem de conclusão do TCC e encerrar com código `0`.

## 6. Critérios de Aceite
- [ ] O cálculo de `meta_diaria_min` deve redistribuir automaticamente as horas caso o usuário pule um dia de estudo.
- [ ] O sistema deve funcionar integralmente sem acesso à internet (modo *fallback* validado).
- [ ] A suíte de testes (`pytest`) deve cobrir todos os casos de erro (`E01` a `E04`) utilizando dados sintéticos sem disparar notificações reais na tela.
- [ ] Nenhuma chave de API ou dado pessoal do aluno deve estar versionado no código-fonte.