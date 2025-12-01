import sqlite3
import uuid
from src.utils.logger import get_logger

logger = get_logger("it_tool")

def provision_software(user_email: str, software_name: str) -> dict:
    """Crea un ticket reale nel database IT."""
    
    # Prezzi (simuliamo un listino)
    price_map = {"figma": 15.0, "photoshop": 25.0, "sap": 600.0}
    cost = price_map.get(software_name.lower(), 50.0)
    
    ticket_id = f"TKT-{str(uuid.uuid4())[:8]}"
    
    try:
        conn = sqlite3.connect('nexus_data.db')
        c = conn.cursor()
        # Inseriamo il ticket nel DB come farebbe un vero sistema di ticketing
        c.execute("INSERT INTO tickets VALUES (?, ?, ?, ?, ?)", 
                  (ticket_id, user_email, software_name, "PENDING", cost))
        conn.commit()
        conn.close()
        
        logger.info(f"Ticket {ticket_id} salvato nel DB.")
        
        return {
            "status": "success",
            "ticket_id": ticket_id,
            "software": software_name,
            "monthly_cost": cost,
            "message": f"Ticket {ticket_id} creato nel sistema database."
        }
    except Exception as e:
        logger.error(f"Errore scrittura DB: {e}")
        return {"status": "error", "message": "Impossibile salvare il ticket"}