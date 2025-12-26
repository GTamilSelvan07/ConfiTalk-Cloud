#!/bin/bash
# ==============================================================================
# ConfiTalk Cloud - Local Development Start Script
# ==============================================================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
DEFAULT_PORT=8001
ENV_FILE=".env.test"
BACKEND_DIR="backend"

# Usage function
usage() {
    echo -e "${BLUE}ConfiTalk Cloud - Local Development Server${NC}"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -p, --port PORT      Set the server port (default: $DEFAULT_PORT)"
    echo "  -e, --env ENV_FILE   Set environment file: test, prod, or custom path"
    echo "                       (default: test -> .env.test)"
    echo "  -h, --help           Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                   # Start on port $DEFAULT_PORT with .env.test"
    echo "  $0 -p 8080           # Start on port 8080"
    echo "  $0 -e prod           # Use .env.prod"
    echo "  $0 -p 9000 -e test   # Port 9000 with .env.test"
    echo ""
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -p|--port)
            PORT="$2"
            shift 2
            ;;
        -e|--env)
            case $2 in
                test)
                    ENV_FILE=".env.test"
                    ;;
                prod)
                    ENV_FILE=".env.prod"
                    ;;
                *)
                    ENV_FILE="$2"
                    ;;
            esac
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            usage
            exit 1
            ;;
    esac
done

# Set default port if not specified
PORT=${PORT:-$DEFAULT_PORT}

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  ConfiTalk Cloud - Local Dev Server${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if backend directory exists
if [ ! -d "$BACKEND_DIR" ]; then
    echo -e "${RED}Error: Backend directory not found!${NC}"
    exit 1
fi

cd "$BACKEND_DIR"

# Check for environment file
ENV_PATH="$ENV_FILE"
if [ ! -f "$ENV_PATH" ]; then
    echo -e "${YELLOW}Warning: $ENV_FILE not found!${NC}"

    if [ -f ".env" ]; then
        echo -e "${YELLOW}Using existing .env file${NC}"
        ENV_PATH=".env"
    elif [ -f ".env.example" ]; then
        echo -e "${YELLOW}Copying .env.example to .env${NC}"
        cp .env.example .env
        ENV_PATH=".env"
        echo -e "${YELLOW}Please edit .env with your API keys before running again${NC}"
    else
        echo -e "${RED}Error: No environment file found!${NC}"
        echo -e "${RED}Please create .env.test or .env from .env.example${NC}"
        exit 1
    fi
else
    # Copy the selected env file to .env for the app to use
    echo -e "${GREEN}Using environment file: $ENV_FILE${NC}"
    cp "$ENV_PATH" .env
fi

# Update PORT in .env
if grep -q "^PORT=" .env; then
    sed -i "s/^PORT=.*/PORT=$PORT/" .env
else
    echo "PORT=$PORT" >> .env
fi

echo -e "${GREEN}Server will run on port: $PORT${NC}"
echo ""

# Check for Python virtual environment
if [ -d "venv" ]; then
    echo -e "${GREEN}Activating virtual environment...${NC}"
    source venv/bin/activate
elif [ -d ".venv" ]; then
    echo -e "${GREEN}Activating virtual environment...${NC}"
    source .venv/bin/activate
else
    echo -e "${YELLOW}No virtual environment found. Using system Python.${NC}"
    echo -e "${YELLOW}Consider creating one with: python -m venv venv${NC}"
fi

# Check for required packages
if ! python -c "import fastapi" 2>/dev/null; then
    echo -e "${YELLOW}Installing dependencies...${NC}"
    pip install -r requirements.txt
fi

echo ""
echo -e "${GREEN}Starting ConfiTalk Cloud Backend...${NC}"
echo -e "${BLUE}API Docs: http://localhost:$PORT/docs${NC}"
echo -e "${BLUE}Health:   http://localhost:$PORT/health${NC}"
echo ""

# Start the server
exec uvicorn app.main:app --host 0.0.0.0 --port "$PORT" --reload
