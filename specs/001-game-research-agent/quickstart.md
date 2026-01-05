# Quickstart: Game Research Agent

**Feature**: 001-game-research-agent
**Date**: 2026-01-04

## Prerequisites

1. Python 3.x installed
2. API keys for OpenAI and Tavily
3. Game data JSON files (provided in workspace)

---

## Setup (5 minutes)

### 1. Create Environment File

Create `.env` in the project root:

```bash
OPENAI_API_KEY=sk-your-openai-key-here
TAVILY_API_KEY=tvly-your-tavily-key-here
```

### 2. Install Dependencies

```bash
pip install chromadb>=1.0.4 openai>=1.73.0 pydantic>=2.11.3 python-dotenv>=1.1.0 tavily-python>=0.5.4
```

### 3. Verify Setup

```python
from dotenv import load_dotenv
import os

load_dotenv()
assert os.getenv('OPENAI_API_KEY'), "Missing OPENAI_API_KEY"
assert os.getenv('TAVILY_API_KEY'), "Missing TAVILY_API_KEY"
print("Environment configured!")
```

---

## Part 1: RAG Pipeline (Notebook 1)

### Step 1: Load Game Data

```python
import json

# Load game data from JSON
with open('data/games.json', 'r') as f:
    games_data = json.load(f)

print(f"Loaded {len(games_data)} games")
```

### Step 2: Initialize ChromaDB

```python
import chromadb
from chromadb.utils import embedding_functions

client = chromadb.PersistentClient(path="./chroma_db")
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=os.getenv("OPENAI_API_KEY"),
    model_name="text-embedding-3-small"
)
collection = client.get_or_create_collection(
    name="games",
    embedding_function=openai_ef,
    metadata={"hnsw:space": "cosine"}
)
```

### Step 3: Process and Embed Games

```python
# Prepare documents and metadata
documents = []
metadatas = []
ids = []

for game in games_data:
    # Combine fields for embedding
    doc = f"{game['title']}. {game.get('description', '')}. Genre: {game.get('genre', '')}."
    documents.append(doc)

    # Store structured data as metadata
    metadatas.append({
        "title": game["title"],
        "developer": game.get("developer", "Unknown"),
        "publisher": game.get("publisher", "Unknown"),
        "release_date": game.get("release_date", "Unknown"),
        "platforms": ", ".join(game.get("platforms", [])),
        "genre": game.get("genre", "Unknown")
    })

    ids.append(f"game_{game.get('id', len(ids))}")

# Add to collection
collection.add(documents=documents, metadatas=metadatas, ids=ids)
print(f"Added {len(documents)} games to vector database")
```

### Step 4: Test Semantic Search

```python
results = collection.query(
    query_texts=["Who developed FIFA 21?"],
    n_results=3
)

print("Top result:", results["metadatas"][0][0])
```

---

## Part 2: Agent Implementation (Notebook 2)

### Step 1: Define Tools

```python
from tavily import TavilyClient

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def retrieve_game(query: str, top_k: int = 3) -> dict:
    """Search the vector database."""
    return collection.query(query_texts=[query], n_results=top_k)

def evaluate_retrieval(result: dict, query: str) -> dict:
    """Assess retrieval confidence."""
    if not result["documents"] or not result["documents"][0]:
        return {"confidence": 0.0, "should_fallback": True, "reason": "No results"}

    distances = result["distances"][0]
    top_score = 1 - distances[0]  # Convert distance to similarity

    return {
        "confidence": top_score,
        "should_fallback": top_score < 0.6,
        "top_score": top_score,
        "reason": "High confidence" if top_score >= 0.6 else "Low confidence"
    }

def game_web_search(query: str, max_results: int = 5) -> dict:
    """Search web via Tavily."""
    try:
        return tavily.search(query=f"video game {query}", max_results=max_results)
    except Exception as e:
        return {"results": [], "error": str(e)}
```

### Step 2: Create State Machine

```python
from enum import Enum

class AgentState(Enum):
    RETRIEVE = "retrieve"
    EVALUATE = "evaluate"
    WEB_SEARCH = "web_search"
    GENERATE = "generate"
    DONE = "done"
```

### Step 3: Build Agent Class

```python
from openai import OpenAI

client = OpenAI()

class GameAgent:
    def __init__(self):
        self.messages = [{"role": "system", "content": "You are a video game research assistant."}]
        self.state = AgentState.RETRIEVE

    def query(self, question: str) -> str:
        self.messages.append({"role": "user", "content": question})

        # State machine loop
        context = {"question": question}

        while self.state != AgentState.DONE:
            if self.state == AgentState.RETRIEVE:
                context["retrieval"] = retrieve_game(question)
                self.state = AgentState.EVALUATE

            elif self.state == AgentState.EVALUATE:
                context["evaluation"] = evaluate_retrieval(context["retrieval"], question)
                if context["evaluation"]["should_fallback"]:
                    self.state = AgentState.WEB_SEARCH
                else:
                    self.state = AgentState.GENERATE

            elif self.state == AgentState.WEB_SEARCH:
                context["web_results"] = game_web_search(question)
                self.state = AgentState.GENERATE

            elif self.state == AgentState.GENERATE:
                response = self._generate_response(context)
                self.messages.append({"role": "assistant", "content": response})
                self.state = AgentState.DONE

        # Reset for next query
        self.state = AgentState.RETRIEVE
        return response

    def _generate_response(self, context: dict) -> str:
        # Build prompt with context
        # ... (implementation details)
        pass
```

### Step 4: Run Example Queries

```python
agent = GameAgent()

# Test internal knowledge
print(agent.query("Who developed FIFA 21?"))

# Test web fallback
print(agent.query("What is Rockstar Games working on right now?"))

# Test multi-turn
print(agent.query("When was it released?"))
```

---

## Verification Checklist

- [ ] `.env` file created with both API keys
- [ ] Dependencies installed
- [ ] ChromaDB collection populated with game data
- [ ] Semantic search returns relevant results
- [ ] Agent answers from internal knowledge with citations
- [ ] Agent falls back to web search when needed
- [ ] Multi-turn conversation maintains context
- [ ] Notebooks run top-to-bottom without errors

---

## Common Issues

| Issue | Solution |
|-------|----------|
| "OPENAI_API_KEY not set" | Check `.env` file and `load_dotenv()` call |
| ChromaDB empty results | Verify data was added to collection |
| Tavily timeout | Check API key; try again with retry logic |
| Low confidence on all queries | Adjust threshold or check embedding quality |
