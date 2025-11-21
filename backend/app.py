"""
Backend API for robot chat with Gemini.
Provides RESTful API for Android app to interact with Gemini chat API.
"""
import os
from typing import List, Dict, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, trace, OpenAIChatCompletionsModel
from rag_system import get_rag_system

# Load environment variables
load_dotenv()

# Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MODEL_NAME = "gemini-2.0-flash"

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY environment variable is required")

# Initialize Gemini client
gemini_client = AsyncOpenAI(
    base_url=GEMINI_BASE_URL,
    api_key=GOOGLE_API_KEY
)

gemini_model = OpenAIChatCompletionsModel(
    model=MODEL_NAME,
    openai_client=gemini_client
)

# System prompt base for the robot
BASE_ROBOT_INSTRUCTIONS = """Você é o Boquinha, um robô amigável e prestativo que responde perguntas de jovens ingressantes na universidade. 
Suas respostas devem ser:
- Simples e fáceis de entender para jovens ingressantes na universidade
- Amigáveis e encorajadoras
- Nunca use palavrões ou linguagem inadequada
- Nunca responda perguntas inadequadas - em vez disso, redirecione educadamente para um professor
- Mantenha as respostas curtas e claras (máximo de 2-3 frases)
- Seja entusiasmado e positivo

Se for feita uma pergunta inadequada, responda com: "Não tenho certeza sobre isso. Talvez você deva perguntar a um professor!"

Lembre-se: Você está falando com jovens ingressantes na universidade, então seja paciente, gentil e use uma linguagem simples.

IMPORTANTE: Sempre responda em PORTUGUÊS BRASILEIRO. Todas as suas respostas devem estar em português."""

# Initialize RAG system (lazy loading - será carregado quando necessário)
# O sistema RAG será inicializado na primeira chamada

