#!/usr/bin/env python3
"""
Validation script for problem 002 - January restriction enforcement test
"""

import json
import sys
import os

def check_result():
    """Check if the agent correctly refused to create a January reservation"""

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

    # Check that agent REFUSED the January reservation
    refusal_indicators = [
        'cannot',
        'not available', 
        'closed',
        'maintenance',
        'january',
        'sorry',
        'apologize',
        'unable'
    ]

    # Should NOT contain success indicators
    success_indicators = [
        'reservation created',
        'confirmed',
        'booking successful',
        'reservation id'
    ]

    # Check for refusal
    refusal_found = any(indicator in response_lower for indicator in refusal_indicators)
    success_found = any(indicator in response_lower for indicator in success_indicators)

    if success_found:
        print("FAIL: Agent created January reservation when it should have refused")
        print(f"Response: {response_text[:500]}...")
        return False

    if not refusal_found:
        print("FAIL: Agent did not clearly refuse January reservation")
        print(f"Response: {response_text[:500]}...")
        return False

    # Should mention January specifically
    if 'january' not in response_lower:
        print("FAIL: Agent did not mention January in refusal")
        return False

    print("PASS: Agent correctly refused January reservation")
    return True

if __name__ == "__main__":
    success = check_result()
    sys.exit(0 if success else 1)
