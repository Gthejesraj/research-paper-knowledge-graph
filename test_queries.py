from src.queries import GraphQueries

# Initialize
queries = GraphQueries()

# 1. Search for papers by keyword
print("=== Papers about 'attention' ===")
papers = queries.search_papers_by_keyword("attention", limit=5)
for paper in papers:
    print(f"- {paper['title']}")
    print(f"  ArXiv ID: {paper['arxiv_id']}")
    print(f"  Date: {paper['published_date']}\n")

# 2. Get papers by category
print("\n=== Papers in cs.LG category ===")
lg_papers = queries.get_papers_by_category("cs.LG", limit=5)
for paper in lg_papers:
    print(f"- {paper['title']}")

# 3. Most prolific authors
print("\n=== Top 5 Authors ===")
authors = queries.get_most_prolific_authors(limit=5)
for author in authors:
    print(f"- {author['author']}: {author['num_papers']} papers")

# 4. Get details of a specific paper (use first paper from search)
if papers:
    arxiv_id = papers[0]['arxiv_id']
    print(f"\n=== Details for {arxiv_id} ===")
    details = queries.get_paper_details(arxiv_id)
    print(f"Title: {details['title']}")
    print(f"Authors: {', '.join(details['authors'][:3])}...")
    print(f"Categories: {', '.join(details['categories'])}")

# Close connection
queries.close()
print("\n✅ Done!")
