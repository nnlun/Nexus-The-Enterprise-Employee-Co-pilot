import sqlite3
from src.utils.logger import get_logger

logger = get_logger("finance_tool")

def check_budget(department: str, cost: float) -> dict:
    """Verifica il budget interrogando il database aziendale (SQLite)."""
    logger.info(f"Query Database Budget per {department}, importo: ${cost}")
    
    try:
        conn = sqlite3.connect('nexus_data.db')
        c = conn.cursor()
        
        c.execute("SELECT remaining_amount FROM budgets WHERE department=?", (department,))
        result = c.fetchone()
        conn.close()
        
        if not result:
            return {"approved": False, "reason": f"Dipartimento '{department}' non trovato nel DB."}
            
        remaining = result[0]
        logger.info(f"Budget rimanente per {department}: ${remaining}")
        
        if cost > remaining:
            return {
                "approved": False, 
                "reason": f"Budget insufficiente. Rimanente: ${remaining}, Richiesto: ${cost}"
            }
            
        return {"approved": True, "reason": "Budget disponibile"}

    except Exception as e:
        logger.error(f"Errore DB: {e}")
        return {"approved": False, "reason": "Errore di connessione al database"}