from pathlib import Path
import pytest
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.resp import parse_command, encode_bulk, encode_error, encode_integer, encode_simple

def test_encode_simple_string():
    assert encode_simple("PING") == b"+PONG\r\n"