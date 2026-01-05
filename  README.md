# Research Paper Knowledge Graph

A knowledge graph system for research papers that combines Neo4j graph database with semantic embeddings for intelligent paper discovery and recommendation.

## 🎯 Project Overview

This project builds a knowledge graph from ArXiv papers that captures:

- Papers and their metadata (title, abstract, authors, categories)
- Author relationships and collaborations
- Paper categories and topics
- Semantic embeddings for similarity search

## 🏗️ Architecture

```
ArXiv API → Data Collection → Neo4j Graph → Embeddings → Query Interface
```

**Key Components:**

- **Data Collection**: Fetch papers from ArXiv API
- **Graph Builder**: Construct knowledge graph in Neo4j
- **Embeddings**: Generate semantic embeddings using SciBERT/SPECTER
- **Queries**: Pre-built queries for common use cases

## 📁 Project Structure

```
research-paper-kg/
├── src/
│   ├── data_collection.py    # ArXiv data scraping
│   ├── graph_builder.py       # Neo4j graph construction
│   ├── embeddings.py          # Semantic embeddings
│   └── queries.py             # Graph query utilities
├── data/
│   ├── raw/                   # Raw ArXiv data
│   └── processed/             # Processed data
├── notebooks/                 # Jupyter notebooks for exploration
├── config.py                  # Configuration management
├── run_pipeline.py            # Main pipeline script
├── requirements.txt           # Python dependencies
└── README.md
```

## 🚀 Setup Instructions

### 1. Prerequisites

- Python 3.8+
- Docker (for Neo4j)
- VS Code (recommended)

### 2. Clone and Setup

```bash
# Navigate to project directory
cd research-paper-kg

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup Neo4j with Docker

```bash
# Pull Neo4j image
docker pull neo4j:latest

# Run Neo4j using docker-compose
docker-compose up -d

# Verify Neo4j is running
docker ps
```

Access Neo4j Browser at: http://localhost:7474

- Username: `neo4j`
- Password: `password123`

### 4. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings
# (Already configured for local Neo4j by default)
```

### 5. VS Code Setup

**Recommended Extensions:**

- Python (Microsoft)
- Pylance
- Black Formatter
- Jupyter

**Open in VS Code:**

```bash
code .
```

VS Code will automatically:

- Use the virtual environment
- Enable Python linting with flake8
- Format code with Black on save
- Configure Jupyter notebooks

## 📊 Usage

### Quick Start - Run Full Pipeline

```bash
# Run complete pipeline (collect + build graph + embeddings)
python run_pipeline.py --mode full --max-papers 1000
```

### Step-by-Step Execution

**1. Collect Data from ArXiv**

```bash
# Collect 2000 papers
python run_pipeline.py --mode collect --max-papers 2000

# Or run directly
python src/data_collection.py
```

**2. Build Knowledge Graph**

```bash
# Build graph from collected data
python run_pipeline.py --mode graph --json-file data/raw/arxiv_papers_cs.LG_TIMESTAMP.json

# To clear existing data first
python run_pipeline.py --mode graph --json-file data/raw/arxiv_papers_cs.LG_TIMESTAMP.json --clear-db

# Or run directly
python src/graph_builder.py data/raw/arxiv_papers_cs.LG_TIMESTAMP.json
```

**3. Generate Embeddings**

```bash
# Generate and store embeddings
python run_pipeline.py --mode embeddings

# Or run directly
python src/embeddings.py
```

**4. Query the Graph**

```bash
# Run example queries
python src/queries.py
```

### Using in Python

```python
from src.data_collection import ArXivCollector
from src.graph_builder import GraphBuilder
from src.embeddings import PaperEmbeddings
from src.queries import GraphQueries

# Collect papers
collector = ArXivCollector(max_papers=1000)
papers = collector.fetch_papers()
json_file = collector.save_to_json()

# Build graph
builder = GraphBuilder()
builder.build_graph(json_file)
builder.close()

# Generate embeddings
embedder = PaperEmbeddings()
embedder.run_pipeline()
embedder.close()

# Query the graph
queries = GraphQueries()

# Search papers
results = queries.search_papers_by_keyword("transformer", limit=10)

# Find similar papers
similar = queries.find_similar_papers("2106.09685", top_k=5)

# Get author's papers
author_papers = queries.get_author_papers("Yoshua Bengio")

queries.close()
```

