"""
Main pipeline script to build the complete knowledge graph
"""
import sys
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.data_collection import ArXivCollector
from src.graph_builder import GraphBuilder
from src.embeddings import PaperEmbeddings
from src.queries import GraphQueries


def run_full_pipeline(max_papers=2000, clear_db=False):
    """Run the complete pipeline from data collection to embeddings"""
    
    print("=" * 60)
    print("Research Paper Knowledge Graph - Full Pipeline")
    print("=" * 60)
    
    # Step 1: Collect data from ArXiv
    print("\n[Step 1/4] Collecting papers from ArXiv...")
    collector = ArXivCollector(max_papers=max_papers)
    papers = collector.fetch_papers()
    json_file = collector.save_to_json()
    collector.save_to_csv()
    
    # Step 2: Build the graph
    print("\n[Step 2/4] Building Neo4j knowledge graph...")
    builder = GraphBuilder()
    try:
        builder.build_graph(json_file, clear_first=clear_db)
    finally:
        builder.close()
    
    # Step 3: Generate embeddings
    print("\n[Step 3/4] Generating paper embeddings...")
    embedder = PaperEmbeddings()
    try:
        embedder.run_pipeline()
    finally:
        embedder.close()
    
    # Step 4: Run example queries
    print("\n[Step 4/4] Running example queries...")
    queries = GraphQueries()
    try:
        print("\nTop 10 Most Prolific Authors:")
        authors = queries.get_most_prolific_authors(limit=10)
        for i, author in enumerate(authors, 1):
            print(f"  {i}. {author['author']}: {author['num_papers']} papers")
        
        print("\nTop Categories:")
        categories = queries.get_trending_categories(limit=5)
        for cat in categories:
            print(f"  - {cat['category']}: {cat['num_papers']} papers")
    finally:
        queries.close()
    
    print("\n" + "=" * 60)
    print("Pipeline Complete! 🎉")
    print("=" * 60)
    print("\nYou can now:")
    print("  1. Open Neo4j Browser: http://localhost:7474")
    print("  2. Run queries using src/queries.py")
    print("  3. Explore notebooks/ for analysis")


def run_collection_only(max_papers=2000):
    """Run only data collection"""
    print("Running data collection only...")
    collector = ArXivCollector(max_papers=max_papers)
    papers = collector.fetch_papers()
    json_file = collector.save_to_json()
    collector.save_to_csv()
    print(f"\nData saved to: {json_file}")


def run_graph_only(json_file, clear_db=False):
    """Run only graph building"""
    print("Running graph building only...")
    builder = GraphBuilder()
    try:
        builder.build_graph(json_file, clear_first=clear_db)
    finally:
        builder.close()


def run_embeddings_only():
    """Run only embeddings generation"""
    print("Running embeddings generation only...")
    embedder = PaperEmbeddings()
    try:
        embedder.run_pipeline()
    finally:
        embedder.close()


def main():
    parser = argparse.ArgumentParser(description='Research Paper Knowledge Graph Pipeline')
    parser.add_argument('--mode', type=str, default='full',
                       choices=['full', 'collect', 'graph', 'embeddings'],
                       help='Pipeline mode to run')
    parser.add_argument('--max-papers', type=int, default=2000,
                       help='Maximum number of papers to collect')
    parser.add_argument('--json-file', type=str,
                       help='JSON file to use for graph building (required for graph mode)')
    parser.add_argument('--clear-db', action='store_true',
                       help='Clear database before building graph')
    
    args = parser.parse_args()
    
    if args.mode == 'full':
        run_full_pipeline(max_papers=args.max_papers, clear_db=args.clear_db)
    elif args.mode == 'collect':
        run_collection_only(max_papers=args.max_papers)
    elif args.mode == 'graph':
        if not args.json_file:
            print("Error: --json-file required for graph mode")
            sys.exit(1)
        run_graph_only(args.json_file, clear_db=args.clear_db)
    elif args.mode == 'embeddings':
        run_embeddings_only()


if __name__ == "__main__":
    main()
