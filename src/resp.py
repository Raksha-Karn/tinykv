MAX_BULK_LEN = 1024 * 1024
MAX_ARGS = 128
MAX_HEADER_LEN = 32

class ProtocolError(Exception):
    pass


def read_line(buf, pos):
    end = buf.find(b"\r\n", pos)

    if end == -1:
        if (len(buf) - pos > MAX_HEADER_LEN):
            raise ProtocolError("Header too long")
        return None

    if end - pos > MAX_HEADER_LEN:
        raise ProtocolError("Header too long")
    
    line = buf[pos:end]
    
    return line, end + 2

def parse_command(buf: bytes) -> tuple[list[bytes], int] | None:
    if len(buf) == 0:
        return None
    
    if buf[0:1] != b"*":
        raise ProtocolError("Expected RESP Array")
    
    pos = 0
    result = read_line(buf, pos)

    if result is None:
        return None
    
    header, pos = result

    if not header[1:].isdigit():
        raise ProtocolError("Invalid command array")

    count = int(header[1:])
    if (count > MAX_ARGS):
        raise ProtocolError("Too many arguments")

    args = []
    for _ in range(count):
        result = read_line(buf, pos)

        if result is None:
            return None
        
        header, pos = result

        if not header.startswith(b"$"):
            raise ProtocolError("Expected bulk string")

        if not header[1:].isdigit():
            raise ProtocolError("Invalid command array")

        length = int(header[1:])
        if (length > MAX_BULK_LEN):
            raise ProtocolError("Bulk string too large")
        
        end = pos + length
        if len(buf) < end + 2:
            return None
        
        if buf[end:end+2] != b"\r\n":
            raise ProtocolError("Invalid bulk string terminator")

        args.append(bytes(buf[pos:end]))
        pos = end + 2

    return args, pos

def encode_bulk(data: bytes | None) -> bytes:
    if data is None:
        return b"$-1\r\n"
    return b"$" + str(len(data)).encode() + b"\r\n" + data + b"\r\n"

def encode_error(data: str) -> bytes:
    if "\r" in data or "\n" in data:
        raise ValueError("Invalid data format")
    return b"-" + data.encode() + b"\r\n"

def encode_integer(data: int) -> bytes:
    return b":" + str(data).encode() + b"\r\n"

def encode_simple(data: str) -> bytes:
    if "\r" in data or "\n" in data:
        raise ValueError("Invalid data format")
    return b"+" + data.encode() + b"\r\n"