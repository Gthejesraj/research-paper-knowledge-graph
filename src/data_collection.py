"""
Data collection module for fetching papers from ArXiv
"""
import arxiv
import pandas as pd
from datetime import datetime
from pathlib import Path
from tqdm import tqdm
import json
import time

from config import ARXIV_CATEGORY, MAX_PAPERS, START_YEAR, RAW_DATA_DIR


class ArXivCollector:
    """Collects papers from ArXiv API"""

    def __init__(self, category=ARXIV_CATEGORY, max_papers=MAX_PAPERS, start_year=START_YEAR):
        self.category = category
        self.max_papers = max_papers
        self.start_year = start_year
        self.papers = []

    def fetch_papers(self):
        """Fetch papers from ArXiv"""
        print(
            f"Fetching {self.max_papers} papers from category: {self.category}")
        print(f"Starting from year: {self.start_year}")

        # Build search query
        search_query = f"cat:{self.category} AND submittedDate:[{self.start_year}0101 TO 20261231]"

        # Create ArXiv search
        search = arxiv.Search(
            query=search_query,
            max_results=self.max_papers,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending
        )

        # Fetch papers with progress bar
        for result in tqdm(search.results(), total=self.max_papers, desc="Downloading papers"):
            paper_data = self._extract_paper_info(result)
            self.papers.append(paper_data)

            # Small delay to be nice to ArXiv API
            time.sleep(0.5)

        print(f"Successfully fetched {len(self.papers)} papers")
        return self.papers

    def _extract_paper_info(self, result):
        """Extract relevant information from ArXiv result"""
        return {
            'arxiv_id': result.entry_id.split('/')[-1],
            'title': result.title,
            'authors': [author.name for author in result.authors],
            'abstract': result.summary,
            'categories': result.categories,
            'primary_category': result.primary_category,
            'published_date': result.published.strftime('%Y-%m-%d'),
            'updated_date': result.updated.strftime('%Y-%m-%d'),
            'pdf_url': result.pdf_url,
            'comment': result.comment if result.comment else "",
            'journal_ref': result.journal_ref if result.journal_ref else "",
        }

    def save_to_json(self, filename=None):
        """Save papers to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"arxiv_papers_{self.category}_{timestamp}.json"

        filepath = RAW_DATA_DIR / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.papers, f, indent=2, ensure_ascii=False)

        print(f"Saved {len(self.papers)} papers to {filepath}")
        return filepath

    def save_to_csv(self, filename=None):
        """Save papers to CSV file"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"arxiv_papers_{self.category}_{timestamp}.csv"

        filepath = RAW_DATA_DIR / filename

        # Convert to DataFrame
        df = pd.DataFrame(self.papers)

        # Convert lists to strings for CSV
        df['authors'] = df['authors'].apply(lambda x: '; '.join(x))
        df['categories'] = df['categories'].apply(lambda x: '; '.join(x))

        df.to_csv(filepath, index=False)
        print(f"Saved {len(self.papers)} papers to {filepath}")
        return filepath


def main():
    """Main function to run data collection"""
    collector = ArXivCollector()

    # Fetch papers
    papers = collector.fetch_papers()

    # Save in both formats
    collector.save_to_json()
    collector.save_to_csv()

    # Print summary
    print(f"\nSummary:")
    print(f"Total papers collected: {len(papers)}")
    print(f"Category: {collector.category}")
    print(f"Date range: {collector.start_year} onwards")


if __name__ == "__main__":
    main()
