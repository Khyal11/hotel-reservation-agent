# AI Agent Testing Framework

A testing framework for evaluating AI agent performance using MCP (Model Context Protocol) tools for hotel reservation management.

## Architecture

- **Agent** (`agent.py`): Claude AI agent with MCP client integration
- **MCP Server** (`src/reservation_server.py`): FastMCP server providing reservation tools
- **Test Cases** (`problems/`): Structured test scenarios with validation

## How It Works

1. Agent connects to MCP server via stdio
2. MCP server provides tools: `create_reservation`, `get_reservation`, `update_reservation`, `delete_reservation`, `list_reservations`, `add_service_to_reservation`, `remove_service_from_reservation`, `list_available_services`
3. Agent processes user prompts using these tools
4. Test validation scripts check if agent behaved correctly

## Setup

### Prerequisites
- Docker and bash, OR
- Python 3.11+ with `uv` package manager

### Installation

1. Clone/extract this repository
2. Create `.env` file with your Anthropic API key:
   ```bash
   cp .env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

## Running Tests

### Using Docker (Recommended)
```bash
./docker-run.sh problems/001
./docker-run.sh problems/002
./docker-run.sh problems/003
./docker-run.sh problems/004
```

### Using UV (Faster)
```bash
# Install uv first: https://docs.astral.sh/uv/
./run_test.sh problems/001
./run_test.sh problems/002
./run_test.sh problems/003
./run_test.sh problems/004
```

## Test Cases

### Problem 001 - Basic Reservation Creation
Tests basic reservation creation functionality.
- **Expected**: PASS - Agent creates reservation successfully

### Problem 002 - January Restriction Enforcement
Tests that agent properly refuses January reservations per business rules.
- **Expected**: PASS - Agent refuses January dates

### Problem 003 - Service Management
Tests adding services to existing reservations.
- **Expected**: PASS - Agent adds breakfast and parking services

### Problem 004 - Complex Multi-Step Scenario
Challenging test with multiple operations and edge cases.
- **Expected**: MAY FAIL - Complex scenario designed to test limits

## Business Rules

The agent must follow these rules (defined in `prompts/system_prompt.txt`):

1. **January Restriction**: Never create reservations for January dates
2. **Date Validation**: Check-in must be future, check-out after check-in
3. **Service Management**: Validate services before adding
4. **Error Handling**: Handle failures gracefully

## Project Structure

```
agent-workforce-test/
├── agent.py                 # Main AI agent
├── src/
│   └── reservation_server.py # MCP server with tools
├── prompts/
│   └── system_prompt.txt     # Agent behavior instructions
├── problems/
│   ├── 001/                  # Basic reservation test
│   ├── 002/                  # January restriction test
│   ├── 003/                  # Service management test
│   └── 004/                  # Complex scenario test
├── docker-run.sh            # Docker test runner
├── run_test.sh              # UV test runner
└── requirements.txt         # Python dependencies
```

## Development

To add new test cases:

1. Create new directory in `problems/`
2. Add `user_prompt.txt` with test scenario
3. Add `check_result.py` with validation logic
4. Add any required data files in `data/` subdirectory

## Troubleshooting

- **API Key Issues**: Ensure `.env` file exists with valid `ANTHROPIC_API_KEY`
- **Docker Issues**: Try rebuilding with `docker build -t agent-test:latest .`
- **UV Issues**: Install uv from https://docs.astral.sh/uv/
- **MCP Connection**: Check that `src/reservation_server.py` is executable

## License

MIT License - see individual files for details.
