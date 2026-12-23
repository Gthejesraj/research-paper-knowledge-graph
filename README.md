# Research Paper Knowledge Graph

A small personal holiday project exploring how public research metadata can be turned into a searchable graph of researchers, publications and collaborations.

I wanted to answer a simple question: instead of searching for individual papers, could I use the relationships between papers and authors to discover people working on related problems?

## What it does

- Collects research metadata from the arXiv API and saves timestamped JSON and CSV files.
- Builds a Neo4j graph connecting papers, authors and research categories.
- Derives collaboration relationships and counts shared publications.
- Generates SPECTER embeddings from paper titles and abstracts for semantic similarity search.
- Provides Python and Cypher queries for exploring researchers, collaborators, publication activity and related papers.

## End-to-end architecture

```mermaid
flowchart LR
    A[arXiv API] --> B[Python collector]
    B --> C[JSON and CSV]
    C --> D[Neo4j graph builder]
    D --> E[(Neo4j)]
    E --> F[Embedding pipeline]
    F --> E
    E --> G[Python and Cypher queries]
```

| Stage | Implementation |
| --- | --- |
| Ingestion | Category and date filters, configurable paper count, metadata extraction and request pacing |
| Storage | Timestamped raw JSON and CSV exports |
| Graph modeling | Paper, Author and Category nodes; uniqueness constraints and MERGE operations |
| Relationship enrichment | Coauthor edges weighted by the number of shared papers |
| Semantic enrichment | Batched title and abstract embeddings stored on paper nodes |
| Discovery | Keyword search, author profiles, collaboration queries, category counts and cosine similarity |

## Graph schema

```mermaid
flowchart LR
    A[Author] -->|AUTHORED| P[Paper]
    P -->|BELONGS_TO| C[Category]
    A ---|COAUTHORED_WITH| B[Author]
```

| Node | Key | Selected properties |
| --- | --- | --- |
| Paper | arxiv_id | title, abstract, publication date, PDF URL, embedding |
| Author | name | author name |
| Category | name | arXiv category |

The graph preserves the publication behind each authorship relationship. Coauthor relationships are derived from shared publications rather than inferred from semantic similarity. Uniqueness constraints and Cypher MERGE reduce duplicate nodes when records with the same keys are loaded again.

## Getting started

Requirements: Python 3.8 or later (use a version compatible with the dependencies), Docker with Compose, and internet access for arXiv and the embedding model.

```bash
git clone https://github.com/Gthejesraj/research-paper-knowledge-graph.git
cd research-paper-knowledge-graph
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configure Neo4j credentials in the local Compose configuration and a matching untracked .env file before starting. Replace the development password with your own. Use this database locally; do not expose its ports publicly.

Example .env configuration (replace the placeholder):

```dotenv
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-local-password
ARXIV_CATEGORY=cs.LG
START_YEAR=2022
BATCH_SIZE=32
```

```bash
docker compose up -d
python test_setup.py
python run_pipeline.py --mode full --max-papers 100
```

The full pipeline collects records, builds the graph, generates embeddings and prints example author and category statistics. Open Neo4j Browser at http://localhost:7474 to inspect the graph.

Each stage can also run separately:

```bash
python run_pipeline.py --mode collect --max-papers 100
python run_pipeline.py --mode graph --json-file path/to/collected.json
python run_pipeline.py --mode embeddings
```

Replace the example JSON path with the file printed by the collector. Start with a small dataset before increasing the paper count.

## Example discovery queries

Find the most active authors in a research category:

```cypher
MATCH (a:Author)-[:AUTHORED]->(p:Paper)-[:BELONGS_TO]->(c:Category {name: 'cs.LG'})
RETURN a.name AS researcher, count(DISTINCT p) AS papers
ORDER BY papers DESC
LIMIT 10;
```

Find collaboration relationships and their supporting publication counts:

```cypher
MATCH (a:Author)-[r:COAUTHORED_WITH]-(b:Author)
WHERE a.name < b.name
RETURN a.name AS researcher, b.name AS collaborator,
       r.num_papers AS shared_papers
ORDER BY shared_papers DESC
LIMIT 10;
```

Use the Python query interface:

```python
from src.queries import GraphQueries

queries = GraphQueries()
try:
    print(queries.search_papers_by_keyword("language models", limit=5))
    print(queries.get_most_prolific_authors(limit=10))
finally:
    queries.close()
```

## Repository layout

```text
src/
  data_collection.py  # arXiv ingestion and raw exports
  graph_builder.py    # graph schema and relationship creation
  embeddings.py       # semantic enrichment
  queries.py          # discovery and analytics queries
run_pipeline.py       # orchestration entry point
config.py             # environment-based configuration
docker-compose.yml    # local Neo4j environment
test_setup.py         # dependency, configuration and connectivity checks
test_queries.py       # query examples/checks
notebooks/           # exploration
```

## Current scope and limitations

This is a personal prototype, not a production research intelligence or CRM platform. Author identity is currently keyed by name, so name collisions and spelling variants can lead to incorrect merges or splits. Paper IDs are used as returned by the source; version normalization is not implemented. The collector is manually invoked rather than scheduled, and the source date window has a fixed upper bound in the current code. Semantic similarity queries currently calculate cosine similarity over stored embeddings; the code also attempts to create a vector index where supported. No production throughput or retrieval accuracy benchmark is claimed.

If I extend this project, the next steps would be stable researcher identifiers (such as ORCID), institution and lab affiliations, source-level provenance, incremental refreshes, graph coverage checks, and a small exploration interface.

## Stack

Python · arXiv API · pandas · Neo4j · Cypher · Sentence Transformers / SPECTER · Docker

Built by [Thejes Raj Gangadhar](https://github.com/Gthejesraj).
