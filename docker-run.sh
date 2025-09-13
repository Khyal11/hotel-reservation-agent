#!/bin/bash
# Docker test runner script

set -e

# Fix Windows Git Bash path conversion issues
export MSYS_NO_PATHCONV=1

PROBLEM_DIR="$1"

if [ -z "$PROBLEM_DIR" ]; then
    echo "Usage: $0 <problem_directory>"
    echo "Example: $0 problems/001"
    exit 1
fi

if [ ! -d "$PROBLEM_DIR" ]; then
    echo "Error: Problem directory '$PROBLEM_DIR' does not exist"
    exit 1
fi

echo "Running test for $PROBLEM_DIR using Docker..."

# Build Docker image if it doesn't exist
if ! docker image inspect agent-test:latest >/dev/null 2>&1; then
    echo "Building Docker image..."
    cat > Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# Install required packages
RUN pip install anthropic fastmcp mcp httpx asyncio

# Copy application files
COPY . .

# Make scripts executable
RUN chmod +x agent.py

ENTRYPOINT ["python", "agent.py"]
EOF

    docker build -t agent-test:latest .
    rm Dockerfile
fi

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | xargs)
fi

if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "Error: ANTHROPIC_API_KEY not found. Please create .env file with your API key."
    exit 1
fi

# Run the test in Docker
echo "Starting MCP server and running agent..."
docker run --rm \
    -e ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY" \
    -v "$PWD":/app \
    -w /app \
    agent-test:latest "$PROBLEM_DIR"

# Check if agent result exists
RESULT_FILE="$PROBLEM_DIR/agent_result.json"
if [ ! -f "$RESULT_FILE" ]; then
    echo "Error: Agent did not produce result file"
    exit 1
fi

# Run validation
if [ -f "$PROBLEM_DIR/check_result.py" ]; then
    echo "Running validation..."
    cd "$PROBLEM_DIR"
    python check_result.py
    VALIDATION_RESULT=$?
    cd - > /dev/null

    if [ $VALIDATION_RESULT -eq 0 ]; then
        echo "✅ Test PASSED"
    else
        echo "❌ Test FAILED"
        exit 1
    fi
else
    echo "No validation script found, skipping validation"
fi
