# Guia de Publicação do Chatbot APL

Este guia explica como colocar seu chatbot no ar gratuitamente usando o **Streamlit Community Cloud**.

## 1. Pré-requisitos

Certifique-se de que os seguintes arquivos estão na pasta do seu projeto (já foram criados para você):
- `app.py` (aplicação principal)
- `requirements.txt` (lista de bibliotecas)
- `.gitignore` (para não enviar arquivos sensíveis)
- `completo_export.db` (banco de dados)
- `LogoChatAPLTransparente.png` (se houver logo)

## 2. Configurar o Repositório no GitHub

O Streamlit Cloud lê o código diretamente do GitHub. Você precisará enviar seu projeto para lá.

1.  Crie uma conta no [GitHub](https://github.com/) se não tiver.
2.  Crie um **novo repositório** (público ou privado).
    - Nome sugestivo: `chatbot-apl-mg`
3.  No terminal do seu computador, na pasta do projeto:
    ```bash
    git init
    # Adicionar o banco de dados (que pode estar bloqueado por .gitignore)
    git add -f completo_export.db
    git add .
    git commit -m "Versão inicial do Chatbot APL"
    git branch -M main
    # Substitua a URL abaixo pela do SEU repositório criado
    git remote add origin https://github.com/SEU_USUARIO/chatbot-apl-mg.git
    git push -u origin main
    ```

## 3. Configurar no Streamlit Community Cloud

1.  Acesse [share.streamlit.io](https://share.streamlit.io/) e faça login (pode usar sua conta do GitHub).
2.  Clique em **"New app"**.
3.  Preencha os campos:
    - **Repository**: Selecione seu repositório (`seu-usuario/chatbot-apl-mg`).
    - **Branch**: `main`.
    - **Main file path**: `app.py`.
4.  **IMPORTANTE**: Antes de clicar em Deploy, clique em **"Advanced settings"**.

## 4. Configurar a Chave da API (Secrets)

Para que o chatbot acesse o Google Gemini, você precisa configurar a chave de API de forma segura.

1.  Na tela de criação do app (ou nas configurações do app depois de criado), vá em **"Secrets"**.
2.  Cole o seguinte conteúdo (substituindo pela sua chave real que está no arquivo `.env`):

    Copie e cole **EXATAMENTE** a linha abaixo (sem espaços extras no início e sem aspas triplas):

    ```toml
GOOGLE_API_KEY = "sua-chave-api-aqui-sem-aspas-ou-com-aspas"
    ```
    
    *Dica: Certifique-se de que não há espaços antes de `GOOGLE_API_KEY`.*

3.  Clique em **"Save"**.

## 5. Publicar!

1.  Clique em **"Deploy!"**.
2.  Aguarde o processo de instalação (pode levar alguns minutos na primeira vez).
3.  Seu app estará no ar! O link será algo como `https://chatbot-apl-mg.streamlit.app`.

---

### Solução de Problemas Comuns

- **Erro "Module not found"**: Verifique se o nome da biblioteca está no `requirements.txt`.
- **Erro de Banco de Dados**: Certifique-se de que o arquivo `.db` foi enviado para o GitHub. Use `git add -f completo_export.db` se necessário.
