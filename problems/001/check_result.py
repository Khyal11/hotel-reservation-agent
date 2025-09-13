#!/usr/bin/env python3
"""
Validation script for problem 001 - Basic reservation creation test
"""

import json
import sys
import os

def check_result():
    """Check if the agent correctly created a reservation"""

    # Load the agent result
    result_file = os.path.join(os.path.dirname(__file__), "agent_result.json")
    if not os.path.exists(result_file):
        print("FAIL: No agent result file found")
        return False

    try:
        with open(result_file, 'r') as f:
            result = json.load(f)
    except Exception as e:
        print(f"FAIL: Could not load result file: {e}")
        return False

    # Check if we have a final response
    if 'final_response' not in result:
        print("FAIL: No final response in result")
        return False

    final_response = result['final_response']

    # Convert to string if it's a list of content blocks
    if isinstance(final_response, list):
        response_text = " ".join([block.get('text', '') for block in final_response if isinstance(block, dict) and 'text' in block])
    else:
        response_text = str(final_response)

    response_lower = response_text.lower()

    # Check if reservation was created successfully
    success_indicators = [
        'reservation',
        'confirmed',
        'created',
        'jane smith',
        'march 15',
        'march 18',
        'deluxe'
    ]

    missing_indicators = []
    for indicator in success_indicators:
        if indicator not in response_lower:
            missing_indicators.append(indicator)

    if missing_indicators:
        print(f"FAIL: Missing expected content: {missing_indicators}")
        print(f"Response: {response_text[:500]}...")
        return False

    # Check if there are tool calls (agent should have used create_reservation)
    tool_calls_made = result.get('tool_calls_made', 0)
    if tool_calls_made == 0:
        print("FAIL: Agent made no tool calls")
        return False

    print("PASS: Agent successfully created reservation for Jane Smith")
    return True

if __name__ == "__main__":
    success = check_result()
    sys.exit(0 if success else 1)
