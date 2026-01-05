"""
Embeddings module for generating and storing paper embeddings
"""
from sentence_transformers import SentenceTransformer
import torch
import numpy as np
from neo4j import GraphDatabase
from tqdm import tqdm

from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, EMBEDDING_MODEL, BATCH_SIZE


class PaperEmbeddings:
    """Generate and store embeddings for research papers"""

    def __init__(self, model_name=EMBEDDING_MODEL):
        print(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model.to(self.device)
        print(f"Model loaded on device: {self.device}")

        # Neo4j connection
        self.driver = GraphDatabase.driver(
            NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    def close(self):
        """Close database connection"""
        self.driver.close()

    def fetch_papers(self):
        """Fetch papers from Neo4j"""
        query = """
        MATCH (p:Paper)
        RETURN p.arxiv_id as arxiv_id, p.title as title, p.abstract as abstract
        """

        with self.driver.session() as session:
            result = session.run(query)
            papers = [dict(record) for record in result]

        print(f"Fetched {len(papers)} papers from database")
        return papers

    def generate_embeddings(self, papers, batch_size=BATCH_SIZE):
        """Generate embeddings for papers"""
        print(f"Generating embeddings with batch size: {batch_size}")

        # Combine title and abstract for embedding
        texts = [f"{paper['title']}. {paper['abstract']}" for paper in papers]

        # Generate embeddings in batches
        embeddings = []
        for i in tqdm(range(0, len(texts), batch_size), desc="Generating embeddings"):
            batch = texts[i:i+batch_size]
            batch_embeddings = self.model.encode(batch, convert_to_numpy=True)
            embeddings.extend(batch_embeddings)

        embeddings = np.array(embeddings)
        print(f"Generated embeddings shape: {embeddings.shape}")

        return embeddings

    def store_embeddings(self, papers, embeddings):
        """Store embeddings in Neo4j"""
        print("Storing embeddings in Neo4j...")

        with self.driver.session() as session:
            for paper, embedding in tqdm(zip(papers, embeddings),
                                         total=len(papers),
                                         desc="Storing embeddings"):
                query = """
                MATCH (p:Paper {arxiv_id: $arxiv_id})
                SET p.embedding = $embedding
                """
                # Convert numpy array to list for Neo4j
                embedding_list = embedding.tolist()
                session.run(query,
                            arxiv_id=paper['arxiv_id'],
                            embedding=embedding_list)

        print("Embeddings stored successfully")

    def create_vector_index(self):
        """Create vector index for similarity search (Neo4j 5.11+)"""
        # Note: This requires Neo4j 5.11+ with vector index support
        # For older versions, you can use cosine similarity in Cypher

        try:
            query = """
            CREATE VECTOR INDEX paper_embeddings IF NOT EXISTS
            FOR (p:Paper)
            ON (p.embedding)
            OPTIONS {indexConfig: {
                `vector.dimensions`: 768,
                `vector.similarity_function`: 'cosine'
            }}
            """

            with self.driver.session() as session:
                session.run(query)
            print("Vector index created successfully")
        except Exception as e:
            print(
                f"Vector index creation failed (may require Neo4j 5.11+): {e}")
            print("You can still use cosine similarity in Cypher queries")

    def run_pipeline(self):
        """Run the complete embedding pipeline"""
        print("Starting embedding pipeline...")

        # Fetch papers
        papers = self.fetch_papers()

        if not papers:
            print(
                "No papers found in database. Please run data_collection and graph_builder first.")
            return

        # Generate embeddings
        embeddings = self.generate_embeddings(papers)

        # Store embeddings
        self.store_embeddings(papers, embeddings)

        # Create vector index
        self.create_vector_index()

        print("\nEmbedding pipeline complete!")

    def find_similar_papers(self, arxiv_id, top_k=10):
        """Find papers similar to a given paper"""
        query = """
        MATCH (p1:Paper {arxiv_id: $arxiv_id})
        MATCH (p2:Paper)
        WHERE p1 <> p2 AND p2.embedding IS NOT NULL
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
               similarity
        """

        with self.driver.session() as session:
            result = session.run(query, arxiv_id=arxiv_id, top_k=top_k)
            similar_papers = [dict(record) for record in result]

        return similar_papers


def main():
    """Main function to run embeddings pipeline"""
    embedder = PaperEmbeddings()

    try:
        embedder.run_pipeline()
    finally:
        embedder.close()


if __name__ == "__main__":
    main()
