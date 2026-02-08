"""
Gerenciador de conexão e operações com banco de dados SQLite
"""
import sqlite3
from typing import List, Dict, Any, Optional
from pathlib import Path
import pandas as pd
from config import DATABASE_PATH, DATABASE_TABLES


class DatabaseManager:
    """Gerencia a conexão e operações com o banco de dados SQLite"""
    
    def __init__(self, db_path: Path = DATABASE_PATH):
        """
        Inicializa o gerenciador de banco de dados
        
        Args:
            db_path: Caminho para o arquivo do banco de dados
        """
        self.db_path = db_path
        self._validate_database()
    
    def _validate_database(self):
        """Valida se o banco de dados existe e está acessível"""
        if not self.db_path.exists():
            raise FileNotFoundError(f"Banco de dados não encontrado: {self.db_path}")
    
    def get_connection(self) -> sqlite3.Connection:
        """
        Cria e retorna uma conexão com o banco de dados
        
        Returns:
            Conexão SQLite
        """
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row  # Permite acessar colunas por nome
        return conn
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        Executa uma query SQL e retorna os resultados
        
        Args:
            query: Query SQL a ser executada
            params: Parâmetros para a query (para queries parametrizadas)
            
        Returns:
            Lista de dicionários com os resultados
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                
                # Converte resultados para lista de dicionários
                columns = [description[0] for description in cursor.description] if cursor.description else []
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
                
                return results
        except sqlite3.Error as e:
            raise Exception(f"Erro ao executar query: {str(e)}")
    
    def execute_query_df(self, query: str, params: tuple = ()) -> pd.DataFrame:
        """
        Executa uma query SQL e retorna os resultados como DataFrame
        
        Args:
            query: Query SQL a ser executada
            params: Parâmetros para a query
            
        Returns:
            DataFrame pandas com os resultados
        """
        try:
            with self.get_connection() as conn:
                df = pd.read_sql_query(query, conn, params=params)
                return df
        except Exception as e:
            raise Exception(f"Erro ao executar query: {str(e)}")
    
    def get_table_schema(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Obtém o esquema de uma tabela
        
        Args:
            table_name: Nome da tabela
            
        Returns:
            Lista de dicionários com informações das colunas
        """
        query = f"PRAGMA table_info({table_name})"
        return self.execute_query(query)
    
    def get_all_schemas(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Obtém o esquema de todas as tabelas
        
        Returns:
            Dicionário com nome da tabela como chave e esquema como valor
        """
        schemas = {}
        for table in DATABASE_TABLES:
            schemas[table] = self.get_table_schema(table)
        return schemas
    
    def get_sample_data(self, table_name: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Obtém dados de exemplo de uma tabela
        
        Args:
            table_name: Nome da tabela
            limit: Número de linhas a retornar
            
        Returns:
            Lista de dicionários com dados de exemplo
        """
        query = f"SELECT * FROM {table_name} LIMIT ?"
        return self.execute_query(query, (limit,))
    
    def validate_query(self, query: str) -> bool:
        """
        Valida uma query SQL sem executá-la
        
        Args:
            query: Query SQL a ser validada
            
        Returns:
            True se a query é válida, False caso contrário
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                # Usa EXPLAIN para validar sem executar
                cursor.execute(f"EXPLAIN {query}")
                return True
        except sqlite3.Error:
            return False
    
    def is_safe_query(self, query: str) -> bool:
        """
        Verifica se uma query é segura (apenas SELECT)
        
        Args:
            query: Query SQL a ser verificada
            
        Returns:
            True se a query é segura, False caso contrário
        """
        # Remove espaços em branco e converte para minúsculas
        clean_query = query.strip().lower()
        
        # Verifica se começa com SELECT
        if not clean_query.startswith("select"):
            return False
        
        # Lista de palavras-chave perigosas
        dangerous_keywords = [
            "insert", "update", "delete", "drop", "create", 
            "alter", "truncate", "replace", "rename"
        ]
        
        # Verifica se contém alguma palavra-chave perigosa
        for keyword in dangerous_keywords:
            if keyword in clean_query:
                return False
        
        return True
    
    def get_table_count(self, table_name: str) -> int:
        """
        Obtém o número total de registros em uma tabela
        
        Args:
            table_name: Nome da tabela
            
        Returns:
            Número de registros
        """
        query = f"SELECT COUNT(*) as count FROM {table_name}"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0


# Exemplo de uso
if __name__ == "__main__":
    db = DatabaseManager()
    
    # Testa conexão
    print("✅ Conexão com banco de dados estabelecida!")
    
    # Mostra esquema das tabelas
    print("\n📋 Esquema das tabelas:")
    schemas = db.get_all_schemas()
    for table_name, schema in schemas.items():
        print(f"\n{table_name.upper()}:")
        for col in schema:
            print(f"  - {col['name']}: {col['type']}")
    
    # Mostra contagem de registros
    print("\n📊 Contagem de registros:")
    for table in DATABASE_TABLES:
        count = db.get_table_count(table)
        print(f"  - {table}: {count:,} registros")
