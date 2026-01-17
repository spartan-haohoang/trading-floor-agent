#!/bin/bash
# Setup script for Trading Floor Agent

set -e

echo "🚀 Setting up Trading Floor Agent..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ UV is not installed. Installing..."
    pip install uv
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp env.template .env
    echo "⚠️  Please edit .env and add your API keys!"
fi

# Install dependencies
echo "📦 Installing dependencies..."
uv pip install -e .

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p memory output data

# Initialize database
echo "🗄️  Initializing database..."
python -c "from trading_floor_agent.utils.database import init_database; init_database()"

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your API keys"
echo "2. Run: make run (for Streamlit UI)"
echo "3. Or: docker-compose up (for Docker)"
