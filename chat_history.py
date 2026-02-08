"""
Sistema de histórico de conversas do chatbot
"""
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
from config import HISTORY_PATH, MAX_HISTORY_MESSAGES


class ChatHistory:
    """Gerencia o histórico de conversas do chatbot"""
    
    def __init__(self, history_path: Path = HISTORY_PATH):
        """
        Inicializa o sistema de histórico
        
        Args:
            history_path: Caminho para o arquivo de histórico
        """
        self.history_path = history_path
        self.messages: List[Dict[str, Any]] = []
        self.load_history()
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """
        Adiciona uma mensagem ao histórico
        
        Args:
            role: Papel do autor ('user' ou 'assistant')
            content: Conteúdo da mensagem
            metadata: Metadados opcionais (query SQL, tabela consultada, etc.)
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.messages.append(message)
        
        # Limita o tamanho do histórico
        if len(self.messages) > MAX_HISTORY_MESSAGES:
            self.messages = self.messages[-MAX_HISTORY_MESSAGES:]
        
        self.save_history()
    
    def get_messages(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Obtém as mensagens do histórico
        
        Args:
            limit: Número máximo de mensagens a retornar (None = todas)
            
        Returns:
            Lista de mensagens
        """
        if limit:
            return self.messages[-limit:]
        return self.messages
    
    def get_context_for_llm(self, limit: int = 10) -> List[Dict[str, str]]:
        """
        Obtém o contexto formatado para o LLM
        
        Args:
            limit: Número de mensagens recentes a incluir
            
        Returns:
            Lista de mensagens formatadas para o LLM
        """
        recent_messages = self.get_messages(limit)
        
        # Formata mensagens para o LLM (apenas role e content)
        context = []
        for msg in recent_messages:
            context.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        return context
    
    def clear_history(self):
        """Limpa todo o histórico de conversas"""
        self.messages = []
        self.save_history()
    
    def save_history(self):
        """Salva o histórico em arquivo JSON"""
        try:
            with open(self.history_path, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Erro ao salvar histórico: {str(e)}")
    
    def load_history(self):
        """Carrega o histórico do arquivo JSON"""
        try:
            if self.history_path.exists():
                with open(self.history_path, 'r', encoding='utf-8') as f:
                    self.messages = json.load(f)
            else:
                self.messages = []
        except Exception as e:
            print(f"Erro ao carregar histórico: {str(e)}")
            self.messages = []
    
    def get_last_user_message(self) -> Optional[str]:
        """
        Obtém a última mensagem do usuário
        
        Returns:
            Conteúdo da última mensagem do usuário ou None
        """
        for msg in reversed(self.messages):
            if msg["role"] == "user":
                return msg["content"]
        return None
    
    def get_last_assistant_message(self) -> Optional[str]:
        """
        Obtém a última mensagem do assistente
        
        Returns:
            Conteúdo da última mensagem do assistente ou None
        """
        for msg in reversed(self.messages):
            if msg["role"] == "assistant":
                return msg["content"]
        return None
    
    def count_messages(self) -> Dict[str, int]:
        """
        Conta o número de mensagens por role
        
        Returns:
            Dicionário com contagem de mensagens
        """
        counts = {"user": 0, "assistant": 0}
        for msg in self.messages:
            role = msg.get("role")
            if role in counts:
                counts[role] += 1
        return counts
    
    def export_history(self, filepath: Path) -> bool:
        """
        Exporta o histórico para um arquivo
        
        Args:
            filepath: Caminho para o arquivo de exportação
            
        Returns:
            True se exportado com sucesso, False caso contrário
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Erro ao exportar histórico: {str(e)}")
            return False


# Exemplo de uso
if __name__ == "__main__":
    history = ChatHistory()
    
    # Adiciona mensagens de teste
    history.add_message("user", "Qual a população de Belo Horizonte?")
    history.add_message(
        "assistant", 
        "A população de Belo Horizonte em 2010 era de 2.375.151 habitantes.",
        metadata={"table": "populacao", "query": "SELECT * FROM populacao WHERE nm_mun = 'Belo Horizonte'"}
    )
    
    # Exibe estatísticas
    counts = history.count_messages()
    print(f"📊 Mensagens: {counts['user']} do usuário, {counts['assistant']} do assistente")
    
    # Exibe histórico
    print("\n💬 Histórico de conversas:")
    for msg in history.get_messages():
        role_emoji = "👤" if msg["role"] == "user" else "🤖"
        print(f"{role_emoji} {msg['content'][:50]}...")
