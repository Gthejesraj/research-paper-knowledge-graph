"""
Simple test script to verify the setup
Run this after setup to make sure everything is configured correctly
"""
import sys
from pathlib import Path

def test_imports():
    """Test that all required packages are installed"""
    print("Testing package imports...")
    try:
        import arxiv
        print("✓ arxiv")
    except ImportError:
        print("✗ arxiv - Run: pip install arxiv")
        return False
    
    try:
        import neo4j
        print("✓ neo4j")
    except ImportError:
        print("✗ neo4j - Run: pip install neo4j")
        return False
    
    try:
        import pandas
        print("✓ pandas")
    except ImportError:
        print("✗ pandas - Run: pip install pandas")
        return False
    
    try:
        from sentence_transformers import SentenceTransformer
        print("✓ sentence-transformers")
    except ImportError:
        print("✗ sentence-transformers - Run: pip install sentence-transformers")
        return False
    
    return True

def test_config():
    """Test that config file is properly set up"""
    print("\nTesting configuration...")
    try:
        import config
        print(f"✓ Config loaded")
        print(f"  - Neo4j URI: {config.NEO4J_URI}")
        print(f"  - ArXiv Category: {config.ARXIV_CATEGORY}")
        print(f"  - Max Papers: {config.MAX_PAPERS}")
        return True
    except Exception as e:
        print(f"✗ Config error: {e}")
        return False

def test_neo4j_connection():
    """Test Neo4j connection"""
    print("\nTesting Neo4j connection...")
    try:
        from neo4j import GraphDatabase
        from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
        
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        with driver.session() as session:
            result = session.run("RETURN 1 as test")
            result.single()
        driver.close()
        print("✓ Neo4j connection successful")
        return True
    except Exception as e:
        print(f"✗ Neo4j connection failed: {e}")
        print("  Make sure Neo4j is running: docker-compose up -d")
        return False

def test_directories():
    """Test that required directories exist"""
    print("\nTesting directory structure...")
    from config import RAW_DATA_DIR, PROCESSED_DATA_DIR
    
    if RAW_DATA_DIR.exists():
        print(f"✓ Raw data directory: {RAW_DATA_DIR}")
    else:
        print(f"✗ Raw data directory missing: {RAW_DATA_DIR}")
        return False
    
    if PROCESSED_DATA_DIR.exists():
        print(f"✓ Processed data directory: {PROCESSED_DATA_DIR}")
    else:
        print(f"✗ Processed data directory missing: {PROCESSED_DATA_DIR}")
        return False
    
    return True

def main():
    print("="*60)
    print("Research Paper Knowledge Graph - Setup Test")
    print("="*60)
    print()
    
    results = []
    
    results.append(("Package Imports", test_imports()))
    results.append(("Configuration", test_config()))
    results.append(("Directory Structure", test_directories()))
    results.append(("Neo4j Connection", test_neo4j_connection()))
    
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name}: {status}")
    
    all_passed = all(result[1] for result in results)
    
    print()
    if all_passed:
        print("🎉 All tests passed! You're ready to go!")
        print("\nNext step: Run the pipeline")
        print("  python run_pipeline.py --mode full --max-papers 100")
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Install packages: pip install -r requirements.txt")
        print("  - Start Neo4j: docker-compose up -d")
        print("  - Check .env file exists")
    print()

if __name__ == "__main__":
    main()
