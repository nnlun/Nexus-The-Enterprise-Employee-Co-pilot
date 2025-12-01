import sqlite3

def init_db():
    conn = sqlite3.connect('nexus_data.db')
    c = conn.cursor()
    
    # 1. Tabella BUDGET (Per Finance Agent)
    c.execute('''CREATE TABLE IF NOT EXISTS budgets
                 (department TEXT PRIMARY KEY, remaining_amount REAL)''')
    # Dati iniziali
    c.execute("INSERT OR REPLACE INTO budgets VALUES ('Engineering', 5000.0)")
    c.execute("INSERT OR REPLACE INTO budgets VALUES ('Design', 200.0)")
    c.execute("INSERT OR REPLACE INTO budgets VALUES ('HR', 1000.0)")
    
    # 2. Tabella TICKETS (Per IT Agent)
    c.execute('''CREATE TABLE IF NOT EXISTS tickets
                 (id TEXT PRIMARY KEY, user_email TEXT, item TEXT, status TEXT, cost REAL)''')
    
    conn.commit()
    conn.close()
    print("✅ Database 'nexus_data.db' inizializzato con successo.")

if __name__ == "__main__":
    init_db()