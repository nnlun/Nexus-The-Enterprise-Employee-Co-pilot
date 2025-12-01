from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

def enable_cors(app: FastAPI):
    """
    Enables Cross-Origin Resource Sharing (CORS) to allow the 
    React Frontend to communicate with this agent.
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allows all origins (for development)
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    return app