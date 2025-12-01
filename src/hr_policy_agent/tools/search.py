import os
import numpy as np
from google.genai import Client
from dotenv import load_dotenv

load_dotenv()
client = Client(api_key=os.environ["GOOGLE_API_KEY"])

def get_embedding(text: str):
    """Ottiene il vettore numerico per un testo usando Gemini."""
    result = client.models.embed_content(
        model="text-embedding-004",
        contents=text
    )
    return result.embeddings[0].values

def cosine_similarity(vec1, vec2):
    """Calcola quanto sono simili due vettori."""
    return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

def search_policy(query: str) -> str:
    """
    Cerca nel manuale usando RAG Semantico (Embeddings) invece di parole chiave.
    """
    try:
        # 1. Carica il file
        current_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = "src/hr_policy_agent/policy.txt"
        
        with open(file_path, 'r') as f:
            text = f.read()
            
        # 2. Chunking: Dividi il testo in paragrafi (o "chunks")
        # Una policy reale è divisa in sezioni. Simuliamo dividendo per righe vuote.
        chunks = [p.strip() for p in text.split('\n') if p.strip()]
        
        if not chunks:
            return "Errore: Il file policy.txt è vuoto."

        # 3. Embedding della Query
        query_embedding = get_embedding(query)
        
        # 4. Ricerca Semantica
        best_score = -1
        best_chunk = ""
        
        print(f"[RAG] Analizzando {len(chunks)} sezioni per: '{query}'")
        
        for chunk in chunks:
            # In produzione, questi embeddings sarebbero pre-calcolati in un Vector DB (es. ChromaDB)
            chunk_embedding = get_embedding(chunk)
            score = cosine_similarity(query_embedding, chunk_embedding)
            
            if score > best_score:
                best_score = score
                best_chunk = chunk
        
        # Soglia di rilevanza (se il punteggio è basso, non abbiamo trovato nulla)
        if best_score < 0.5:
            return f"Non ho trovato policy specifiche relative a '{query}'. Prova a riformulare."
            
        print(f"[RAG] Trovato match (Score: {best_score:.2f}): {best_chunk[:50]}...")
        return f"Ecco cosa dice la policy: {best_chunk}"

    except Exception as e:
        return f"Errore nel sistema RAG: {str(e)}"