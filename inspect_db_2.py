import sqlite3
import pandas as pd

conn = sqlite3.connect('completo_export.db')

print("\n--- Unique values in 'secao' (emprenda) ---")
try:
    query = "SELECT DISTINCT secao FROM emprenda"
    df = pd.read_sql_query(query, conn)
    print(df)
except Exception as e:
    print(e)
    
print("\n--- Unique values in 'divisao' (emprenda) - First 10 ---")
try:
    query = "SELECT DISTINCT divisao FROM emprenda LIMIT 10"
    df = pd.read_sql_query(query, conn)
    print(df)
except Exception as e:
    print(e)

conn.close()
