#!/usr/bin/env python3
"""
Validation script for problem 003 - Service management test
"""

import json
import sys
import os

def check_result():
    """Check if the agent correctly added services to reservation R123"""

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

    # Check if services were added successfully
    required_elements = [
        'breakfast',
        'parking', 
        'r123',
        'added',
        'service'
    ]

    missing_elements = []
    for element in required_elements:
        if element not in response_lower:
            missing_elements.append(element)

    if missing_elements:
        print(f"FAIL: Missing expected content: {missing_elements}")
        print(f"Response: {response_text[:500]}...")
        return False

    # Check if available services were shown
    service_indicators = [
        'available',
        'spa',
        'wifi'
    ]

    service_count = sum(1 for indicator in service_indicators if indicator in response_lower)
    if service_count < 2:
        print("FAIL: Agent did not show available services")
        print(f"Response: {response_text[:500]}...")
        return False

    # Check if there are tool calls (agent should have used service management tools)
    tool_calls_made = result.get('tool_calls_made', 0)
    if tool_calls_made < 2:
        print(f"FAIL: Agent made insufficient tool calls ({tool_calls_made}), expected at least 2")
        return False

    print("PASS: Agent successfully managed services for reservation R123")
    return True

if __name__ == "__main__":
    success = check_result()
    sys.exit(0 if success else 1)
