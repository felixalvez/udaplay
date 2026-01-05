# Quickstart: Stand Out Enhancements

**Feature**: 002-standout-enhancements
**Date**: 2026-01-04

## Prerequisites

Before implementing the stand-out enhancements, ensure:

- [ ] Python 3.x installed
- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file configured with `OPENAI_API_KEY` and `TAVILY_API_KEY`
- [ ] Notebook 1 has been run at least once (ChromaDB populated)

## Implementation Order

Execute enhancements in this sequence for optimal workflow:

```text
1. README.md          ──▶ Can be done first (no code dependencies)
2. games.json         ──▶ Data expansion
3. Run Notebook 1     ──▶ Repopulate ChromaDB with new games
4. recommend_similar  ──▶ Add to Notebook 2 (requires updated ChromaDB)
5. Visualization      ──▶ Add to Notebook 2 (requires demo queries to run)
```

## Step-by-Step Guide

### Step 1: Create README.md

Create `README.md` in the repository root with these sections:

1. **Title & Description** - UdaPlay project overview
2. **Quick Start** - Setup instructions (env vars, dependencies)
3. **Running the Notebooks** - How to execute Notebook 1 then Notebook 2
4. **Rubric Alignment** - Checklist mapping deliverables to requirements
5. **Stand Out Enhancements** - List of implemented extras

### Step 2: Expand games.json

Add 15+ new games to `data/games.json`:

```bash
# Verify current count
python -c "import json; print(len(json.load(open('data/games.json'))))"
# Should show: 15

# After expansion, should show: 30+
```

Each game must follow the schema:
```json
{
  "id": "16",
  "title": "Game Title",
  "developer": "Studio Name",
  "publisher": "Publisher Name",
  "release_date": "YYYY-MM-DD",
  "platforms": ["Platform1", "Platform2"],
  "genre": "Genre",
  "description": "Game description for embedding..."
}
```

### Step 3: Re-run Notebook 1

After expanding games.json:

1. Open `Udaplay_01_solution_project.ipynb`
2. Run all cells (Kernel → Restart & Run All)
3. Verify output shows `✓ Added 30 games to vector database`

### Step 4: Add recommend_similar Tool

In `Udaplay_02_solution_project.ipynb`, add after existing tools:

```python
def recommend_similar(game_title: str, top_k: int = 3) -> dict:
    """Find games similar to the given title by genre and developer."""
    # Implementation from research.md
    ...
```

Add demo query:
```python
# Demo: Recommendation Tool
print("Demo: Finding games similar to 'Elden Ring'")
result = recommend_similar("Elden Ring")
for rec in result["recommendations"]:
    print(f"  - {rec['title']} ({rec['reason']})")
```

### Step 5: Add Visualization Section

Add at the end of Notebook 2:

```python
# Visualization imports
%matplotlib inline
import matplotlib.pyplot as plt

# Collect metrics during demos (add to each demo)
query_metrics = []  # Populate during demo queries

# Chart 1: Confidence Scores
fig, ax = plt.subplots(figsize=(10, 6))
queries = [m.query[:30] + "..." for m in query_metrics]
confidences = [m.confidence for m in query_metrics]
ax.barh(queries, confidences, color='steelblue')
ax.set_xlabel('Confidence Score')
ax.set_title('Query Confidence Distribution')
plt.tight_layout()
plt.show()

# Chart 2: Source Distribution
sources = [m.source for m in query_metrics]
source_counts = {"RAG": sources.count("RAG"), "Web": sources.count("Web")}
fig, ax = plt.subplots(figsize=(6, 6))
ax.pie(source_counts.values(), labels=source_counts.keys(), autopct='%1.0f%%')
ax.set_title('Query Source Distribution')
plt.show()
```

## Verification Checklist

After implementation, verify:

- [ ] `README.md` exists and is readable
- [ ] `games.json` contains 30+ games
- [ ] Notebook 1 runs without errors
- [ ] Notebook 2 runs without errors
- [ ] `recommend_similar()` returns valid results
- [ ] Visualization charts render inline
- [ ] All demo queries produce expected output

## Troubleshooting

| Issue | Solution |
|-------|----------|
| ChromaDB empty after expansion | Delete `chroma_db/` folder and re-run Notebook 1 |
| Matplotlib not rendering | Add `%matplotlib inline` at start of visualization section |
| recommend_similar returns empty | Check game title spelling matches exactly |
| ModuleNotFoundError: matplotlib | Run `pip install matplotlib` |
