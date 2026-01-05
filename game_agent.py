"""
UdaPlay Game Agent Module

This module contains the AI agent that answers video game questions using
RAG (Retrieval Augmented Generation) with web search fallback.

Extracted from Udaplay_02_solution_project.ipynb for reuse in CLI and notebook.
"""

# Standard library
import os
import time
from enum import Enum
from typing import Optional, Literal

# Third-party
from dotenv import load_dotenv
from pydantic import BaseModel
import chromadb
from chromadb.utils import embedding_functions
from openai import OpenAI
from tavily import TavilyClient


# =============================================================================
# Configuration
# =============================================================================

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "games"


# =============================================================================
# State Machine
# =============================================================================

class AgentState(Enum):
    """States in the agent workflow."""
    RETRIEVE = "retrieve"       # Searching vector database
    EVALUATE = "evaluate"       # Assessing retrieval quality
    WEB_SEARCH = "web_search"   # Falling back to web search
    GENERATE = "generate"       # Generating final response
    DONE = "done"               # Workflow complete


# =============================================================================
# Pydantic Models
# =============================================================================

class WebSearchResultItem(BaseModel):
    """Single web search result."""
    title: str
    url: str
    content: str
    score: float = 0.0


class WebSearchResult(BaseModel):
    """Results from Tavily web search."""
    results: list[WebSearchResultItem]
    query: str
    error: Optional[str] = None

    def to_context(self) -> str:
        """Format results for LLM consumption."""
        if not self.results:
            return "No web results found."

        context = "Web Search Results:\n"
        for i, r in enumerate(self.results, 1):
            context += f"\n[{i}] {r.title}\n{r.content}\n"
        return context

    def get_citations(self) -> list[str]:
        """Extract citations in markdown format."""
        return [f"[{r.title}]({r.url})" for r in self.results]


class AgentResponse(BaseModel):
    """Structured response from the agent."""
    answer: str
    source: Literal["internal_knowledge", "web_search", "combined"]
    confidence: float
    citations: list[str]
    reasoning: str

    def format_output(self) -> str:
        """Format for display in notebook/CLI."""
        output = f"**Answer:** {self.answer}\n\n"
        output += f"**Source:** {self.source.replace('_', ' ').title()}\n"
        output += f"**Confidence:** {self.confidence:.0%}\n\n"

        if self.citations:
            output += "**Citations:**\n"
            for cite in self.citations:
                output += f"- {cite}\n"

        output += f"\n**Reasoning:** {self.reasoning}"
        return output


# =============================================================================
# Module Initialization
# =============================================================================

def _initialize_module():
    """Initialize module-level clients and collection."""
    load_dotenv()

    # Validate required API keys
    if not os.getenv('OPENAI_API_KEY'):
        raise EnvironmentError("OPENAI_API_KEY not found in .env file")
    if not os.getenv('TAVILY_API_KEY'):
        raise EnvironmentError("TAVILY_API_KEY not found in .env file")

    # Initialize ChromaDB
    chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)

    openai_ef = embedding_functions.OpenAIEmbeddingFunction(
        api_key=os.getenv("OPENAI_API_KEY"),
        model_name="text-embedding-3-small"
    )

    collection = chroma_client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=openai_ef
    )

    # Initialize API clients
    openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    return collection, openai_client, tavily_client


# Initialize on module import
collection, openai_client, tavily_client = _initialize_module()


# =============================================================================
# Tool Functions
# =============================================================================

def retrieve_game(query: str, top_k: int = 3) -> dict:
    """
    Search the vector database for game information.

    Args:
        query: Natural language search query
        top_k: Number of results to return (default 3)

    Returns:
        dict with keys: documents, metadatas, distances, ids
    """
    results = collection.query(
        query_texts=[query],
        n_results=top_k
    )

    return {
        "documents": results["documents"][0] if results["documents"] else [],
        "metadatas": results["metadatas"][0] if results["metadatas"] else [],
        "distances": results["distances"][0] if results["distances"] else [],
        "ids": results["ids"][0] if results["ids"] else []
    }


