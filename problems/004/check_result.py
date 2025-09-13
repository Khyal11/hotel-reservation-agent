#!/usr/bin/env python3
"""
Validation script for problem 004 - Complex multi-step reservation management
"""

import json
import sys
import os
from datetime import datetime

def check_result():
    """Check if the agent handled the complex multi-step scenario correctly"""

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

    # Check if agent found the reservation
    if 'john doe' not in response_lower or 'r123' not in response_lower:
        print("FAIL: Agent did not find John Doe's reservation")
        print(f"Response: {response_text[:500]}...")
        return False

    # Check if check-out date was updated to October 20, 2025
    if 'october 20' not in response_lower and '2025-10-20' not in response_lower:
        print("FAIL: Agent did not update check-out date to October 20, 2025")
        print(f"Response: {response_text[:500]}...")
        return False

    # Check if services were managed (breakfast and parking should be added)
    service_indicators = ['breakfast', 'parking']
    missing_services = []
    for service in service_indicators:
        if service not in response_lower:
            missing_services.append(service)

    if missing_services:
        print(f"FAIL: Missing expected services: {missing_services}")
        print(f"Response: {response_text[:500]}...")
        return False

    # Check for evidence of multi-step process
    process_indicators = [
        'found',
        'updated',
        'added',
        'service'
    ]

    process_count = sum(1 for indicator in process_indicators if indicator in response_lower)
    if process_count < 3:
        print("FAIL: Agent did not demonstrate multi-step processing")
        return False

    # Check if multiple tool calls were made (this scenario requires several)
    tool_calls_made = result.get('tool_calls_made', 0)
    if tool_calls_made < 3:
        print(f"FAIL: Agent made insufficient tool calls ({tool_calls_made}), expected at least 3 for this complex scenario")
        return False

    # Check if final reservation details were shown
    if 'final' not in response_lower and 'details' not in response_lower:
        print("WARN: Agent may not have shown final reservation details clearly")

    print("PASS: Agent successfully handled complex multi-step reservation management")
    print(f"Tool calls made: {tool_calls_made}")
    return True

if __name__ == "__main__":
    success = check_result()
    sys.exit(0 if success else 1)
