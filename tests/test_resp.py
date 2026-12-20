import pytest
from resp import parse_command, encode_bulk, encode_error, encode_integer, encode_simple, ProtocolError


def test_encode_simple_string():
    assert encode_simple("PONG") == b"+PONG\r\n"


def test_encode_bulk_string():
    assert encode_bulk(b"b") == b"$1\r\nb\r\n"


def test_encode_null_bulk():
    assert encode_bulk(None) == b"$-1\r\n"


def test_encode_integer():
    assert encode_integer(1) == b":1\r\n"


def test_encode_error_with_newline():
    with pytest.raises(ValueError):
        encode_error("ERR invalid\r\ncommand")


def test_encode_error_with_carriage_return():
    with pytest.raises(ValueError):
        encode_error("ERR invalid\rcommand")


def test_encode_error():
    assert encode_error("ERR unknown command") == b"-ERR unknown command\r\n"


def test_parse_ping():
    assert parse_command(b"*1\r\n$4\r\nPING\r\n") == ([b"PING"], 14)


def test_parse_set():
    buf = b"*3\r\n$3\r\nSET\r\n$1\r\na\r\n$1\r\nb\r\n"
    assert parse_command(buf) == ([b"SET", b"a", b"b"], 27)


def test_incomplete_input_returns_none():
    full = b"*3\r\n$3\r\nSET\r\n$1\r\na\r\n$1\r\nb\r\n"
    for i in range(len(full)):
        assert parse_command(full[:i]) is None, f"prefix length {i}"


def test_two_commands_in_one_buffer():
    ping = b"*1\r\n$4\r\nPING\r\n"
    buf = ping + ping
    args, consumed = parse_command(buf)
    args2, consumed2 = parse_command(buf[consumed:])
    assert args2 == [b"PING"]
    assert consumed2 == 14


def test_values_may_contain_crlf():
    buf = b"*3\r\n$3\r\nSET\r\n$1\r\nk\r\n$4\r\na\r\nb\r\n"
    args, _ = parse_command(buf)
    assert args[2] == b"a\r\nb"


def test_non_numeric_length_is_an_error():
    with pytest.raises(ProtocolError):
        parse_command(b"*1\r\n$x\r\nPING\r\n")


def test_huge_length_is_rejected():
    with pytest.raises(ProtocolError):
        parse_command(b"*1\r\n$9999999999\r\n")

def test_invalid_first_byte():
    with pytest.raises(ProtocolError):
        parse_command(b"hello")


def test_long_incomplete_header():
    with pytest.raises(ProtocolError):
        parse_command(b"*" + b"9" * 33)


def test_long_bulk_header():
    with pytest.raises(ProtocolError):
        parse_command(b"*1\r\n$" + b"9" * 33)


def test_incomplete_valid_header():
    assert parse_command(b"*1") is None


def test_parse_ping():
    assert parse_command(
        b"*1\r\n$4\r\nPING\r\n"
    ) == ([b"PING"], 14)