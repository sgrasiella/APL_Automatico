from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("Erro: GOOGLE_API_KEY não encontrada no .env")
    exit(1)

client = genai.Client(api_key=api_key)

try:
    print("Listando modelos disponíveis:")
    for model in client.models.list(config={"page_size": 100}):
        print(f"- {model.name}")
except Exception as e:
    print(f"Erro ao listar modelos: {e}")
