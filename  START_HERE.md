# 🚀 Getting Started - Your Research Paper Knowledge Graph Project

## What You Have

A complete, production-ready project for building a research paper knowledge graph! This includes:

- ✅ All Python code organized and documented
- ✅ VS Code configuration for best development experience
- ✅ Docker setup for Neo4j database
- ✅ Complete documentation and guides
- ✅ Example Jupyter notebook
- ✅ Automated setup scripts

## Quick Start (5 minutes)

### Step 1: Prerequisites

**Install these if you don't have them:**

1. **Python 3.8+** - [Download here](https://www.python.org/downloads/)
2. **Docker Desktop** - [Download here](https://www.docker.com/products/docker-desktop/)
3. **VS Code** (recommended) - [Download here](https://code.visualstudio.com/)

### Step 2: Navigate to Project

```bash
# Navigate into the project folder
cd research-paper-kg

# Open in VS Code (recommended)
code .
```

### Step 3: Automated Setup

**Option A: Using the setup script (macOS/Linux)**

```bash
chmod +x setup.sh
./setup.sh
```

**Option B: Manual setup (all platforms)**

```bash
# 1. Create virtual environment
python3 -m venv venv

# 2. Activate it
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment
cp .env.example .env

# 5. Start Neo4j
docker-compose up -d
```

### Step 4: Run Your First Pipeline

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run with 100 papers for a quick test
python run_pipeline.py --mode full --max-papers 100
```

This will take 5-10 minutes and will:

1. Download 100 Machine Learning papers from ArXiv
2. Build a knowledge graph in Neo4j
3. Generate semantic embeddings
4. Show you example queries

### Step 5: Verify Everything Works

```bash
# Test the setup
python test_setup.py

# Access Neo4j Browser
# Open: http://localhost:7474
# Username: neo4j
# Password: password123
```

## VS Code Setup (Recommended)

### 1. Open the project in VS Code

```bash
code .
```

### 2. Install Recommended Extensions

VS Code will prompt you to install recommended extensions. Click "Install All".

The project is pre-configured with:

- ✅ Python linting with flake8
- ✅ Code formatting with Black (runs on save)
- ✅ Jupyter notebook support
- ✅ Debugging configurations (press F5)

### 3. Select Python Interpreter

1. Press `Cmd+Shift+P` (Mac) or `Ctrl+Shift+P` (Windows)
2. Type "Python: Select Interpreter"
3. Choose the one from `./venv/bin/python`

## Project Structure Overview

```
research-paper-kg/
├── src/                    # Core code
│   ├── data_collection.py  # Fetch papers from ArXiv
│   ├── graph_builder.py    # Build Neo4j graph
│   ├── embeddings.py       # Generate embeddings
│   └── queries.py          # Query the graph
│
├── notebooks/              # Jupyter notebooks
│   └── 01_exploration.ipynb
│
├── run_pipeline.py         # Main script to run everything
├── test_setup.py           # Verify setup
└── Documentation
    ├── README.md           # Full documentation
    ├── QUICKSTART.md       # Quick reference
    └── PROJECT_SUMMARY.md  # Project overview
```

## What to Do Next

### 1. Start Small

```bash
# Test with 100 papers first
python run_pipeline.py --mode full --max-papers 100
```

### 2. Explore with Jupyter

```bash
jupyter notebook notebooks/01_exploration.ipynb
```

### 3. Scale Up

```bash
# Run with more papers when ready
python run_pipeline.py --mode full --max-papers 2000
```

### 4. Query the Graph

```python
from src.queries import GraphQueries

queries = GraphQueries()
results = queries.search_papers_by_keyword("transformer", limit=10)
queries.close()
```

## Common Commands Reference

```bash
# Activate environment
source venv/bin/activate  # or venv\Scripts\activate

# Start Neo4j
docker-compose up -d

# Stop Neo4j
docker-compose down

# Run full pipeline
python run_pipeline.py --mode full --max-papers 1000

# Run queries
python src/queries.py

# Test setup
python test_setup.py

# Open Jupyter
jupyter notebook
```

## Troubleshooting

### "Command not found: docker"

- Install Docker Desktop from https://docker.com
- Make sure it's running before starting Neo4j

### "Cannot connect to Neo4j"

```bash
# Wait 30 seconds for Neo4j to start
# Or restart it:
docker-compose down
docker-compose up -d
```

### "Module not found"

```bash
# Make sure virtual environment is activated
source venv/bin/activate
# Reinstall dependencies
pip install -r requirements.txt
```

### "Permission denied: setup.sh"

```bash
chmod +x setup.sh
./setup.sh
```

## Documentation Quick Links

- **Quick Start**: Open `QUICKSTART.md`
- **Full Guide**: Open `README.md`
- **Project Overview**: Open `PROJECT_SUMMARY.md`

## VS Code Debugging

Press `F5` in VS Code and choose:

- **Run Pipeline (Full)** - Run complete pipeline
- **Collect Data Only** - Just fetch papers
- **Current File** - Debug current file

## Next Steps for Your Research

Check `PROJECT_SUMMARY.md` for:

- Research directions for publication
- Future enhancement ideas
- PhD application tips
- Portfolio recommendations

## Need Help?

1. Check `README.md` for detailed documentation
2. Look at `QUICKSTART.md` for quick commands
3. Read `PROJECT_SUMMARY.md` for project overview
4. Review the code - it's well documented!

---

**Happy researching! 🎓🚀**

If you have questions, all the documentation is in the project folder.
The code is clean, commented, and ready to extend!
