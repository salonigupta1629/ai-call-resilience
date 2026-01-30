#!/usr/bin/env python3
"""Test script to verify the basic setup."""

import sys
import asyncio

# Add src to Python path
sys.path.insert(0, 'src')

try:
    from core.exceptions import (
        TransientError, PermanentError,
        ServiceUnavailableError, AuthenticationError
    )
    print("✅ Successfully imported exceptions module")
    
    # Test exception hierarchy
    try:
        raise ServiceUnavailableError("Service is down")
    except TransientError:
        print("✅ Correctly caught ServiceUnavailableError as TransientError")
    
    try:
        raise AuthenticationError("Invalid API key")
    except PermanentError:
        print("✅ Correctly caught AuthenticationError as PermanentError")
    
    print("\n✅ All basic tests passed!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're in the project root directory")
    sys.exit(1)
