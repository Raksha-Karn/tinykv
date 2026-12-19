from xmlrpc.client import ProtocolError

def read_line(buf, pos):
    end = buf.find(b"\r\n", pos)

    if end == -1:
        return None
    
    line = buf[pos:end]
    
    return line, end + 2

def parse_command(buf: bytes) -> tuple[list[bytes], int] | None:
    if len(buf) == 0:
        return None
    
    pos = 0
    result = read_line(buf, pos)

    if result is None:
        return None
    
    header, pos = result

    if not header.startswith(b"*"):
        raise ProtocolError("Expected RESP Array")
    
    count = int(header[1:])

    if count < 0:
        raise ProtocolError("Invalid command array")

    args = []
    for _ in range(count):
        result = read_line(buf, pos)

        if result is None:
            return None
        
        header, pos = result
        if not header.startswith(b"$"):
            raise ProtocolError("Expected bulk string")
        
        length = int(header[1:])
        if length < 0:
            raise ProtocolError("Null bulk string")
        
        end = pos + length
        if len(buf) < end + 2:
            return None
        
        if buf[end:end+2] != b"\r\n":
            raise ValueError("Invalid bulk string terminator")

        args.append(bytes(buf[pos:end]))
        pos = end + 2

    return args, pos

def encode_bulk(data: bytes | None) -> bytes:
    pass

def encode_error(data: str) -> bytes:
    pass

def encode_integer(data: int) -> bytes:
    pass

def encode_simple(data: str) -> bytes:
    if data == b"PING":
        return b"PONG"