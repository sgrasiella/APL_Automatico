"""
Script de teste para verificar todos os componentes do Chatbot APL
"""
import sys
from pathlib import Path

print("🔍 Verificando Chatbot APL")
print("=" * 60)
print()

# 1. Testa importação de módulos
print("📦 Testando importação de módulos...")
try:
    from config import CHATBOT_NAME, DATABASE_PATH, LOGO_PATH
    print("  ✅ config.py")
except Exception as e:
    print(f"  ❌ config.py: {e}")
    sys.exit(1)

try:
    from database import DatabaseManager
    print("  ✅ database.py")
except Exception as e:
    print(f"  ❌ database.py: {e}")
    sys.exit(1)

try:
    from chat_history import ChatHistory
    print("  ✅ chat_history.py")
except Exception as e:
    print(f"  ❌ chat_history.py: {e}")
    sys.exit(1)

print()

# 2. Testa banco de dados
print("🗄️  Testando banco de dados...")
try:
    db = DatabaseManager()
    schemas = db.get_all_schemas()
    print(f"  ✅ Conexão estabelecida")
    print(f"  ✅ {len(schemas)} tabelas encontradas: {', '.join(schemas.keys())}")
    
    for table in schemas.keys():
        count = db.get_table_count(table)
        print(f"     - {table}: {count:,} registros")
except Exception as e:
    print(f"  ❌ Erro: {e}")
    sys.exit(1)

print()

# 3. Testa histórico
print("💬 Testando sistema de histórico...")
try:
    history = ChatHistory()
    # Limpa histórico anterior
    history.clear_history()
    
    # Adiciona mensagem de teste
    history.add_message("user", "Teste de mensagem do usuário")
    history.add_message("assistant", "Teste de resposta do assistente", 
                       metadata={"table": "teste"})
    
    messages = history.get_messages()
    print(f"  ✅ Histórico funcional")
    print(f"  ✅ {len(messages)} mensagens no histórico")
    
    # Limpa o histórico de teste
    history.clear_history()
    print(f"  ✅ Limpeza de histórico funcional")
except Exception as e:
    print(f"  ❌ Erro: {e}")
    sys.exit(1)

print()

# 4. Verifica arquivos necessários
print("📁 Verificando arquivos necessários...")
required_files = [
    ("database.py", "Módulo de banco de dados"),
    ("chat_history.py", "Sistema de histórico"),
    ("llm_agent.py", "Agente LLM"),
    ("app.py", "Interface Streamlit"),
    ("config.py", "Configurações"),
    ("requirements.txt", "Dependências"),
    (".env", "Variáveis de ambiente"),
]

for filename, description in required_files:
    filepath = Path(filename)
    if filepath.exists():
        print(f"  ✅ {filename} - {description}")
    else:
        print(f"  ❌ {filename} - {description} (NÃO ENCONTRADO)")

print()

# 5. Verifica arquivos opcionais
print("📁 Verificando arquivos opcionais...")
optional_files = [
    (DATABASE_PATH, "Banco de dados SQLite"),
    (LOGO_PATH, "Logo do chatbot"),
]

for filepath, description in optional_files:
    if filepath.exists():
        size = filepath.stat().st_size
        size_mb = size / (1024 * 1024)
        print(f"  ✅ {filepath.name} - {description} ({size_mb:.2f} MB)")
    else:
        print(f"  ⚠️  {filepath.name} - {description} (NÃO ENCONTRADO)")

print()

# 6. Verifica API Key
print("🔑 Verificando configuração da API Key...")
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY", "")

if not api_key or api_key == "sua_chave_api_aqui":
    print("  ⚠️  API Key não configurada!")
    print("     Configure no arquivo .env para usar o chatbot")
    print("     Obtenha em: https://makersuite.google.com/app/apikey")
else:
    print(f"  ✅ API Key configurada ({api_key[:10]}...)")

print()
print("=" * 60)
print("✅ Verificação concluída!")
print()

if not api_key or api_key == "sua_chave_api_aqui":
    print("⚠️  PRÓXIMOS PASSOS:")
    print("1. Configure sua API Key do Google Gemini no arquivo .env")
    print("2. Execute: streamlit run app.py")
else:
    print("🎉 Tudo pronto! Execute: streamlit run app.py")

print()
