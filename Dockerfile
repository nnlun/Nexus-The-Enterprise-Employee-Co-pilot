# nexus-copilot/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml .
RUN pip install .

# Copy the entire source code
COPY src/ ./src/

# Define the agent module to run (passed at build time)
ARG AGENT_MODULE
ENV AGENT_MODULE=${AGENT_MODULE}

# Expose port
EXPOSE 8080

# Run the agent using uvicorn
# We assume each agent folder has a main.py with an 'app' object
CMD sh -c "uvicorn src.${AGENT_MODULE}.main:app --host 0.0.0.0 --port 8080"