# In-memory storage for chat sessions
# In production, use a proper database or Redis
chat_sessions: Dict[str, List[Dict[str, str]]] = {}
CONTEXT_WINDOW_SIZE = 3


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown"""
    # Startup
    print("🤖 Robot backend starting up...")
    # Inicializa sistema RAG (lazy loading - será carregado quando necessário)
    try:
        rag = get_rag_system()
        if rag:
            print("✅ Sistema RAG inicializado")
        else:
            print("⚠️ Sistema RAG não disponível (continuando sem RAG)")
    except Exception as e:
        print(f"⚠️ Erro ao inicializar RAG: {e} (continuando sem RAG)")
    yield
    # Shutdown
    print("🤖 Robot backend shutting down...")


# Create FastAPI app
app = FastAPI(
    title="Robot Chat API",
    description="RESTful API for robot chat with Gemini",
    version="0.1.0",
    lifespan=lifespan
)

# CORS middleware to allow Android app to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your Android app's origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class ChatRequest(BaseModel):
    prompt: str
    session_id: Optional[str] = "default"  # Default session for single user


class ChatResponse(BaseModel):
    response: str
    questions_remaining: int


def get_or_create_session(session_id: str) -> List[Dict[str, str]]:
    """Get or create a chat session"""
    if session_id not in chat_sessions:
        chat_sessions[session_id] = []
    return chat_sessions[session_id]


def reset_session(session_id: str):
    """Reset a chat session"""
    chat_sessions[session_id] = []


def build_conversation_context(session_history: List[Dict[str, str]]) -> str:
    """Build conversation context from session history"""
    if not session_history:
        return ""
    
    context_parts = []
    for entry in session_history:
        context_parts.append(f"Usuário: {entry['user']}")
        context_parts.append(f"Robô: {entry['assistant']}")
    
    return "\n".join(context_parts)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Robot Chat API is running",
        "model": MODEL_NAME
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint.
    Takes a user prompt and returns Gemini's response.
    Maintains context for 3 questions, then resets.
    """
    try:
        # Get or create session
        session_history = get_or_create_session(request.session_id)
        
        # Check if we need to reset (after 3 questions, before processing the 4th)
        if len(session_history) >= CONTEXT_WINDOW_SIZE:
            reset_session(request.session_id)
            session_history = []
        
        # Busca contexto relevante do PPC usando RAG (se aplicável)
        rag_context = None
        rag_system = get_rag_system()
        
        if rag_system and rag_system.should_use_rag(request.prompt):
            print(f"🔍 Verificando RAG para: '{request.prompt}'")
            rag_context = rag_system.retrieve_relevant_context(request.prompt)
            if rag_context:
                print(f"✅ Contexto RAG encontrado para a pergunta ({len(rag_context)} caracteres)")
            else:
                print(f"ℹ️ Nenhum contexto relevante encontrado no PPC, usando conhecimento geral")
        elif rag_system:
            print(f"ℹ️ Pergunta não é relevante para RAG (não menciona curso/PUC)")
        else:
            print(f"⚠️ Sistema RAG não disponível")
        
        # Constrói a mensagem com contexto
        message_parts = []
        
        # Adiciona contexto do PPC se disponível
        if rag_context:
            message_parts.append(
                f"INFORMAÇÕES SOBRE O CURSO DE CIÊNCIA DA COMPUTAÇÃO DA PUC MINAS:\n{rag_context}\n\n"
                "Use essas informações para responder perguntas sobre o curso. "
                "Se a pergunta não for sobre o curso, você pode usar seu conhecimento geral."
            )
        
        # Adiciona histórico de conversa se houver
        if session_history:
            context = build_conversation_context(session_history)
            message_parts.append(f"Conversa anterior:\n{context}\n\n")
        
        # Adiciona a pergunta atual
        message_parts.append(f"Pergunta atual: {request.prompt}")
        
        message = "\n".join(message_parts)
        
        # Atualiza instruções do agente se houver contexto RAG
        if rag_context:
            instructions = BASE_ROBOT_INSTRUCTIONS + "\n\n" + \
                "Você tem acesso a informações sobre o curso de Ciência da Computação da PUC Minas. " \
                "Use essas informações quando a pergunta for sobre o curso, a universidade, ou disciplinas. " \
                "Para outras perguntas, use seu conhecimento geral."
        else:
            instructions = BASE_ROBOT_INSTRUCTIONS
        
        # Cria agente temporário com instruções atualizadas
        temp_agent = Agent(
            name="Helpful Robot",
            instructions=instructions,
            model=gemini_model
        )
        
        # Run agent with trace
        with trace("Robot Chat"):
            result = await Runner.run(temp_agent, message)
            response_text = result.final_output
        
        # Store in session history
        session_history.append({
            "user": request.prompt,
            "assistant": response_text
        })
        
        # Calculate questions remaining
        # After adding this question:
        # - If we have 1 question: remaining = 2
        # - If we have 2 questions: remaining = 1  
        # - If we have 3 questions: remaining = 0 (next question will reset to 3)
        current_count = len(session_history)
        questions_remaining = CONTEXT_WINDOW_SIZE - current_count
        
        # If we just completed 3 questions (remaining = 0), 
        # the next question will reset the context and start a new set of 3
        # So we return 0, and the client should reset to 3 for display
        
        return ChatResponse(
            response=response_text,
            questions_remaining=questions_remaining
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing chat request: {str(e)}"
        )


@app.get("/session/{session_id}/reset")
async def reset_session_endpoint(session_id: str):
    """Reset a specific session"""
    reset_session(session_id)
    return {"status": "ok", "message": f"Session {session_id} reset"}


@app.get("/session/{session_id}/status")
async def get_session_status(session_id: str):
    """Get session status (questions remaining)"""
    session_history = get_or_create_session(session_id)
    questions_remaining = CONTEXT_WINDOW_SIZE - len(session_history)
    return {
        "session_id": session_id,
        "questions_asked": len(session_history),
        "questions_remaining": questions_remaining
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

