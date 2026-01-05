# Research: Stand Out Enhancements

**Feature**: 002-standout-enhancements
**Date**: 2026-01-04

## Research Questions

### 1. Matplotlib in Jupyter - Best Practices

**Question**: How should we render matplotlib charts inline in Jupyter notebooks?

**Decision**: Use `%matplotlib inline` magic command with standard pyplot API

**Rationale**:
- `%matplotlib inline` is the standard approach for Jupyter notebooks
- Charts render directly below code cells without extra configuration
- Works consistently across Jupyter Lab, Notebook, and VS Code
- No additional dependencies beyond matplotlib

**Alternatives Considered**:
- `%matplotlib widget` - More interactive but requires ipympl; adds complexity
- Plotly - Richer interactivity but larger dependency; overkill for simple bar charts
- Seaborn - Built on matplotlib; adds dependency for minimal benefit here

**Implementation Pattern**:
```python
%matplotlib inline
import matplotlib.pyplot as plt

# Simple bar chart pattern
fig, ax = plt.subplots(figsize=(10, 6))
ax.bar(x_labels, values)
ax.set_title("Chart Title")
ax.set_xlabel("X Label")
ax.set_ylabel("Y Label")
plt.tight_layout()
plt.show()
```

---

### 2. Game Data Expansion - What Games to Add

**Question**: Which 15+ additional games should we add to reach 30+ total?

**Decision**: Add games across diverse genres, eras, and developers to maximize RAG demonstration value

**Rationale**:
- Diversity improves semantic search quality by providing varied embedding vectors
- Including classic and modern games shows temporal range
- Multiple genres ensure `recommend_similar` has meaningful matches to find

**Selected Games to Add** (15 additional):

| # | Title | Developer | Genre | Era |
|---|-------|-----------|-------|-----|
| 16 | Halo: Combat Evolved | Bungie | FPS | 2000s |
| 17 | The Last of Us | Naughty Dog | Action-Adventure | 2010s |
| 18 | Hollow Knight | Team Cherry | Metroidvania | 2010s |
| 19 | Stardew Valley | ConcernedApe | Life Simulation | 2010s |
| 20 | Mass Effect 2 | BioWare | Action RPG | 2010s |
| 21 | Doom (2016) | id Software | FPS | 2010s |
| 22 | Persona 5 | Atlus | JRPG | 2010s |
| 23 | Bloodborne | FromSoftware | Action RPG | 2010s |
| 24 | Portal 2 | Valve | Puzzle | 2010s |
| 25 | Terraria | Re-Logic | Sandbox | 2010s |
| 26 | Final Fantasy VII | Square | JRPG | 1990s |
| 27 | Super Smash Bros. Ultimate | Bandai Namco/Nintendo | Fighting | 2010s |
| 28 | Celeste | Maddy Makes Games | Platformer | 2010s |
| 29 | Monster Hunter: World | Capcom | Action RPG | 2010s |
| 30 | Disco Elysium | ZA/UM | RPG | 2010s |

**Alternatives Considered**:
- Adding only AAA titles - Rejected; lacks indie diversity
- Adding only one genre - Rejected; limits recommendation tool effectiveness
- Using external API to fetch data - Rejected; adds complexity, KISS violation

---

### 3. Recommendation Algorithm - How to Match Games

**Question**: How should `recommend_similar(game_title)` find similar games?

**Decision**: Use ChromaDB metadata filtering combined with semantic search

**Rationale**:
- Leverages existing ChromaDB infrastructure (DRY principle)
- Metadata filters on `genre` and `developer` provide deterministic matches
- Semantic search on description provides "vibe" matches
- No new dependencies required

**Algorithm**:
1. Look up input game in ChromaDB by title (exact match on metadata)
2. Extract game's genre and developer
3. Query ChromaDB with:
   - `where={"genre": game_genre}` to find same-genre games
   - Exclude the input game from results
4. Return top 3 matches with similarity reasoning

**Implementation Pattern**:
```python
def recommend_similar(game_title: str, top_k: int = 3) -> dict:
    """Find games similar to the given title by genre and developer."""
    # Step 1: Find the source game
    source_results = collection.get(
        where={"title": game_title},
        include=["metadatas"]
    )

    if not source_results["metadatas"]:
        return {"error": f"Game '{game_title}' not found", "recommendations": []}

    source_meta = source_results["metadatas"][0]
    source_genre = source_meta["genre"]
    source_developer = source_meta["developer"]

    # Step 2: Find similar games by genre (excluding source)
    similar_results = collection.query(
        query_texts=[f"Games similar to {game_title} in the {source_genre} genre"],
        n_results=top_k + 1,  # +1 to account for excluding source
        where={"genre": source_genre}
    )

    # Step 3: Filter out source game and format results
    recommendations = []
    for meta, dist in zip(similar_results["metadatas"][0], similar_results["distances"][0]):
        if meta["title"] != game_title:
            recommendations.append({
                "title": meta["title"],
                "developer": meta["developer"],
                "genre": meta["genre"],
                "similarity_score": 1 - dist,
                "reason": f"Same genre ({source_genre})" +
                         (f" and same developer ({source_developer})" if meta["developer"] == source_developer else "")
            })

    return {
        "source_game": game_title,
        "source_genre": source_genre,
        "recommendations": recommendations[:top_k]
    }
```

**Alternatives Considered**:
- Pure embedding similarity - Rejected; less explainable to reviewers
- External recommendation API - Rejected; adds dependency and complexity
- Collaborative filtering - Rejected; requires user data we don't have

---

## Summary

| Research Area | Decision | Key Insight |
|--------------|----------|-------------|
| Matplotlib | `%matplotlib inline` + pyplot | Standard Jupyter pattern, no extra deps |
| Game Data | 15 diverse games across genres/eras | Improves RAG and recommendation quality |
| Recommendation | Metadata filter + semantic search | Reuses ChromaDB, explainable results |

All research resolved - ready for Phase 1 design.
