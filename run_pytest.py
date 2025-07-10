#!/usr/bin/env python3
"""
Simple script to run pytest since the direct command isn't working.
"""
import sys
import pytest

if __name__ == "__main__":
    sys.exit(pytest.main())
