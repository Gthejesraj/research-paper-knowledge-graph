"""
Graph builder module for creating Neo4j knowledge graph
"""
from neo4j import GraphDatabase
import json
from pathlib import Path
from tqdm import tqdm

from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, RAW_DATA_DIR


class GraphBuilder:
    """Builds knowledge graph in Neo4j from paper data"""

    def __init__(self, uri=NEO4J_URI, user=NEO4J_USER, password=NEO4J_PASSWORD):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        print(f"Connected to Neo4j at {uri}")

    def close(self):
        """Close database connection"""
        self.driver.close()

    def clear_database(self):
        """Clear all nodes and relationships (use with caution!)"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        print("Database cleared")

    def create_constraints(self):
        """Create uniqueness constraints and indexes"""
        constraints = [
            "CREATE CONSTRAINT paper_id IF NOT EXISTS FOR (p:Paper) REQUIRE p.arxiv_id IS UNIQUE",
            "CREATE CONSTRAINT author_name IF NOT EXISTS FOR (a:Author) REQUIRE a.name IS UNIQUE",
            "CREATE CONSTRAINT category_name IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE",
        ]

        with self.driver.session() as session:
            for constraint in constraints:
                try:
                    session.run(constraint)
                    print(
                        f"Created constraint: {constraint.split('FOR')[1].split('REQUIRE')[0].strip()}")
                except Exception as e:
                    print(f"Constraint may already exist: {e}")

    def load_papers_from_json(self, json_file):
        """Load papers from JSON file"""
        filepath = Path(json_file)
        if not filepath.exists():
            # Try in RAW_DATA_DIR
            filepath = RAW_DATA_DIR / json_file

        with open(filepath, 'r', encoding='utf-8') as f:
            papers = json.load(f)

        print(f"Loaded {len(papers)} papers from {filepath}")
        return papers

    def create_paper_nodes(self, papers):
        """Create Paper nodes in Neo4j"""
        with self.driver.session() as session:
            for paper in tqdm(papers, desc="Creating Paper nodes"):
                query = """
                MERGE (p:Paper {arxiv_id: $arxiv_id})
                SET p.title = $title,
                    p.abstract = $abstract,
                    p.published_date = $published_date,
                    p.updated_date = $updated_date,
                    p.pdf_url = $pdf_url,
                    p.primary_category = $primary_category,
                    p.comment = $comment,
                    p.journal_ref = $journal_ref
                """
                session.run(query,
                            arxiv_id=paper['arxiv_id'],
                            title=paper['title'],
                            abstract=paper['abstract'],
                            published_date=paper['published_date'],
                            updated_date=paper['updated_date'],
                            pdf_url=paper['pdf_url'],
                            primary_category=paper['primary_category'],
                            comment=paper.get('comment', ''),
                            journal_ref=paper.get('journal_ref', ''))

        print(f"Created {len(papers)} Paper nodes")

    def create_author_nodes_and_relationships(self, papers):
        """Create Author nodes and AUTHORED relationships"""
        with self.driver.session() as session:
            for paper in tqdm(papers, desc="Creating Author nodes and relationships"):
                for author_name in paper['authors']:
                    query = """
                    MERGE (a:Author {name: $author_name})
                    WITH a
                    MATCH (p:Paper {arxiv_id: $arxiv_id})
                    MERGE (a)-[:AUTHORED]->(p)
                    """
                    session.run(query,
                                author_name=author_name,
                                arxiv_id=paper['arxiv_id'])

        print("Created Author nodes and AUTHORED relationships")

    def create_category_nodes_and_relationships(self, papers):
        """Create Category nodes and BELONGS_TO relationships"""
        with self.driver.session() as session:
            for paper in tqdm(papers, desc="Creating Category nodes and relationships"):
                for category in paper['categories']:
                    query = """
                    MERGE (c:Category {name: $category})
                    WITH c
                    MATCH (p:Paper {arxiv_id: $arxiv_id})
                    MERGE (p)-[:BELONGS_TO]->(c)
                    """
                    session.run(query,
                                category=category,
                                arxiv_id=paper['arxiv_id'])

        print("Created Category nodes and BELONGS_TO relationships")

    def create_coauthor_relationships(self):
        """Create COAUTHORED_WITH relationships between authors"""
        query = """
        MATCH (a1:Author)-[:AUTHORED]->(p:Paper)<-[:AUTHORED]-(a2:Author)
        WHERE a1.name < a2.name
        WITH a1, a2, COUNT(p) as num_papers
        MERGE (a1)-[r:COAUTHORED_WITH]-(a2)
        SET r.num_papers = num_papers
        """

        with self.driver.session() as session:
            result = session.run(query)
            print("Created COAUTHORED_WITH relationships")

    def build_graph(self, json_file, clear_first=False):
        """Main method to build the complete graph"""
        print("Starting graph construction...")

        if clear_first:
            response = input(
                "This will delete all existing data. Continue? (yes/no): ")
            if response.lower() == 'yes':
                self.clear_database()
            else:
                print("Aborted.")
                return

        # Create constraints
        self.create_constraints()

        # Load data
        papers = self.load_papers_from_json(json_file)

        # Build graph step by step
        self.create_paper_nodes(papers)
        self.create_author_nodes_and_relationships(papers)
        self.create_category_nodes_and_relationships(papers)
        self.create_coauthor_relationships()

        print("\nGraph construction complete!")
        self.print_stats()

    def print_stats(self):
        """Print database statistics"""
        with self.driver.session() as session:
            # Count nodes
            paper_count = session.run(
                "MATCH (p:Paper) RETURN count(p) as count").single()['count']
            author_count = session.run(
                "MATCH (a:Author) RETURN count(a) as count").single()['count']
            category_count = session.run(
                "MATCH (c:Category) RETURN count(c) as count").single()['count']

            # Count relationships
            authored_count = session.run(
                "MATCH ()-[r:AUTHORED]->() RETURN count(r) as count").single()['count']
            coauthor_count = session.run(
                "MATCH ()-[r:COAUTHORED_WITH]-() RETURN count(r) as count").single()['count']
            belongs_to_count = session.run(
                "MATCH ()-[r:BELONGS_TO]->() RETURN count(r) as count").single()['count']

            print("\n=== Graph Statistics ===")
            print(f"Papers: {paper_count}")
            print(f"Authors: {author_count}")
            print(f"Categories: {category_count}")
            print(f"AUTHORED relationships: {authored_count}")
            print(f"COAUTHORED_WITH relationships: {coauthor_count}")
            print(f"BELONGS_TO relationships: {belongs_to_count}")


def main():
    """Main function to build graph"""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python graph_builder.py <json_file> [--clear]")
        print("Example: python graph_builder.py data/raw/arxiv_papers_cs.LG_20240115_123456.json")
        return

    json_file = sys.argv[1]
    clear_first = '--clear' in sys.argv

    builder = GraphBuilder()
    try:
        builder.build_graph(json_file, clear_first=clear_first)
    finally:
        builder.close()


if __name__ == "__main__":
    main()
