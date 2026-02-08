import sqlite3
import pandas as pd

# Conectar ao banco
conn = sqlite3.connect('completo_export.db')

print("--- IFMG Campuses (populacao) ---")
try:
    query = "SELECT DISTINCT campi_ifmg FROM populacao"
    df = pd.read_sql_query(query, conn)
    print(df)
except Exception as e:
    print(e)

print("\n--- Sectors/Classes (emprenda) ---")
try:
    # Verifying column names first
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(emprenda)")
    columns = [info[1] for info in cursor.fetchall()]
    print(f"Columns in emprenda: {columns}")
    
    # Check for potential industry-related columns usually named 'secao' or 'classe'
    possible_cols = [c for c in columns if 'nm_' in c or 'cnae' in c or 'setor' in c]
    for col in possible_cols:
        print(f"\nUnique values in {col} (first 20):")
        query = f"SELECT DISTINCT {col} FROM emprenda LIMIT 20"
        print(pd.read_sql_query(query, conn))
        
except Exception as e:
    print(e)
    
conn.close()
