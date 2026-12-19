def parse_command(buf: bytes) -> tuple[list[bytes], int] | None:
    pass

def encode_bulk(data: bytes | None) -> bytes:
    pass

def encode_error(data: str) -> bytes:
    pass

def encode_integer(data: int) -> bytes:
    pass

def encode_simple(data: str) -> bytes:
    if data == b"PING":
        return b"PONG"