#!/bin/bash
# Script de início rápido para o Chatbot APL

echo "🤖 Chatbot APL - Script de Início Rápido"
echo "========================================"
echo ""

# Verifica se o arquivo .env existe
if [ ! -f ".env" ]; then
    echo "⚠️  Arquivo .env não encontrado. Criando a partir do exemplo..."
    cp .env.example .env
    echo "✅ Arquivo .env criado!"
    echo ""
fi

# Verifica se a API key está configurada
if grep -q "sua_chave_api_aqui" .env; then
    echo "❗ ATENÇÃO: Você precisa configurar sua API KEY do Google Gemini!"
    echo ""
    echo "📝 Passos:"
    echo "  1. Acesse: https://makersuite.google.com/app/apikey"
    echo "  2. Crie uma API key (é gratuito!)"
    echo "  3. Edite o arquivo .env e substitua 'sua_chave_api_aqui' pela sua chave"
    echo ""
    echo "Depois execute novamente: ./quick_start.sh"
    exit 1
fi

echo "✅ API Key configurada!"
echo ""

# Verifica se o banco de dados existe
if [ ! -f "completo_export.db" ]; then
    echo "❌ Erro: Banco de dados não encontrado!"
    echo "   Arquivo esperado: completo_export.db"
    exit 1
fi

echo "✅ Banco de dados encontrado!"
echo ""

# Testa a configuração
echo "🔍 Testando conexão com banco de dados..."
python database.py > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo "✅ Conexão com banco de dados OK!"
else
    echo "❌ Erro ao conectar com banco de dados!"
    exit 1
fi

echo ""
echo "🎉 Tudo pronto! Iniciando o chatbot..."
echo ""
echo "O chatbot abrirá automaticamente no seu navegador."
echo "Se não abrir, acesse: http://localhost:8501"
echo ""
echo "Pressione Ctrl+C para parar o servidor."
echo ""

# Inicia o Streamlit
streamlit run app.py
