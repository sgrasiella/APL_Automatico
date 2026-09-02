"""
Chatbot APL - Interface Streamlit
Chatbot especializado em dados de Arranjos Produtivos Locais de Minas Gerais
"""
import streamlit as st
import json
from pathlib import Path
import sys
import base64

# Adiciona o diretório atual ao path
sys.path.insert(0, str(Path(__file__).parent))

from database import DatabaseManager
from chat_history import ChatHistory
from llm_agent import SQLAgent
from config import (
    CHATBOT_NAME, CHATBOT_DESCRIPTION, WELCOME_MESSAGE,
    LOGO_PATH
)


# Configuração da página
st.set_page_config(
    page_title=CHATBOT_NAME,
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS customizado
st.markdown("""
<style>
    /* Estilo geral */
    .main {
        background-color: #f5f7fa;
    }
    
    /* Título principal */
    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1e3a8a;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        font-size: 1.1rem;
        color: #64748b;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    /* Mensagens do chat */
    .user-message {
        background-color: #3b82f6;
        color: white;
        padding: 1rem;
        border-radius: 1rem;
        margin: 0.5rem 0;
        margin-left: 20%;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .assistant-message {
        background-color: white;
        color: #1e293b;
        padding: 1rem;
        border-radius: 1rem;
        margin: 0.5rem 0;
        margin-right: 20%;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #10b981;
    }
    
    .message-role {
        font-weight: 600;
        font-size: 0.875rem;
        margin-bottom: 0.25rem;
        opacity: 0.8;
    }
    
    .message-content {
        font-size: 1rem;
        line-height: 1.6;
    }
    
    .metadata-badge {
        display: inline-block;
        background-color: rgba(255,255,255,0.2);
        padding: 0.25rem 0.5rem;
        border-radius: 0.5rem;
        font-size: 0.75rem;
        margin-top: 0.5rem;
    }
    
    /* Sidebar */
    .sidebar .sidebar-content {
        background-color: #1e293b;
    }
    
    /* Input de mensagem */
    .stTextInput > div > div > input {
        border-radius: 1rem;
        border: 2px solid #e2e8f0;
        padding: 0.75rem 1rem;
        font-size: 1rem;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    /* Botões */
    .stButton > button {
        border-radius: 0.75rem;
        font-weight: 600;
        padding: 0.5rem 2rem;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    /* Container do chat */
    .chat-container {
        background-color: white;
        border-radius: 1rem;
        padding: 1rem 1.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        max-height: 70vh;
        overflow-y: auto;
        margin-bottom: 1rem;
        margin-top: 0;
    }
    
    /* Logo container */
    .logo-container {
        text-align: center;
        padding: 1rem;
        background-color: white;
        border-radius: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Inicializa o estado da sessão do Streamlit"""
    if 'initialized' not in st.session_state:
        st.session_state.initialized = True
        st.session_state.db_manager = DatabaseManager()
        st.session_state.chat_history = ChatHistory()
        # Limpa o histórico ao iniciar uma nova sessão (F5 ou nova aba)
        st.session_state.chat_history.clear_history()
        st.session_state.agent = SQLAgent(
            st.session_state.db_manager,
            st.session_state.chat_history
        )
        st.session_state.show_welcome = True


def display_logo():
    """Exibe o logo do chatbot"""
    if LOGO_PATH.exists():
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.image(str(LOGO_PATH), use_container_width=True)
    else:
        st.markdown(f"<h1 class='main-title'>🤖 {CHATBOT_NAME}</h1>", unsafe_allow_html=True)
        st.markdown(f"<p class='subtitle'>{CHATBOT_DESCRIPTION}</p>", unsafe_allow_html=True)



@st.cache_data
def get_base64_logo():
    """Lê o logo e converte para base64 para uso em HTML"""
    if LOGO_PATH.exists():
        with open(LOGO_PATH, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return None


def display_message(role: str, content: str, metadata: dict = None):
    """
    Exibe uma mensagem no chat
    
    Args:
        role: 'user' ou 'assistant'
        content: Conteúdo da mensagem
        metadata: Metadados opcionais (tabela consultada, SQL, etc.)
    """
    role_name = "Você" if role == "user" else CHATBOT_NAME
    css_class = f"{role}-message"
    
    # Define o ícone/avatar
    if role == "user":
        avatar_html = "👤"
    else:
        logo_b64 = get_base64_logo()
        if logo_b64:
            avatar_html = f'<img src="data:image/png;base64,{logo_b64}" style="width: 24px; height: 24px; vertical-align: middle; margin-right: 8px; border-radius: 4px;">'
        else:
            avatar_html = "🤖"
    
    message_html = f"""
    <div class="{css_class}">
        <div class="message-role">{avatar_html} {role_name}</div>
        <div class="message-content">{content}</div>
    </div>
    """
    
    st.markdown(message_html, unsafe_allow_html=True)


def display_chat_history():
    """Exibe o histórico de conversas"""
    messages = st.session_state.chat_history.get_messages()
    
    if not messages and st.session_state.show_welcome:
        st.info(WELCOME_MESSAGE)
    
    for msg in messages:
        display_message(
            role=msg["role"],
            content=msg["content"],
            metadata=msg.get("metadata")
        )


def process_user_input(user_input: str):
    """
    Processa a entrada do usuário
    
    Args:
        user_input: Mensagem do usuário
    """
    if not user_input.strip():
        return
    
    # Desativa mensagem de boas-vindas
    st.session_state.show_welcome = False
    
    # Adiciona mensagem do usuário ao histórico
    st.session_state.chat_history.add_message("user", user_input)
    
    # Processa a pergunta com o agente
    with st.spinner("🤔 Pensando..."):
        result = st.session_state.agent.process_question(user_input)
    
    # Adiciona resposta do assistente ao histórico
    metadata = {
        "table": result.get("table"),
        "sql": result.get("sql"),
        "success": result.get("success")
    }
    
    st.session_state.chat_history.add_message(
        "assistant",
        result["answer"],
        metadata=metadata
    )
    
    # Force rerun to update chat
    st.rerun()


def main():
    """Função principal da aplicação"""
    # Inicializa estado da sessão
    initialize_session_state()
    
    # Layout de duas colunas
    col1, col2 = st.columns([1, 3])
    
    # Coluna 1: Sidebar com logo e informações
    with col1:
        st.markdown("<div class='logo-container'>", unsafe_allow_html=True)
        display_logo()
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Informações sobre o banco de dados
        st.subheader("📊 Dados Disponíveis")
        
        with st.expander("🏘️ População", expanded=False):
            st.write("Dados demográficos dos municípios de MG")
            count = st.session_state.db_manager.get_table_count("populacao")
            st.metric("Registros", f"{count:,}")
        
        with st.expander("💼 Empreendimentos", expanded=False):
            st.write("Dados sobre estabelecimentos e empregos")
            count = st.session_state.db_manager.get_table_count("emprenda")
            st.metric("Registros", f"{count:,}")
        
        with st.expander("💰 PIB/VAB", expanded=False):
            st.write("Dados econômicos dos municípios")
            count = st.session_state.db_manager.get_table_count("pibvab")
            st.metric("Registros", f"{count:,}")
        
        st.markdown("---")
        
        # Estatísticas da conversa
        st.subheader("💬 Estatísticas")
        counts = st.session_state.chat_history.count_messages()
        st.metric("Mensagens enviadas", counts["user"])
        st.metric("Respostas recebidas", counts["assistant"])
        
        st.markdown("---")
        
        # Botão para limpar histórico
        if st.button("🗑️ Limpar Histórico", use_container_width=True):
            st.session_state.chat_history.clear_history()
            st.session_state.show_welcome = True
            st.rerun()
        
        # Exportar histórico
        # Exportar histórico
        history_json = json.dumps(st.session_state.chat_history.get_messages(), ensure_ascii=False, indent=2)
        st.download_button(
            label="💾 Exportar Histórico",
            data=history_json,
            file_name="historico_conversas.json",
            mime="application/json",
            use_container_width=True
        )
    
    # Coluna 2: Área de chat
    with col2:
        st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
        
        # Exibe o histórico de conversas
        display_chat_history()
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Input de mensagem
        st.markdown("---")
        
        # Exemplos de perguntas (ANTES do input)
        # Formulário de input (Agora acima dos exemplos)
        with st.form(key="message_form", clear_on_submit=True):
            user_input = st.text_input(
                "Digite sua pergunta:",
                placeholder="Ex: Qual a população de Belo Horizonte em 2010?",
                label_visibility="collapsed"
            )
            
            col_btn1, col_btn2, col_btn3 = st.columns([3, 1, 1])
            
            with col_btn2:
                submit_button = st.form_submit_button(
                    "📤 Enviar",
                    use_container_width=True
                )
            
            if submit_button and user_input:
                process_user_input(user_input)
                
        st.markdown("---")

        # Exemplos de perguntas (Agora abaixo do input)
        st.markdown("##### 💡 Exemplos de perguntas:")
        
        example_col1, example_col2 = st.columns(2)
        
        with example_col1:
            if st.button("📊 População de BH em 2010", use_container_width=True):
                process_user_input("Qual a população de Belo Horizonte em 2010?")
            
            if st.button("🏫 Municípios com IFMG", use_container_width=True):
                process_user_input("Quais municípios têm campus do IFMG?")
            
            if st.button("🏆 Maior PIB (Municípios APL)", use_container_width=True):
                process_user_input("Qual município da base teve o maior PIB em 2010?")
                
            if st.button("📏 Área de Congonhas", use_container_width=True):
                process_user_input("Qual a área territorial de Congonhas?")
        
        with example_col2:
            if st.button("💰 PIB per capita de Itabirito", use_container_width=True):
                process_user_input("Qual o PIB per capita de Itabirito?")
            
            if st.button("💼 Setores com mais empregos", use_container_width=True):
                process_user_input("Quais os setores econômicos com mais empregos nos municípios da base?")
                
            if st.button("👥 População Total (APLs)", use_container_width=True):
                process_user_input("Qual a população total dos municípios?")
                
            if st.button("📉 VAB da Agropecuária", use_container_width=True):
                process_user_input("Qual município tem o maior VAB na Agropecuária?")


if __name__ == "__main__":
    main()
