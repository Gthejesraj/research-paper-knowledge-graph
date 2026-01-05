#!/bin/bash

# Research Paper Knowledge Graph Setup Script
# This script helps you set up the project from scratch

set -e  # Exit on error

echo "========================================="
echo "Research Paper Knowledge Graph Setup"
echo "========================================="
echo ""

# Check Python version
echo "[1/6] Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "Found Python $PYTHON_VERSION"

# Check Docker
echo ""
echo "[2/6] Checking Docker..."
if ! command -v docker &> /dev/null; then
    echo "Warning: Docker is not installed."
    echo "Please install Docker from: https://docs.docker.com/get-docker/"
    echo "You can continue, but Neo4j setup will fail."
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "Docker found: $(docker --version)"
fi

# Create virtual environment
echo ""
echo "[3/6] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    echo "Virtual environment created."
fi

# Activate virtual environment
echo ""
echo "[4/6] Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "[5/6] Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "Dependencies installed."

# Setup environment file
echo ""
echo "[6/6] Setting up environment configuration..."
if [ -f ".env" ]; then
    echo ".env file already exists. Skipping..."
else
    cp .env.example .env
    echo ".env file created. You can customize it if needed."
fi

# Start Neo4j with Docker Compose
echo ""
echo "========================================="
echo "Starting Neo4j Database"
echo "========================================="
echo ""

if command -v docker &> /dev/null; then
    read -p "Do you want to start Neo4j now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Starting Neo4j with Docker Compose..."
        docker-compose up -d
        
        echo ""
        echo "Waiting for Neo4j to be ready..."
        sleep 10
        
        echo ""
        echo "Neo4j is starting up!"
        echo "Access Neo4j Browser at: http://localhost:7474"
        echo "Username: neo4j"
        echo "Password: password123"
    fi
fi

echo ""
echo "========================================="
echo "Setup Complete! 🎉"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Make sure Neo4j is running:"
echo "   docker-compose up -d"
echo ""
echo "3. Run the pipeline:"
echo "   python run_pipeline.py --mode full --max-papers 100"
echo ""
echo "4. Open in VS Code:"
echo "   code ."
echo ""
echo "For more information, see README.md"
echo ""