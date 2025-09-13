#!/usr/bin/env python3
"""
AI Agent that uses MCP (Model Context Protocol) for hotel reservation management.
"""

import asyncio
import json
import os
import sys
from typing import Dict, Any
from anthropic import Anthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class ReservationAgent:
    def __init__(self, anthropic_api_key: str):
        self.client = Anthropic(api_key=anthropic_api_key)
        self.tools = {}

    async def run(self, user_prompt: str, system_prompt: str = "") -> Dict[str, Any]:
        """Main logic to connect to MCP, list tools, and process prompt"""

        # Start MCP server
        server_params = StdioServerParameters(
            command="python",
            args=["-m", "src.reservation_server"],
        )

        # Use context managers to handle session lifecycle
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()

                # Load available tools
                result = await session.list_tools()
                self.tools = {tool.name: tool for tool in result.tools}
                print(f"Connected to MCP server. Available tools: {list(self.tools.keys())}")

                # Prepare conversation
                messages = [{"role": "user", "content": user_prompt}]
                anthropic_tools = [
                    {
                        "name": tool.name,
                        "description": tool.description,
                        "input_schema": tool.inputSchema
                    }
                    for tool in result.tools
                ]

                max_iterations = 10
                conversation_history = []

                for iteration in range(max_iterations):
                    try:
                        # Call Claude
                        response = self.client.messages.create(
                            model="claude-3-5",
                            max_tokens=4000,
                            system=system_prompt,
                            messages=messages,
                            tools=anthropic_tools if anthropic_tools else None
                        )
                    except Exception as e:
                        print(f"Error calling Claude API: {e}")
                        break

                    conversation_history.append({
                        "role": "assistant",
                        "content": response.content
                    })

                    # Attempt to parse tool calls safely
                    tool_calls = []
                    try:
                        parsed_content = json.loads(response.content)
                        if isinstance(parsed_content, list):
                            tool_calls = [block for block in parsed_content if block.get("type") == "tool_use"]
                    except Exception:
                        # No valid JSON or tool calls, continue
                        pass

                    if tool_calls:
                        tool_results = []
                        for tool_call in tool_calls:
                            tool_name = tool_call.get("name")
                            tool_args = tool_call.get("input", {})

                            try:
                                result = await session.call_tool(tool_name, tool_args)
                                tool_results.append({
                                    "type": "tool_result",
                                    "tool_use_id": tool_call.get("id"),
                                    "content": json.dumps(result.content) if hasattr(result, 'content') else str(result)
                                })
                            except Exception as e:
                                tool_results.append({
                                    "type": "tool_result",
                                    "tool_use_id": tool_call.get("id"),
                                    "content": f"Error: {str(e)}",
                                    "is_error": True
                                })

                        # Add tool results to conversation
                        messages.append({"role": "assistant", "content": response.content})
                        messages.append({"role": "user", "content": json.dumps(tool_results)})

                    else:
                        # No tool use → final response
                        break

                # Count tool calls safely
                tool_calls_made = sum(
                    1 for h in conversation_history
                    if isinstance(h.get("content"), str) and '"type": "tool_use"' in h.get("content")
                )

                return {
                    "final_response": response.content,
                    "conversation_history": conversation_history,
                    "tool_calls_made": tool_calls_made
                }


async def main():
    if len(sys.argv) != 2:
        print("Usage: python agent.py <problem_directory>")
        sys.exit(1)

    problem_dir = sys.argv[1]

    # Load environment variables
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY not found in environment")
        sys.exit(1)

    # Load system prompt
    system_prompt = ""
    system_prompt_path = "prompts/system_prompt.txt"
    if os.path.exists(system_prompt_path):
        with open(system_prompt_path, 'r') as f:
            system_prompt = f.read()

    # Load user prompt
    user_prompt_path = os.path.join(problem_dir, "user_prompt.txt")
    if not os.path.exists(user_prompt_path):
        print(f"Error: User prompt not found at {user_prompt_path}")
        sys.exit(1)

    with open(user_prompt_path, 'r') as f:
        user_prompt = f.read()

    # Run agent
    agent = ReservationAgent(api_key)

    try:
        result = await agent.run(user_prompt, system_prompt)

        # Save result
        result_path = os.path.join(problem_dir, "agent_result.json")
        with open(result_path, 'w') as f:
            json.dump(result, f, indent=2, default=str)

        print(f"\nAgent execution completed. Result saved to {result_path}")
        print(f"Final response: {result['final_response']}")

    except Exception as e:
        print(f"Error running agent: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
