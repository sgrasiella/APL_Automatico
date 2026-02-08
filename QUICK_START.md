# 🚀 Guia Rápido - Chatbot APL

## ⚡ Início Rápido (3 Passos)

### 1️⃣ Obter API Key do Google Gemini (GRATUITA)

Acesse: **https://makersuite.google.com/app/apikey**

1. Faça login com sua conta Google
2. Clique em "Create API Key"
3. Copie a chave gerada

### 2️⃣ Configurar a API Key

Edite o arquivo `.env`:

```bash
nano .env
```

Substitua `sua_chave_api_aqui` pela sua chave:

```env
GOOGLE_API_KEY=AIzaSy...sua_chave_aqui
```

Salve e feche (Ctrl+O, Enter, Ctrl+X)

### 3️⃣ Executar o Chatbot

```bash
./quick_start.sh
```

OU

```bash
streamlit run app.py
```

O chatbot abrirá automaticamente em: **http://localhost:8501**

---

## 📋 Verificar Sistema

Para verificar se tudo está OK:

```bash
python test_system.py
```

Você deve ver todas as verificações com ✅

---

## 💬 Exemplos de Perguntas

- "Qual a população de Belo Horizonte em 2010?"
- "Quais municípios têm campus do IFMG?"
- "Qual o PIB per capita de Itabirito?"
- "Quais os setores econômicos com mais empregos?"

---

## 🆘 Solução de Problemas

### Erro: "GOOGLE_API_KEY não configurada"
➡️ Edite o arquivo `.env` e adicione sua API key

### Erro: "Banco de dados não encontrado"
➡️ Verifique se `completo_export.db` está no diretório

### Porta 8501 já está em uso
➡️ Execute: `streamlit run app.py --server.port 8502`

---

## 📊 Dados Disponíveis

O chatbot tem acesso a **106.707 registros** em 3 tabelas:

- 📈 **População**: 846 registros (dados demográficos)
- 💼 **Empreendimentos**: 101.208 registros (estabelecimentos e empregos)
- 💰 **PIB/VAB**: 4.653 registros (dados econômicos)

---

## 🎯 Recursos

✅ Respostas em português brasileiro
✅ Histórico de conversas salvo automaticamente
✅ Interface moderna e intuitiva
✅ Consultas a múltiplas tabelas
✅ Proteção contra SQL injection

---

## 📚 Documentação Completa

Para mais detalhes, consulte:
- `README.md` - Documentação completa
- `walkthrough.md` - Walkthrough detalhado
- `implementation_plan.md` - Plano de implementação
