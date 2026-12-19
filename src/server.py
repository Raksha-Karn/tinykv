import asyncio
from resp import parse_command, ProtocolError, encode_error
from commands import execute_command

MAX_KEY_SIZE = 1024                
MAX_VALUE_SIZE = 1024 * 1024         
MAX_REQUEST_SIZE = 2 * 1024 * 1024  
MAX_CONNECTIONS = 128

active_connections = 0

async def handle_client(reader, writer):
    global active_connections

    if active_connections >= MAX_CONNECTIONS:
        writer.write(encode_error("ERR max connections reached"))
        await writer.drain()
        writer.close()
        await writer.wait_closed()
        return

    active_connections += 1

    try:
        buffer = bytearray()
        while True:
            read_size = min(4096, MAX_REQUEST_SIZE + 1 - len(buffer))
            chunk = await reader.read(read_size)

            if not chunk:
                break

            buffer.extend(chunk)

            if len(buffer) > MAX_REQUEST_SIZE:
                writer.write(encode_error("ERR request too large"))
                await writer.drain()
                break

            while True:
                try:
                    message = parse_command(buffer)
                except ProtocolError:
                    writer.write(encode_error("ERR invalid request"))
                    await writer.drain()
                    return

                if message is None:
                    break

                args, consumed = message

                if consumed > MAX_REQUEST_SIZE:
                    writer.write(encode_error("ERR request too large"))
                    await writer.drain()
                    return

                if not args:
                    writer.write(encode_error("ERR empty command"))
                    await writer.drain()
                    return

                command = args[0].upper()

                if command in (b"GET", b"SET") and len(args) > 1:
                    if len(args[1]) > MAX_KEY_SIZE:
                        writer.write(encode_error("ERR key too large"))
                        await writer.drain()
                        return

                if command == b"SET" and len(args) > 2:
                    if len(args[2]) > MAX_VALUE_SIZE:
                        writer.write(encode_error("ERR value too large"))
                        await writer.drain()
                        return

                del buffer[:consumed]

                response = execute_command(args)

                writer.write(response)
                await writer.drain()
    finally:
        active_connections -= 1
        writer.close()
        try:
            await writer.wait_closed()
        except ConnectionError:
            pass


async def main():
    server = await asyncio.start_server(
        handle_client,
        "127.0.0.1",
        6380
    )

    print("Redis server running on 127.0.0.1:6380")
    print(f"Max connections: {MAX_CONNECTIONS}")

    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())