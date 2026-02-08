"""
Agente LLM para processamento de linguagem natural e geração de queries SQL
"""
from google import genai
from google.genai import types
import time
from typing import Dict, Any, Optional, List
import json
import re
from config import (
    GOOGLE_API_KEY, MODEL_NAME, TEMPERATURE, MAX_TOKENS,
    OUT_OF_SCOPE_MESSAGE, DATABASE_TABLES
)
from database import DatabaseManager
from chat_history import ChatHistory


class SQLAgent:
    """Agente LLM que converte perguntas em queries SQL e interpreta resultados usando Google Gemini"""
    
    def __init__(self, db_manager: DatabaseManager, chat_history: ChatHistory):
        """
        Inicializa o agente SQL
        
        Args:
            db_manager: Gerenciador de banco de dados
            chat_history: Sistema de histórico de conversas
        """
        self.db = db_manager
        self.history = chat_history
        
        # Configura API do Google Gemini
        if not GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY não configurada. Configure no arquivo .env")
        
        self.client = genai.Client(api_key=GOOGLE_API_KEY)
        self.model_name = MODEL_NAME
        
        # Obtém esquema do banco de dados
        self.schemas = self._get_database_schema_description()
        
    def _generate_content_with_retry(self, prompt, config=None, max_retries=5):
        """Tenta gerar conteúdo com retry em caso de erro 429"""
        for attempt in range(max_retries):
            try:
                return self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=config
                )
            except Exception as e:
                error_str = str(e)
                if "429" in error_str and attempt < max_retries - 1:
                    # Tenta extrair tempo de espera da mensagem de erro
                    wait_time = 2 ** attempt  # Backoff padrão
                    
                    # Backoff mais agressivo para garantir
                    wait_time = max(wait_time, 2 * (attempt + 1))
                    
                    print(f"⚠️ Erro 429 (Limite de API). Tentando novamente em {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                elif attempt == max_retries - 1:
                    raise e
                else:
                    raise e
    
    def _get_database_schema_description(self) -> str:
        """
        Gera descrição textual do esquema do banco de dados
        
        Returns:
            Descrição formatada do esquema
        """
        schemas = self.db.get_all_schemas()
        
        description = "# ESQUEMA DO BANCO DE DADOS\n\n"
        
        for table_name, columns in schemas.items():
            description += f"## Tabela: {table_name}\n"
            
            # Adiciona descrição contextual da tabela
            if table_name == "populacao":
                description += "Contém dados demográficos dos municípios. 'campi_ifmg': 1 = TEM campus, 0 = NÃO tem.\n"
            elif table_name == "emprenda":
                description += "Contém dados de empresas. Coluna 'secao' tem valores como: 'Indústrias de Transformação', 'Comércio', 'Construção', 'Indústrias Extrativas', etc.\n"
            elif table_name == "pibvab":
                description += "Contém dados econômicos (PIB, Valor Adicionado Bruto) por município e atividade econômica\n"
            
            description += "Colunas:\n"
            for col in columns:
                description += f"  - {col['name']} ({col['type']})\n"
            description += "\n"
        
        return description
    
    def _create_system_prompt(self) -> str:
        """
        Cria o prompt do sistema para o LLM
        
        Returns:
            Prompt do sistema
        """
        return f"""Você é um assistente especialista em dados de APLs (Arranjos Produtivos Locais) de Minas Gerais.

Seu trabalho é:
1. Analisar perguntas do usuário em português brasileiro
2. Gerar queries SQL válidas para consultar o banco de dados
3. Interpretar os resultados e fornecer respostas naturais e informativas

{self.schemas}

## REGRAS IMPORTANTES:

1. **Escopo Geográfico**:
   - A base de dados contém dados dos municípios no entorno dos campi do IFMG.
   - **SEMPRE gere a query SQL** para a cidade solicitada pelo usuário, mesmo que você não saiba se ela está na base.
   - Deixe que o BANCO DE DADOS verifique se a cidade existe ou não (se não existir, a query retornará vazio).

2. **Geração de SQL**:
   - Gere apenas queries SELECT.
   - Use nomes de tabelas e colunas EXATAMENTE como mostrados no esquema.
   - **Campi IFMG**: A coluna `campi_ifmg` usa **1** para "Sim" e **0** para "Não".
     - Ex: `WHERE campi_ifmg = 1` (para buscar quem tem campus)
   - **Setores (Indústria/Comércio)**: Use a tabela `emprenda` e filtre pela coluna `secao`.
     - Ex: `WHERE secao LIKE 'Indústrias%'` (para industrias extrativas e de transformação)
   - Retorne a query SQL em formato JSON PURO **EM UMA ÚNICA LINHA**, sem quebras de linha\n: {{"sql": "SELECT ...", "table": "nome_da_tabela"}}

3. **Respostas ao Usuário**:
   - Sempre responda em português brasileiro de forma NATURAL.
   - Se a query retornar vazio, explique que não temos dados para aquele município especificamente.

## EXEMPLOS:

Pergunta: "Qual a população de Belo Horizonte em 2010?"
Resposta SQL: {{"sql": "SELECT populacao FROM populacao WHERE nm_mun = 'Belo Horizonte' AND ano = 2010", "table": "populacao"}}

Pergunta: "Quais municípios têm campus do IFMG?"
Resposta SQL: {{"sql": "SELECT nm_mun FROM populacao WHERE campi_ifmg = 1", "table": "populacao"}}

Pergunta: "Quantos estabelecimentos industriais existem em Contagem?"
Resposta SQL: {{"sql": "SELECT SUM(numero_estabelecimentos) FROM emprenda WHERE nm_mun = 'Contagem' AND secao LIKE 'Indústrias%'", "table": "emprenda"}}
"""
    
    def process_question(self, question: str) -> Dict[str, Any]:
        """
        Processa uma pergunta do usuário
        
        Args:
            question: Pergunta do usuário
            
        Returns:
            Dicionário com resposta e metadados
        """
        try:
            # Passo 1: Gera a query SQL
            sql_response = self._generate_sql(question)
            
            # Se houve erro na geração (não apenas fora do escopo)
            if sql_response and sql_response.get("error"):
                 return {
                    "answer": f"⚠️ Erro técnico na IA: {sql_response.get('error')}",
                    "sql": None,
                    "table": None,
                    "success": False,
                    "error": sql_response.get("error")
                }
            
            if not sql_response or (not sql_response.get("sql") and not sql_response.get("table")):
                return {
                    "answer": OUT_OF_SCOPE_MESSAGE,
                    "sql": None,
                    "table": None,
                    "success": False
                }
            
            # Verifica erro de cota
            if sql_response.get("error") == "quota_exceeded":
                return {
                    "answer": "⚠️ O limite de uso diário da Inteligência Artificial foi atingido. Por favor, aguarde alguns minutos e tente novamente.",
                    "sql": None,
                    "table": None,
                    "success": False,
                    "error": "quota_exceeded"
                }

            sql_query = sql_response.get("sql")
            table_name = sql_response.get("table")
            
            # Passo 2: Valida e executa a query
            if not self.db.is_safe_query(sql_query):
                return {
                    "answer": "Desculpe, não posso executar essa query por questões de segurança.",
                    "sql": sql_query,
                    "table": table_name,
                    "success": False
                }
            
            results = self.db.execute_query(sql_query)
            
            # Passo 3: Interpreta os resultados
            answer = self._interpret_results(question, results, table_name, sql_query)
            
            return {
                "answer": answer,
                "sql": sql_query,
                "table": table_name,
                "results": results,
                "success": True
            }
            
        except Exception as e:
            error_msg = f"Desculpe, ocorreu um erro ao processar sua pergunta: {str(e)}"
            return {
                "answer": error_msg,
                "sql": None,
                "table": None,
                "success": False,
                "error": str(e)
            }
    
    def _generate_sql(self, question: str) -> Optional[Dict[str, str]]:
        """
        Gera query SQL a partir da pergunta
        
        Args:
            question: Pergunta do usuário
            
        Returns:
            Dicionário com SQL e tabela ou None
        """
        # Obtém contexto do histórico
        context = self.history.get_context_for_llm(limit=5)
        
        # Cria o prompt
        prompt = f"""{self._create_system_prompt()}

## HISTÓRICO DA CONVERSA:
{json.dumps(context, ensure_ascii=False, indent=2)}

## PERGUNTA ATUAL:
{question}

## SUA TAREFA:
Gere uma query SQL para responder a pergunta. Retorne APENAS um JSON válido no formato:
{{"sql": "sua query SELECT aqui", "table": "nome da tabela principal consultada"}}

Se a pergunta estiver fora do escopo dos dados disponíveis, retorne:
{{"sql": null, "table": null}}
"""
        
        try:
            response = self._generate_content_with_retry(
                prompt,
                config=types.GenerateContentConfig(
                    temperature=TEMPERATURE,
                    max_output_tokens=MAX_TOKENS,
                    response_mime_type="application/json"
                )
            )
            
            # Parse JSON
            # response.text is directly accessible in the new SDK object structure
            response_text = response.text.strip()
            
            # Remove markdown code blocks se presentes (tratamento mais robusto)
            # Remove ```json no início e ``` no final, ou apenas ```
            clean_text = re.sub(r'^```(?:json)?\s*', '', response_text)
            clean_text = re.sub(r'\s*```$', '', clean_text)
            clean_text = clean_text.strip()
            
            # Parse JSON
            try:
                sql_response = json.loads(clean_text)
                return sql_response
            except json.JSONDecodeError as e:
                # Fallback: Tenta encontrar o primeiro { e o último }
                match = re.search(r'(\{.*\})', response_text, re.DOTALL)
                if match:
                    try:
                        sql_response = json.loads(match.group(1))
                        return sql_response
                    except:
                        pass
                
                print(f"Erro ao decodificar JSON: {e}. Texto original: {response_text}")
                return {"error": f"Erro na resposta da IA: {str(e)}"}
            
        except Exception as e:
            error_str = str(e)
            if "429" in error_str:
                print(f"Erro de cota (429): {error_str}")
                return {"error": "quota_exceeded"}
            
            print(f"Erro ao gerar SQL: {error_str}")
            return {"error": str(e)}
    
    def _interpret_results(self, question: str, results: List[Dict], table_name: str, sql_query: str) -> str:
        """
        Interpreta os resultados da query e gera resposta natural
        
        Args:
            question: Pergunta original do usuário
            results: Resultados da query
            table_name: Nome da tabela consultada
            sql_query: Query SQL executada
            
        Returns:
            Resposta em linguagem natural
        """
        if not results:
            return "Não encontrei dados que correspondam à sua pergunta. Pode tentar reformular ou fazer outra pergunta?"
        
        # Cria prompt para interpretação
        prompt = f"""Com base na pergunta do usuário e nos resultados da consulta, forneça uma resposta clara e informativa em português brasileiro.

PERGUNTA: {question}

RESULTADOS DA CONSULTA:
{json.dumps(results[:50], ensure_ascii=False, indent=2)}
{f"... e mais {len(results) - 50} resultados" if len(results) > 50 else ""}

INSTRUÇÕES CRÍTICAS:
1. Forneça uma resposta NATURAL e CONVERSACIONAL
2. NUNCA use termos técnicos como: SQL, query, tabela, banco de dados, SELECT, consulta
3. NUNCA mostre código de programação, sintaxe SQL, ou qualquer código técnico
4. NÃO diga "conforme a tabela {table_name}" ou "de acordo com o banco de dados"
5. Diga: "De acordo com nossos dados...", "Com base nas informações disponíveis...", ou similar
6. Inclua os dados mais relevantes dos resultados
7. Formate números apropriadamente (separadores de milhares, valores monetários em R$)
8. Se houver muitos resultados, resuma os principais pontos
9. Seja conciso mas informativo
10. Responda como se estivesse conversando com alguém que NÃO conhece programação
11. NUNCA mencione aspectos técnicos da consulta ou implementação

RESPOSTA:"""
        
        try:
            response = self._generate_content_with_retry(
                prompt,
                config=types.GenerateContentConfig(
                    temperature=0.0,
                    max_output_tokens=MAX_TOKENS
                )
            )
            
            return response.text.strip()
            
        except Exception as e:
            # Fallback: resposta simples baseada nos resultados
            if len(results) == 1:
                return f"Encontrei o seguinte resultado na tabela {table_name}: {results[0]}"
            else:
                return f"Encontrei {len(results)} resultados na tabela {table_name}. Primeiros resultados: {results[:3]}"


# Exemplo de uso
if __name__ == "__main__":
    db = DatabaseManager()
    history = ChatHistory()
    agent = SQLAgent(db, history)
    
    # Testa perguntas
    questions = [
        "Qual a população de Belo Horizonte em 2010?",
        "Quais municípios têm campus do IFMG?",
        "Qual o PIB per capita de Itabirito?"
    ]
    
    for q in questions:
        print(f"\n❓ {q}")
        result = agent.process_question(q)
        print(f"✅ {result['answer']}")
        if result.get('sql'):
            print(f"🔍 SQL: {result['sql']}")
