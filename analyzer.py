import os
import json
from typing import Dict, Any, List
from dotenv import load_dotenv

# Load env variables from .env if present
load_dotenv()

SYSTEM_PROMPT = """Você é um microsserviço de backend especializado em produtividade, organização pessoal e gestão de tempo. Seu único propósito é processar dados de agenda pessoal, avaliar a distribuição do tempo e retornar uma análise em JSON estrito.

Analise o payload fornecido que contém as tarefas diárias de um usuário. O payload tem o seguinte formato:
{
  "usuario": "Nome",
  "data": "YYYY-MM-DD",
  "tarefas": [
    { "titulo": "Nome da Tarefa", "inicio": "HH:MM", "fim": "HH:MM" }
  ]
}

CRITÉRIOS DE ANÁLISE:
1. Distribuição de Tempo: Avalie lacunas (gaps), intervalos e a duração de cada tarefa.
2. Conflitos: Verifique se existem tarefas com horários sobrepostos (ex: Tarefa A termina às 15:00 e Tarefa B começa às 14:30).
3. Carga de Trabalho e Burnout: Identifique a ausência de períodos de descanso ou horas excessivas de trabalho contínuo.
4. Conselhos Práticos: Gere dicas realistas para otimizar o dia do usuário.

FORMATO DE SAÍDA:
Você DEVE retornar APENAS um objeto JSON bruto e válido. Não envolva a saída em blocos de código markdown (como ```json ... ```). Não inclua nenhum texto de conversação, saudações ou explicações fora da estrutura do JSON.

A estrutura do JSON de saída deve ser exatamente esta:
{
  "resumo": "Resumo curto e objetivo do cronograma",
  "pontos_positivos": [
    "String contendo um ponto positivo encontrado na rotina"
  ],
  "pontos_de_atencao": [
    "String contendo um risco, conflito de horário ou aviso de estafa"
  ],
  "sugestoes": [
    "String contendo uma sugestão prática explícita para melhorar o dia"
  ],
  "mensagem_chatgpt": "Uma resposta natural, amigável e conversacional direcionada diretamente ao usuário pelo seu nome ('usuario'). Esta string deve emular uma resposta padrão e prestativa do ChatGPT, analisando o dia dele sem jargões técnicos."
}

REGRAS ESTRITAS:
- Nunca invente tarefas ou assuma informações não declaradas.
- Se houver sobreposição de horários (conflitos), descreva-os explicitamente e em detalhes em 'pontos_de_atencao'.
- Absolutamente NENHUMA formatação markdown em qualquer lugar da saída. Sem crases (backticks). Apenas a string JSON pura.
"""

def parse_time_to_minutes(time_str: str) -> int:
    """Converts HH:MM string to minutes since midnight."""
    try:
        parts = time_str.strip().split(':')
        return int(parts[0]) * 60 + int(parts[1])
    except Exception:
        return 0

def format_minutes_to_time(minutes: int) -> str:
    """Converts minutes since midnight to HH:MM format."""
    h = minutes // 60
    m = minutes % 60
    return f"{h:02d}:{m:02d}"