## 🔍 Example Queries

### In Neo4j Browser

```cypher
// Find most prolific authors
MATCH (a:Author)-[:AUTHORED]->(p:Paper)
RETURN a.name, COUNT(p) as num_papers
ORDER BY num_papers DESC
LIMIT 10

// Find collaboration networks
MATCH (a1:Author)-[:COAUTHORED_WITH*1..2]-(a2:Author)
WHERE a1.name = "Geoffrey Hinton"
RETURN DISTINCT a2.name, COUNT(*) as connection_strength
ORDER BY connection_strength DESC

// Papers by category
MATCH (p:Paper)-[:BELONGS_TO]->(c:Category)
RETURN c.name, COUNT(p) as num_papers
ORDER BY num_papers DESC

// Find similar papers using embeddings
MATCH (p1:Paper {arxiv_id: "2106.09685"})
MATCH (p2:Paper)
WHERE p1 <> p2 AND p2.embedding IS NOT NULL
WITH p1, p2,
     gds.similarity.cosine(p1.embedding, p2.embedding) as similarity
ORDER BY similarity DESC
LIMIT 10
RETURN p2.title, similarity
```

### Using Python Queries

```python
from src.queries import GraphQueries

queries = GraphQueries()

# Search by keyword
papers = queries.search_papers_by_keyword("attention mechanism", limit=5)

# Most prolific authors
top_authors = queries.get_most_prolific_authors(limit=10)

# Author's collaboration network
network = queries.get_author_network("Yann LeCun", depth=2)

# Find similar papers
similar = queries.find_similar_papers("2106.09685", top_k=5)

# Trending categories
trends = queries.get_trending_categories(limit=10)

queries.close()
```

## 🐛 Debugging in VS Code

1. Set breakpoints in your code
2. Press `F5` or go to Run > Start Debugging
3. Select one of the pre-configured launch configurations:
   - **Python: Run Pipeline (Full)** - Run complete pipeline
   - **Python: Collect Data Only** - Just collect data
   - **Python: Current File** - Debug current file
   - **Python: Test Queries** - Test query functions

## 📈 Next Steps / Extensions

**Phase 1 (Current):**

- ✅ Data collection from ArXiv
- ✅ Basic graph construction
- ✅ Semantic embeddings
- ✅ Query utilities

**Phase 2 (Upcoming):**

- [ ] Citation network (extract references from PDFs)
- [ ] Topic modeling with BERTopic
- [ ] Advanced recommendation algorithms
- [ ] Web interface for exploration

**Phase 3 (Research):**

- [ ] Hybrid retrieval combining graph + embeddings
- [ ] Explainable recommendations
- [ ] Temporal analysis of research trends
- [ ] Cross-domain knowledge discovery

## 🛠️ Troubleshooting

**Neo4j connection issues:**

```bash
# Check if Neo4j is running
docker ps

# View Neo4j logs
docker logs research-graph

# Restart Neo4j
docker restart research-graph
```

**Python import errors:**

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Reinstall dependencies
pip install -r requirements.txt
```

**Memory issues with embeddings:**

- Reduce batch size in config.py: `BATCH_SIZE=16`
- Process embeddings in smaller batches
- Use CPU instead of GPU for smaller datasets

## 📚 Resources

- [Neo4j Documentation](https://neo4j.com/docs/)
- [ArXiv API](https://arxiv.org/help/api)
- [Sentence Transformers](https://www.sbert.net/)
- [SPECTER Model](https://github.com/allenai/specter)

## 📄 License

MIT License - feel free to use for research and learning!

## 🤝 Contributing

This is an academic project, but suggestions and improvements are welcome!

---

Built with ❤️ for research paper discovery
