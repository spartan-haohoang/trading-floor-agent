# Quick Start Guide

## Prerequisites

- Docker and Docker Compose installed
- API keys (see `.env` file)

## Quick Setup

1. **Copy environment template**:
   ```bash
   cp env.template .env
   ```

2. **Edit `.env` and add your API keys**:
   - `OPENAI_API_KEY` (required)
   - `POLYGON_API_KEY` (for market data)
   - `BRAVE_API_KEY` (for research)
   - Optional: `PUSHOVER_USER` and `PUSHOVER_TOKEN`

3. **Build and run with Docker**:
   ```bash
   docker-compose up --build
   ```

4. **Access the UI**:
   - Open `http://localhost:8501` in your browser

## Local Development

1. **Install UV** (if not installed):
   ```bash
   pip install uv
   ```

2. **Install dependencies**:
   ```bash
   make install
   ```

3. **Run Streamlit app**:
   ```bash
   make run
   ```

4. **Run tests**:
   ```bash
   make test
   ```

## Troubleshooting

### Container won't start
- Check that ports 8501 is available
- Verify `.env` file exists and has required keys
- Check Docker logs: `docker-compose logs`

### Import errors
- Ensure all dependencies are installed: `make install`
- Check Python version (3.10-3.12 required)

### Database errors
- Ensure `accounts.db` is writable
- Check file permissions in project directory

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check `tests/` directory for examples
- Review `src/trading_floor_agent/` for code structure
