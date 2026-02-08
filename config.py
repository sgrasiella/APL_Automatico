"""
Configurações centralizadas do Chatbot SQL
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

# Caminhos
BASE_DIR = Path(__file__).parent
DATABASE_PATH = BASE_DIR / "completo_export.db"
LOGO_PATH = BASE_DIR / "LogoChatAPLTransparente.png"
HISTORY_PATH = BASE_DIR / "chat_history.json"

# API Keys
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Configurações do Chatbot
CHATBOT_NAME = "Assistente APL"
CHATBOT_DESCRIPTION = "Especialista em dados de APLs (Arranjos Produtivos Locais) de Minas Gerais"

# Configurações do LLM
MODEL_NAME = "gemini-2.5-flash"
TEMPERATURE = 0.0  # Temperatura zero para máxima precisão
MAX_TOKENS = 2048

# Configurações do Histórico
MAX_HISTORY_MESSAGES = 50  # Número máximo de mensagens no histórico

# Tabelas do banco de dados
DATABASE_TABLES = ["populacao", "emprenda", "pibvab"]

# Mensagem de boas-vindas
WELCOME_MESSAGE = """👋 Olá! Sou o **Assistente APL**, especialista em dados de Arranjos Produtivos Locais de Minas Gerais.

Posso responder perguntas sobre:
- 📊 **População**: Dados demográficos dos municípios
- 💼 **Empreendimentos**: Informações sobre estabelecimentos e empregos
- 💰 **PIB/VAB**: Dados econômicos e valor adicionado bruto

Como posso ajudá-lo hoje?
"""

# Mensagem quando a pergunta está fora do escopo
OUT_OF_SCOPE_MESSAGE = """Desculpe, mas só posso responder perguntas relacionadas aos dados de APLs de Minas Gerais disponíveis no meu banco de dados.

IMPORTANTE: Minha base de dados contempla apenas os municípios no entorno dos campi do IFMG, e não todos os municípios de Minas Gerais.

Minhas áreas de conhecimento são:
- Dados populacionais de municípios
- Informações sobre empreendimentos e empregos
- Dados econômicos (PIB, VAB)

Pode reformular sua pergunta ou fazer outra relacionada a esses temas?
"""
