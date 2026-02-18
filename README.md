# Chatbot APL - Assistente Inteligente para Dados de APLs dos Municípios no entorno do IFMG

🤖 Chatbot especializado em consultar dados de Arranjos Produtivos Locais (APLs) de Minas Gerais usando inteligência artificial.

## 📋 Descrição

Este chatbot utiliza o Google Gemini para processar perguntas em linguagem natural e convertê-las em queries SQL, consultando um banco de dados com informações sobre:

- 📊 **População**: Dados demográficos dos municípios de Minas Gerais
- 💼 **Empreendimentos**: Informações sobre estabelecimentos, empregos e setores econômicos
- 💰 **PIB/VAB**: Dados econômicos e Valor Adicionado Bruto por município

## 🚀 Instalação

### 1. Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)
- Chave de API do Google Gemini (gratuita)

### 2. Instalação das Dependências

```bash
cd /home/silvia/APL_Automatico
pip install -r requirements.txt
```

### 3. Configuração da API Key

1. Obtenha sua chave de API do Google Gemini em: https://makersuite.google.com/app/apikey
2. Copie o arquivo de exemplo:
   ```bash
   cp .env.example .env
   ```
3. Edite o arquivo `.env` e adicione sua chave:
   ```
   GOOGLE_API_KEY=sua_chave_aqui
   ```

## 🎯 Como Usar

### Executar o Chatbot

```bash
streamlit run app.py
```

O chatbot abrirá automaticamente no seu navegador em `http://localhost:8501`

### Exemplos de Perguntas

- "Qual a população de Belo Horizonte em 2010?"
- "Quais municípios têm campus do IFMG?"
- "Qual o PIB per capita de Itabirito?"
- "Quais os setores econômicos com mais empregos em Minas Gerais?"
- "Mostre os 5 municípios com maior população"
- "Qual a remuneração média no setor de comércio em 2010?"

## 📁 Estrutura do Projeto

```
APL_Automatico/
├── app.py                          # Interface Streamlit principal
├── config.py                       # Configurações do sistema
├── database.py                     # Gerenciador do banco de dados
├── chat_history.py                 # Sistema de histórico de conversas
├── llm_agent.py                    # Agente LLM (Google Gemini)
├── requirements.txt                # Dependências Python
├── .env.example                    # Exemplo de variáveis de ambiente
├── completo_export.db             # Banco de dados SQLite
├── LogoChatAPLTransparente.png    # Logo do chatbot
└── README.md                       # Este arquivo
```

## 🔧 Componentes do Sistema

### 1. Database Manager (`database.py`)
- Gerencia conexões com SQLite
- Executa queries de forma segura
- Valida queries SQL
- Fornece esquema das tabelas

### 2. Chat History (`chat_history.py`)
- Armazena histórico de conversas
- Persiste dados em JSON
- Limita tamanho do histórico
- Permite exportação

### 3. LLM Agent (`llm_agent.py`)
- Converte perguntas em SQL usando Gemini
- Interpreta resultados
- Mantém contexto da conversa
- Valida segurança das queries

### 4. Interface Streamlit (`app.py`)
- Layout de duas colunas
- Chat interativo
- Estatísticas em tempo real
- Botões de exemplo

## 🛡️ Segurança

- ✅ Apenas queries SELECT são permitidas
- ✅ Validação de queries SQL
- ✅ Proteção contra SQL injection
- ✅ API key armazenada em variável de ambiente

## 📊 Estrutura do Banco de Dados

### Tabela: populacao
Dados demográficos dos municípios
- `cd_mun`: Código do município
- `nm_mun`: Nome do município
- `area_km2`: Área em km²
- `ano`: Ano do censo
- `populacao`: População total
- `campi_ifmg`: Indica se tem campus do IFMG

### Tabela: emprenda
Dados sobre empreendimentos e empregos
- `cd_mun`: Código do município
- `ano`: Ano
- `classe`, `secao`, `divisao`: Classificação econômica
- `numero_estabelecimentos`: Quantidade de estabelecimentos
- `numero_empregos`: Quantidade de empregos
- `remuneracao_media`: Remuneração média
- `massa_salarial`: Massa salarial total

### Tabela: pibvab
Dados econômicos (PIB e Valor Adicionado Bruto)
- `cd_mun`: Código do município
- `nm_mun`: Nome do município
- `ano`: Ano
- `valor_agropecuaria`: Valor da agropecuária
- `valor_industria`: Valor da indústria
- `valor_servicos`: Valor de serviços
- `pib`: PIB total
- `pib_per_capita_rs`: PIB per capita em R$

## 🐛 Solução de Problemas

### Erro: "GOOGLE_API_KEY não configurada"
- Verifique se o arquivo `.env` existe
- Confirme que a chave de API está correta

### Erro ao conectar com o banco de dados
- Verifique se o arquivo `completo_export.db` está no diretório
- Confirme as permissões de leitura do arquivo

### Interface não abre
- Verifique se o Streamlit está instalado: `pip show streamlit`
- Tente uma porta diferente: `streamlit run app.py --server.port 8502`

## 📝 Histórico de Conversas

O histórico é salvo automaticamente em `chat_history.json` e pode ser:
- Visualizado na interface
- Limpo com o botão "Limpar Histórico"
- Exportado com o botão "Exportar Histórico"

## 🎨 Personalização

### Alterar o nome do chatbot
Edite `config.py`:
```python
CHATBOT_NAME = "Seu Nome"
CHATBOT_DESCRIPTION = "Sua descrição"
```

### Alterar o modelo LLM
Edite `config.py`:
```python
MODEL_NAME = "gemini-pro"  # ou outro modelo
TEMPERATURE = 0.3  # 0-1 (maior = mais criativo)
```

## 📄 Licença

Este projeto foi desenvolvido para análise de dados de APLs de Minas Gerais.

## 👥 Suporte

Para problemas ou dúvidas, consulte a documentação dos componentes individuais ou os comentários no código-fonte.
