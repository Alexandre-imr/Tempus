# Tempus — Otimizador de Agenda Inteligente

O **Tempus** é um microsserviço de backend especializado em produtividade, organização pessoal e gestão de tempo, acoplado a um painel de controle dinâmico e interativo para visualização de cronogramas.

A aplicação processa dados de agendas diárias de usuários, analisa a distribuição do tempo, detecta automaticamente conflitos de tarefas (sobreposição de horários), identifica riscos de estafa/burnout e gera recomendações práticas, apresentando feedbacks amigáveis no estilo ChatGPT.

---

## 🚀 Tecnologias Utilizadas

### Backend
* **Python 3.9+**
* **FastAPI** — Framework web de alta performance e rápida implementação.
* **Pydantic** — Validação estrita de tipos e esquemas de dados.
* **Uvicorn** — Servidor ASGI assíncrono para execução do backend.
* **Google Generative AI (Gemini SDK)** — Integração com o modelo `gemini-1.5-flash`.
* **OpenAI SDK** — Integração opcional com o modelo `gpt-4o-mini`.

### Frontend
* **HTML5** — Estrutura semântica com tags otimizadas para SEO.
* **Vanilla CSS3** — Interface responsiva em estilo *glassmorphism* com tema escuro, gradientes de neon (roxo e ciano) e microanimações de transição.
* **Vanilla JavaScript** — Motor dinâmico que gerencia o estado da rotina, calcula colisões de horários no cliente e renderiza uma linha do tempo horizontal proporcional a 24 horas.

---

## 🛠️ Configuração e Instalação

Siga os passos abaixo para configurar e executar a aplicação em sua máquina local:

### 1. Criar o Ambiente Virtual (venv)
No terminal do seu projeto, configure o ambiente virtual:
```bash
python -m venv .venv
```

### 2. Ativar o Ambiente Virtual
* **No Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
* **No Linux/macOS:**
  ```bash
  source .venv/bin/activate
  ```

### 3. Instalar as Dependências
Com o ambiente ativado, instale os pacotes necessários:
```bash
pip install -r requirements.txt
```

### 4. Configurar as Variáveis de Ambiente
Copie o arquivo `.env.example` para `.env`:
```bash
cp .env.example .env
```
Abra o arquivo `.env` e configure suas credenciais de IA (opcional):
```env
GEMINI_API_KEY=sua_chave_aqui
OPENAI_API_KEY=sua_chave_aqui
```
> 💡 **Nota:** Se nenhuma chave for fornecida no arquivo `.env`, o microsserviço utilizará de forma transparente o **motor de regras local (offline)** desenvolvido com base em lógica matemática de intervalos de tempo. A aplicação funcionará normalmente.

---

## 🖥️ Como Executar a Aplicação

Inicie o servidor de desenvolvimento utilizando o comando:
```bash
python main.py
```
O console exibirá que o servidor está rodando. Acesse a aplicação web através do endereço:
👉 **[http://localhost:8000/](http://localhost:8000/)**

---

## 🔌 Contrato de API

O microsserviço expõe um endpoint principal para integração.

### **POST `/api/analyze`**

#### **Payload de Entrada Esperado**
O corpo da requisição deve seguir estritamente o formato JSON abaixo:
```json
{
  "usuario": "Alexandre",
  "data": "2026-05-30",
  "tarefas": [
    {
      "titulo": "Alinhamento de Equipe",
      "inicio": "09:00",
      "fim": "10:00"
    },
    {
      "titulo": "Foco no TCC",
      "inicio": "10:30",
      "fim": "12:30"
    }
  ]
}
```

#### **Estrutura de Retorno (Sucesso)**
O microsserviço retorna um JSON bruto estruturado da seguinte forma:
```json
{
  "resumo": "Você tem 2 tarefa(s) agendada(s) para o dia 2026-05-30, totalizando 3.0 horas de atividades.",
  "pontos_positivos": [
    "Excelente! Não há nenhum conflito de horários ou tarefas sobrepostas na sua rotina.",
    "Você tem um cronograma leve hoje, com bastante tempo para focar em qualidade ou descansar."
  ],
  "pontos_de_atencao": [],
  "sugestoes": [
    "Mantenha o foco nas tarefas programadas e lembre-se de registrar qualquer imprevisto."
  ],
  "mensagem_chatgpt": "Olá, Alexandre! Analisei o seu planejamento para o dia 2026-05-30. Fiquei muito feliz em ver que sua agenda está livre de conflitos de horários! Isso já garante um dia mais fluido..."
}
```

#### **Estrutura de Retorno (Erro ou Entrada Incompleta)**
Caso o JSON enviado seja inválido, esteja incompleto ou contenha erros de digitação de horários, a API interceptará e retornará o status HTTP **`422 Unprocessable Entity`** contendo o seguinte formato:
```json
{
  "resumo": "Dados enviados estão incompletos ou no formato incorreto.",
  "pontos_positivos": [],
  "pontos_de_atencao": [
    "Ocorreu um erro ao validar os campos da agenda recebida."
  ],
  "sugestoes": [
    "Certifique-se de que os campos 'usuario' (Texto), 'data' (AAAA-MM-DD) e 'tarefas' (Lista) estão preenchidos corretamente.",
    "Garanta que cada tarefa possui 'titulo', 'inicio' (HH:MM) e 'fim' (HH:MM)."
  ],
  "mensagem_chatgpt": "Olá! Notei que os dados da sua agenda estão incompletos ou possuem algum formato incorreto. Por favor, verifique se todas as tarefas têm título, início e fim no formato de horas correto (HH:MM) para que eu possa te ajudar a analisar seu dia!"
}
```

---

## 🧪 Simulação de Cenários e Testes

### Simulação Dinâmica na Interface Web
A interface oferece carregadores automáticos de dados fictícios para fins de demonstração rápida. Você pode clicar nas opções presentes em **"Carregar Cenários de Teste"**:
1. **🟢 Equilibrado**: Popula uma rotina ideal com pausas adequadas.
2. **🟡 Com Conflitos**: Introduz reuniões no mesmo horário para ver as tarefas em vermelho na linha do tempo e a análise de colisões.
3. **🔴 Risco Estafa**: Adiciona mais de 12 horas consecutivas de trabalho para acionar alertas de burnout.

### Rodar Testes Automatizados no Terminal
Para rodar a suite de testes integrada (usando `TestClient` da FastAPI) que valida as rotas e regras de validação estritas da aplicação, execute:
```bash
.venv\Scripts\python.exe C:\Users\User\.gemini\antigravity-ide\brain\aba5b798-4157-410c-94a1-900387b43f32\scratch\test_tcc.py
```