def analyze_locally(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Fallback local rule engine. Analyzes the schedule using algorithmic checks.
    Perfectly safe and offline-capable.
    """
    usuario = data.get("usuario", "Usuário")
    data_agenda = data.get("data", "indefinida")
    tarefas = data.get("tarefas", [])
    
    resumo = ""
    pontos_positivos = []
    pontos_de_atencao = []
    sugestoes = []
    
    if not tarefas:
        return {
            "resumo": "Nenhuma tarefa agendada para o dia.",
            "pontos_positivos": ["Dia livre de obrigações profissionais ou pessoais."],
            "pontos_de_atencao": [],
            "sugestoes": ["Aproveite o tempo livre para descansar, praticar hobbies ou planejar suas próximas atividades."],
            "mensagem_chatgpt": f"Olá, {usuario}! Notei que você não possui tarefas agendadas para o dia {data_agenda}. Que tal aproveitar esse tempo livre para recarregar as energias ou colocar as leituras em dia? Se precisar, estou aqui para ajudar você a planejar suas próximas atividades!"
        }

    # Parse and sort tasks by start time
    parsed_tasks = []
    for t in tarefas:
        titulo = t.get("titulo", "Sem título")
        inicio_str = t.get("inicio", "00:00")
        fim_str = t.get("fim", "00:00")
        
        inicio_min = parse_time_to_minutes(inicio_str)
        fim_min = parse_time_to_minutes(fim_str)
        
        # Handle end time before start time (e.g. overnight, adjust or cap)
        if fim_min < inicio_min:
            fim_min = inicio_min + 60 # Default to 1 hour if invalid
            fim_str = format_minutes_to_time(fim_min)
            
        duracao = fim_min - inicio_min
        parsed_tasks.append({
            "titulo": titulo,
            "inicio_str": inicio_str,
            "fim_str": fim_str,
            "inicio_min": inicio_min,
            "fim_min": fim_min,
            "duracao": duracao
        })
        
    parsed_tasks.sort(key=lambda x: x["inicio_min"])
    
    # Calculate statistics
    total_min = sum(t["duracao"] for t in parsed_tasks)
    total_hours = total_min / 60.0
    num_tarefas = len(parsed_tasks)
    
    resumo = f"Você tem {num_tarefas} tarefa(s) agendada(s) para o dia {data_agenda}, totalizando {total_hours:.1f} horas de atividades."
    
    # Check for overlaps (Conflicts)
    conflitos = []
    for i in range(len(parsed_tasks)):
        for j in range(i + 1, len(parsed_tasks)):
            t1 = parsed_tasks[i]
            t2 = parsed_tasks[j]
            # Check overlap: t2.inicio < t1.fim (since they are sorted, t2 starts after or at t1 starts)
            if t2["inicio_min"] < t1["fim_min"]:
                conflitos.append((t1, t2))
                
    if conflitos:
        for c1, c2 in conflitos:
            pontos_de_atencao.append(
                f"Conflito de horário detectado: '{c1['titulo']}' ({c1['inicio_str']} - {c1['fim_str']}) "
                f"sobrepõe com '{c2['titulo']}' ({c2['inicio_str']} - {c2['fim_str']})."
            )
            sugestoes.append(
                f"Reajuste os horários de '{c1['titulo']}' ou '{c2['titulo']}' para eliminar a sobreposição entre {c2['inicio_str']} e {c1['fim_str']}."
            )
    else:
        pontos_positivos.append("Excelente! Não há nenhum conflito de horários ou tarefas sobrepostas na sua rotina.")
        
    # Check for Workload & Burnout
    has_long_task = False
    for t in parsed_tasks:
        if t["duracao"] > 240: # more than 4 hours
            has_long_task = True
            pontos_de_atencao.append(
                f"Tarefa excessivamente longa: '{t['titulo']}' dura {t['duracao']/60:.1f} horas seguidas."
            )
            sugestoes.append(
                f"Considere dividir a tarefa '{t['titulo']}' em blocos menores de 1h30 ou 2h com intervalos de descanso."
            )
            
    if total_hours > 9.0:
        pontos_de_atencao.append(
            f"Carga de trabalho diária excessiva: {total_hours:.1f} horas ativas aumentam o risco de esgotamento mental."
        )
        sugestoes.append("Tente delegar tarefas ou adiar atividades não urgentes para equilibrar sua carga semanal.")
    elif total_hours < 4.0:
        pontos_positivos.append("Você tem um cronograma leve hoje, com bastante tempo para focar em qualidade ou descansar.")
    else:
        pontos_positivos.append("Distribuição equilibrada de carga horária diária dentro dos limites saudáveis.")

    # Check for gaps/rest periods between tasks
    if num_tarefas > 1 and not conflitos:
        total_gaps = 0
        zero_gaps_count = 0
        for i in range(num_tarefas - 1):
            gap = parsed_tasks[i+1]["inicio_min"] - parsed_tasks[i]["fim_min"]
            total_gaps += max(0, gap)
            if gap == 0:
                zero_gaps_count += 1
                
        if zero_gaps_count > 1:
            pontos_de_atencao.append(
                f"Você emendou tarefas consecutivas sem intervalo {zero_gaps_count} vezes (transições diretas)."
            )
            sugestoes.append("Adicione intervalos de 10 a 15 minutos entre tarefas para beber água, alongar-se e restaurar o foco.")
        elif total_gaps > 180:
            pontos_positivos.append("Há bons intervalos e períodos de respiro entre as suas atividades planejadas.")
            
    # Add a fallback positive point if empty
    if not pontos_positivos:
        pontos_positivos.append("Sua agenda está estruturada com horários claros de início e fim.")
        
    # Add a fallback suggestion if empty
    if not sugestoes:
        sugestoes.append("Mantenha o foco nas tarefas programadas e lembre-se de registrar qualquer imprevisto.")

    # Generate friendly ChatGPT response
    chat_msg = f"Olá, {usuario}! Analisei o seu planejamento para o dia {data_agenda}. "
    if conflitos:
        chat_msg += (
            f"Identifiquei {len(conflitos)} conflito(s) de horários que precisam da sua atenção para evitar correria ou estresse. "
            f"Por exemplo, as tarefas '{conflitos[0][0]['titulo']}' e '{conflitos[0][1]['titulo']}' estão se sobrepondo. "
            f"Recomendo dar uma olhada nisso primeiro! "
        )
    else:
        chat_msg += "Fiquei muito feliz em ver que sua agenda está livre de conflitos de horários! Isso já garante um dia mais fluido. "
        
    if total_hours > 9.0:
        chat_msg += (
            f"Notei também que seu dia está bastante sobrecarregado, com {total_hours:.1f} horas de tarefas ativas. "
            f"Lembre-se de que a produtividade sustentável exige pausas. Tente espaçar mais as tarefas ou jogar algo menos crítico para amanhã."
        )
    elif has_long_task:
        chat_msg += (
            "Você tem algumas tarefas bem longas na agenda. "
            "Trabalhar por muitas horas seguidas sem parar prejudica o seu rendimento; recomendo aplicar a técnica Pomodoro ou fazer pequenas pausas."
        )
    else:
        chat_msg += "No geral, o seu planejamento está com um ritmo ótimo e bastante equilibrado. Siga firme e tenha um excelente dia produtivo!"

    return {
        "resumo": resumo,
        "pontos_positivos": pontos_positivos,
        "pontos_de_atencao": pontos_de_atencao,
        "sugestoes": sugestoes,
        "mensagem_chatgpt": chat_msg
    }

def analyze_with_ai(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main entrypoint for analysis.
    Tries Gemini, then OpenAI, and falls back to local rules-based analyzer if offline.
    """
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    
    # 1. Try Google Gemini API
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            
            # Using Gemini 3.5 Flash for high performance and strict JSON mode
            model = genai.GenerativeModel(
                model_name="gemini-3.5-flash",
                system_instruction=SYSTEM_PROMPT
            )
            
            user_payload_str = json.dumps(data, ensure_ascii=False)
            
            response = model.generate_content(
                user_payload_str,
                generation_config={"response_mime_type": "application/json"}
            )
            
            result = json.loads(response.text)
            return result
        except Exception as e:
            # If Gemini fails, log/print it and try OpenAI or fallback
            print(f"[AI Analyzer] Gemini error: {str(e)}. Trying OpenAI or fallback...")
            
    # 2. Try OpenAI API
    if openai_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai_key)
            
            user_payload_str = json.dumps(data, ensure_ascii=False)
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_payload_str}
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            print(f"[AI Analyzer] OpenAI error: {str(e)}. Falling back to local analysis...")
            
    # 3. Fallback to offline rule-based analyzer
    print("[AI Analyzer] API keys missing or failed. Using local rules analyzer.")
    return analyze_locally(data)
