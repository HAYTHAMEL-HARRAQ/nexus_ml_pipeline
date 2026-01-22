"""
Configuration for pytest
"""
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Set environment for testing
os.environ["TESTING"] = "True"
os.environ["LOG_LEVEL"] = "DEBUG"