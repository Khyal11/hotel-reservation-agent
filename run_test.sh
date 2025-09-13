#!/bin/bash
# UV test runner script (faster execution)

set -e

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

echo "Running test for $PROBLEM_DIR using UV..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "Error: uv is not installed. Please install uv or use docker-run.sh"
    exit 1
fi

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | xargs)
fi

if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "Error: ANTHROPIC_API_KEY not found. Please create .env file with your API key."
    exit 1
fi

# Install dependencies if needed
if [ ! -f "requirements.txt" ]; then
    cat > requirements.txt << 'EOF'
anthropic>=0.34.0
fastmcp>=0.9.0
mcp>=1.0.0
httpx>=0.25.0
EOF
fi

# Install dependencies
uv pip install -r requirements.txt

# Run the agent
echo "Starting MCP server and running agent..."
python agent.py "$PROBLEM_DIR"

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