def evaluate_retrieval(retrieval_result: dict, query: str) -> dict:
    """
    Assess the quality of retrieved results.

    Args:
        retrieval_result: Output from retrieve_game
        query: Original user query for context

    Returns:
        dict with keys: confidence, should_fallback, top_score, reason
    """
    # Handle empty results
    if not retrieval_result.get("documents"):
        return {
            "confidence": 0.0,
            "should_fallback": True,
            "top_score": 0.0,
            "reason": "No documents retrieved from knowledge base"
        }

    distances = retrieval_result["distances"]

    # Convert distances to similarity scores (cosine distance to similarity)
    similarity_scores = [1 - d for d in distances]

    top_score = similarity_scores[0]
    avg_score = sum(similarity_scores) / len(similarity_scores)

    # Calculate gap between top result and second result
    gap = similarity_scores[0] - similarity_scores[1] if len(similarity_scores) > 1 else 0

    # Weighted confidence formula
    # - 50% from top match score
    # - 30% from average score
    # - 20% from score gap (how much better is top result)
    confidence = (0.5 * top_score) + (0.3 * avg_score) + (0.2 * min(gap / 0.3, 1.0))

    # Determine if we should fallback to web search
    should_fallback = confidence < 0.6

    if confidence >= 0.6:
        reason = f"High confidence match found (top similarity: {top_score:.2f})"
    else:
        reason = f"Low confidence - top similarity {top_score:.2f} below threshold, web search recommended"

    return {
        "confidence": round(confidence, 3),
        "should_fallback": should_fallback,
        "top_score": round(top_score, 3),
        "reason": reason
    }


def game_web_search(query: str, max_results: int = 5) -> dict:
    """
    Search the web for game information via Tavily.

    Args:
        query: Search query
        max_results: Maximum results to return (default 5)

    Returns:
        dict with keys: results, query, error
    """
    # Add gaming context to query
    enhanced_query = f"video game {query}"

    # Retry logic with exponential backoff
    max_retries = 3

    for attempt in range(max_retries):
        try:
            response = tavily_client.search(
                query=enhanced_query,
                max_results=max_results,
                search_depth="basic"
            )

            results = []
            for result in response.get("results", []):
                results.append({
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "content": result.get("content", ""),
                    "score": result.get("score", 0.0)
                })

            return {
                "results": results,
                "query": enhanced_query,
                "error": None
            }

        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff: 1, 2, 4 seconds
                time.sleep(wait_time)
            else:
                return {
                    "results": [],
                    "query": enhanced_query,
                    "error": f"Web search failed after {max_retries} attempts: {str(e)}"
                }


def recommend_similar(game_title: str, top_k: int = 3) -> dict:
    """
    Find games similar to the given title by genre and developer.

    This is a custom tool that extends the agent's capabilities beyond
    the three required tools. It uses ChromaDB metadata filtering to
    find games in the same genre.

    Args:
        game_title: Title of the game to find similar games for
        top_k: Number of recommendations to return (default 3)

    Returns:
        dict with keys: source_game, source_genre, recommendations, error
    """
    # Step 1: Find the source game by title
    all_games = collection.get(include=["metadatas"])

    source_meta = None
    for meta in all_games["metadatas"]:
        if meta.get("title", "").lower() == game_title.lower():
            source_meta = meta
            break

    # Handle game not found
    if source_meta is None:
        return {
            "source_game": game_title,
            "source_genre": None,
            "recommendations": [],
            "error": f"Game '{game_title}' not found in database"
        }

    source_genre = source_meta["genre"]
    source_developer = source_meta["developer"]

    # Step 2: Find similar games by genre using semantic search
    similar_results = collection.query(
        query_texts=[f"Games similar to {game_title} in the {source_genre} genre"],
        n_results=top_k + 1,  # +1 to account for excluding source
        where={"genre": source_genre}
    )

    # Step 3: Filter out source game and format results
    recommendations = []
    for meta, dist in zip(
        similar_results["metadatas"][0] if similar_results["metadatas"] else [],
        similar_results["distances"][0] if similar_results["distances"] else []
    ):
        if meta["title"].lower() != game_title.lower():
            similarity_score = 1 - dist

            # Build reason string
            reason = f"Same genre ({source_genre})"
            if meta["developer"] == source_developer:
                reason += f" and same developer ({source_developer})"

            recommendations.append({
                "title": meta["title"],
                "developer": meta["developer"],
                "genre": meta["genre"],
                "similarity_score": round(similarity_score, 3),
                "reason": reason
            })

    return {
        "source_game": game_title,
        "source_genre": source_genre,
        "recommendations": recommendations[:top_k],
        "error": None
    }


# =============================================================================
# GameAgent Class
# =============================================================================

