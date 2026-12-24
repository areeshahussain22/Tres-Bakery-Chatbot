"""
conftest.py — shared pytest configuration for the eval suite.
Adds the chatbot backend to sys.path so all test modules can import from it.
"""
import sys
import os

# Add backend to path so tests can import rag, tools, etc.
BACKEND_DIR = os.path.join(os.path.dirname(__file__), "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
