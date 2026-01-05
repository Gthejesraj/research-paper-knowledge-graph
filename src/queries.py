"""
Query module for interacting with the knowledge graph
"""
from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD


class GraphQueries:
    """Useful queries for the research paper knowledge graph"""

    def __init__(self, uri=NEO4J_URI, user=NEO4J_USER, password=NEO4J_PASSWORD):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        """Close database connection"""
        self.driver.close()

    def search_papers_by_keyword(self, keyword, limit=10):
        """Search papers by keyword in title or abstract"""
        query = """
        MATCH (p:Paper)
        WHERE toLower(p.title) CONTAINS toLower($keyword) 
           OR toLower(p.abstract) CONTAINS toLower($keyword)
        RETURN p.arxiv_id as arxiv_id,
               p.title as title,
               p.abstract as abstract,
               p.published_date as published_date
        ORDER BY p.published_date DESC
        LIMIT $limit
        """

        with self.driver.session() as session:
            result = session.run(query, keyword=keyword, limit=limit)
            return [dict(record) for record in result]

    def get_author_papers(self, author_name, limit=20):
        """Get all papers by a specific author"""
        query = """
        MATCH (a:Author {name: $author_name})-[:AUTHORED]->(p:Paper)
        RETURN p.arxiv_id as arxiv_id,
               p.title as title,
               p.published_date as published_date
        ORDER BY p.published_date DESC
        LIMIT $limit
        """

        with self.driver.session() as session:
            result = session.run(query, author_name=author_name, limit=limit)
            return [dict(record) for record in result]

    def get_author_collaborators(self, author_name, limit=10):
        """Get most frequent collaborators of an author"""
        query = """
        MATCH (a:Author {name: $author_name})-[r:COAUTHORED_WITH]-(coauthor:Author)
        RETURN coauthor.name as collaborator,
               r.num_papers as num_collaborations
        ORDER BY r.num_papers DESC
        LIMIT $limit
        """

        with self.driver.session() as session:
            result = session.run(query, author_name=author_name, limit=limit)
            return [dict(record) for record in result]

    def get_papers_by_category(self, category, limit=20):
        """Get papers in a specific category"""
        query = """
        MATCH (p:Paper)-[:BELONGS_TO]->(c:Category {name: $category})
        RETURN p.arxiv_id as arxiv_id,
               p.title as title,
               p.published_date as published_date
        ORDER BY p.published_date DESC
        LIMIT $limit
        """

        with self.driver.session() as session:
            result = session.run(query, category=category, limit=limit)
            return [dict(record) for record in result]

    def get_most_prolific_authors(self, limit=10):
        """Get authors with most papers"""
        query = """
        MATCH (a:Author)-[:AUTHORED]->(p:Paper)
        WITH a, COUNT(p) as num_papers
        RETURN a.name as author,
               num_papers
        ORDER BY num_papers DESC
        LIMIT $limit
        """

        with self.driver.session() as session:
            result = session.run(query, limit=limit)
            return [dict(record) for record in result]

    def get_paper_details(self, arxiv_id):
        """Get detailed information about a paper"""
        query = """
        MATCH (p:Paper {arxiv_id: $arxiv_id})
        OPTIONAL MATCH (a:Author)-[:AUTHORED]->(p)
        OPTIONAL MATCH (p)-[:BELONGS_TO]->(c:Category)
        RETURN p.arxiv_id as arxiv_id,
               p.title as title,
               p.abstract as abstract,
               p.published_date as published_date,
               p.pdf_url as pdf_url,
               COLLECT(DISTINCT a.name) as authors,
               COLLECT(DISTINCT c.name) as categories
        """

        with self.driver.session() as session:
            result = session.run(query, arxiv_id=arxiv_id)
            return dict(result.single())

    def get_trending_categories(self, limit=10):
        """Get categories with most papers"""
        query = """
        MATCH (p:Paper)-[:BELONGS_TO]->(c:Category)
        WITH c, COUNT(p) as num_papers
        RETURN c.name as category,
               num_papers
        ORDER BY num_papers DESC
        LIMIT $limit
        """

        with self.driver.session() as session:
            result = session.run(query, limit=limit)
            return [dict(record) for record in result]

    def get_recent_papers(self, days=30, limit=20):
        """Get most recent papers"""
        query = """
        MATCH (p:Paper)
        WHERE date(p.published_date) >= date() - duration({days: $days})
        RETURN p.arxiv_id as arxiv_id,
               p.title as title,
               p.published_date as published_date
        ORDER BY p.published_date DESC
        LIMIT $limit
        """

        with self.driver.session() as session:
            result = session.run(query, days=days, limit=limit)
            return [dict(record) for record in result]

    def find_similar_papers(self, arxiv_id, top_k=10):
        """Find papers similar to a given paper based on embeddings"""
        query = """
        MATCH (p1:Paper {arxiv_id: $arxiv_id})
        MATCH (p2:Paper)
        WHERE p1 <> p2 AND p2.embedding IS NOT NULL AND p1.embedding IS NOT NULL
        WITH p1, p2,
             reduce(dot = 0.0, i IN range(0, size(p1.embedding)-1) | 
                dot + p1.embedding[i] * p2.embedding[i]) AS dot_product,
             sqrt(reduce(sum = 0.0, i IN range(0, size(p1.embedding)-1) | 
                sum + p1.embedding[i] * p1.embedding[i])) AS norm1,
             sqrt(reduce(sum = 0.0, i IN range(0, size(p2.embedding)-1) | 
                sum + p2.embedding[i] * p2.embedding[i])) AS norm2
        WITH p1, p2, dot_product / (norm1 * norm2) AS similarity
        ORDER BY similarity DESC
        LIMIT $top_k
        RETURN p2.arxiv_id as arxiv_id, 
               p2.title as title,
               p2.abstract as abstract,
               similarity
        """

        with self.driver.session() as session:
            result = session.run(query, arxiv_id=arxiv_id, top_k=top_k)
            return [dict(record) for record in result]

    def get_author_network(self, author_name, depth=2):
        """Get collaboration network for an author"""
        query = """
        MATCH path = (a:Author {name: $author_name})-[:COAUTHORED_WITH*1..$depth]-(other:Author)
        WITH other, length(path) as distance
        ORDER BY distance
        RETURN DISTINCT other.name as collaborator,
               distance
        """

        with self.driver.session() as session:
            result = session.run(query, author_name=author_name, depth=depth)
            return [dict(record) for record in result]


def main():
    """Example usage of queries"""
    queries = GraphQueries()

    try:
        print("=== Example Queries ===\n")

        # Most prolific authors
        print("Top 5 Most Prolific Authors:")
        authors = queries.get_most_prolific_authors(limit=5)
        for author in authors:
            print(f"  {author['author']}: {author['num_papers']} papers")

        print("\nTrending Categories:")
        categories = queries.get_trending_categories(limit=5)
        for cat in categories:
            print(f"  {cat['category']}: {cat['num_papers']} papers")

        print("\nSearch for 'transformer' papers:")
        papers = queries.search_papers_by_keyword("transformer", limit=3)
        for paper in papers:
            print(f"  - {paper['title'][:80]}...")

    finally:
        queries.close()


if __name__ == "__main__":
    main()
