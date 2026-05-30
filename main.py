import os
import json
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
import re
from typing import List

from analyzer import analyze_with_ai

# Initialize FastAPI application
app = FastAPI(
    title="Tempus - Otimizador de Agenda Inteligente",
    description="Microserviço de análise de tarefas diárias e gestão de tempo",
    version="1.0.0"
)

# Set up CORS middleware to allow calls from other origins if integrated elsewhere
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Input schemas for strict payload validation
class Tarefa(BaseModel):
    titulo: str = Field(..., description="Título da tarefa")
    inicio: str = Field(..., description="Horário de início (HH:MM)")
    fim: str = Field(..., description="Horário de término (HH:MM)")

    @field_validator("inicio", "fim")
    @classmethod
    def validate_time_format(cls, value: str) -> str:
        """Validates that time is in strict HH:MM format."""
        if not re.match(r"^(?:[01]\d|2[0-3]):[0-5]\d$", value):
            raise ValueError("O horário deve estar no formato de 24 horas HH:MM (ex: 14:30)")
        return value

class PayloadAgenda(BaseModel):
    usuario: str = Field(..., description="Nome do usuário")
    data: str = Field(..., description="Data da agenda (YYYY-MM-DD)")
    tarefas: List[Tarefa] = Field(..., description="Lista de tarefas agendadas")

    @field_validator("data")
    @classmethod
    def validate_date_format(cls, value: str) -> str:
        """Validates that date is in YYYY-MM-DD format."""
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", value):
            raise ValueError("A data deve estar no formato YYYY-MM-DD")
        return value

# Exception handler for invalid or incomplete JSON/Pydantic validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Catches validation errors and returns the polite JSON response format
    stipulated in the strict guidelines, leaving arrays empty.
    """
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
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
    )

# Exception handler for general internal server errors
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Catches unexpected internal server errors, ensuring a polite JSON response
    with the requested format is always returned.
    """
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "resumo": "Houve um problema interno no servidor ao analisar a agenda.",
            "pontos_positivos": [],
            "pontos_de_atencao": [f"Erro interno: {str(exc)}"],
            "sugestoes": ["Por favor, tente novamente em instantes."],
            "mensagem_chatgpt": "Olá! Desculpe-me, mas encontrei um problema técnico ao processar sua análise. Por favor, tente enviar novamente em alguns instantes."
        }
    )

# REST Endpoint to analyze the user's agenda
@app.post("/api/analyze")
async def analyze_agenda(payload: PayloadAgenda):
    """
    Endpoint that processes daily tasks, checks for scheduling conflicts,
    fatigue risks, and balancing issues, and returns a strict JSON analysis.
    """
    # Convert Pydantic model to dictionary
    data = payload.model_dump()
    
    # Process analysis using Gemini, OpenAI, or local rules engine fallback
    analysis_result = analyze_with_ai(data)
    
    return JSONResponse(content=analysis_result)

# Endpoint to serve the frontend interface (mounted statically)
@app.get("/", response_class=HTMLResponse)
async def get_index():
    """Serves the main frontend dashboard index.html."""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(
            content="<h3>Servidor ativo. Frontend em construção ou diretório 'static' não encontrado.</h3>",
            status_code=status.HTTP_404_NOT_FOUND
        )

# Mount static directory for style.css, app.js and images
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn
    # Read environment config or fallback to defaults
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "127.0.0.1")
    print(f"Iniciando servidor Tempus em http://{host}:{port}")
    uvicorn.run("main:app", host=host, port=port, reload=True)