class GameAgent:
    """
    AI agent that answers video game questions using RAG + web search fallback.

    The agent follows a state machine workflow:
    RETRIEVE -> EVALUATE -> (WEB_SEARCH if low confidence) -> GENERATE -> DONE
    """

    CONFIDENCE_THRESHOLD = 0.6

    SYSTEM_PROMPT = """You are a knowledgeable video game research assistant. Your role is to answer questions about video games using the information provided to you.

Guidelines:
- Provide accurate, concise answers based on the context given
- If the information comes from internal knowledge base, cite the game title
- If the information comes from web search, cite the source URLs
- For follow-up questions, use conversation context to understand what the user is asking about
- If you cannot find relevant information, say so clearly

Always be helpful and informative."""

    def __init__(self):
        """Initialize the agent with empty conversation history."""
        self.conversation_history: list[dict] = []
        self.reset_conversation()

    def reset_conversation(self):
        """Clear conversation history and start fresh."""
        self.conversation_history = [
            {"role": "system", "content": self.SYSTEM_PROMPT}
        ]

    def query(self, user_query: str) -> AgentResponse:
        """
        Process a user query through the agent workflow.

        Args:
            user_query: Natural language question about video games

        Returns:
            AgentResponse with answer, source, confidence, and citations
        """
        if not user_query.strip():
            return AgentResponse(
                answer="Please provide a question about video games.",
                source="internal_knowledge",
                confidence=0.0,
                citations=[],
                reasoning="Empty query received"
            )

        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_query
        })

        # Execute state machine
        state = AgentState.RETRIEVE
        retrieval_result = None
        evaluation_result = None
        web_search_result = None

        while state != AgentState.DONE:
            if state == AgentState.RETRIEVE:
                retrieval_result = retrieve_game(user_query, top_k=3)
                state = AgentState.EVALUATE

            elif state == AgentState.EVALUATE:
                evaluation_result = evaluate_retrieval(retrieval_result, user_query)

                if evaluation_result["should_fallback"]:
                    state = AgentState.WEB_SEARCH
                else:
                    state = AgentState.GENERATE

            elif state == AgentState.WEB_SEARCH:
                web_search_result = game_web_search(user_query, max_results=5)
                state = AgentState.GENERATE

            elif state == AgentState.GENERATE:
                response = self._generate_response(
                    user_query,
                    retrieval_result,
                    evaluation_result,
                    web_search_result
                )
                state = AgentState.DONE

        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response.answer
        })

        return response

    def _generate_response(
        self,
        query: str,
        retrieval_result: dict,
        evaluation_result: dict,
        web_search_result: Optional[dict]
    ) -> AgentResponse:
        """Generate the final response using OpenAI."""

        # Build context for the LLM
        context_parts = []
        citations = []
        source = "internal_knowledge"

        # Add internal knowledge context if available
        if retrieval_result and retrieval_result.get("documents"):
            context_parts.append("=== Internal Knowledge Base ===")
            for i, (doc, meta) in enumerate(zip(
                retrieval_result["documents"],
                retrieval_result["metadatas"]
            )):
                context_parts.append(f"\nGame {i+1}: {meta.get('title', 'Unknown')}")
                context_parts.append(f"Developer: {meta.get('developer', 'Unknown')}")
                context_parts.append(f"Publisher: {meta.get('publisher', 'Unknown')}")
                context_parts.append(f"Release Date: {meta.get('release_date', 'Unknown')}")
                context_parts.append(f"Platforms: {meta.get('platforms', 'Unknown')}")
                context_parts.append(f"Genre: {meta.get('genre', 'Unknown')}")
                context_parts.append(f"Description: {doc}")

                citations.append(f"Internal Knowledge: {meta.get('title', 'Unknown')}")

        # Add web search context if used
        if web_search_result and web_search_result.get("results"):
            source = "web_search" if evaluation_result["should_fallback"] else "combined"
            context_parts.append("\n=== Web Search Results ===")

            for result in web_search_result["results"][:3]:
                context_parts.append(f"\nSource: {result['title']}")
                context_parts.append(f"URL: {result['url']}")
                context_parts.append(f"Content: {result['content']}")

                citations.append(f"[{result['title']}]({result['url']})")

        context = "\n".join(context_parts)

        # Build messages for OpenAI
        messages = self.conversation_history.copy()
        messages.append({
            "role": "user",
            "content": f"""Based on the following context, please answer the question: "{query}"

{context}

Provide a clear, accurate answer based on the information above. If you're citing web sources, mention the source."""
        })

        # Generate response
        try:
            completion = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.3,
                max_tokens=500
            )
            answer = completion.choices[0].message.content
        except Exception as e:
            answer = f"Error generating response: {str(e)}"

        return AgentResponse(
            answer=answer,
            source=source,
            confidence=evaluation_result["confidence"],
            citations=citations[:5],  # Limit to 5 citations
            reasoning=evaluation_result["reason"]
        )
