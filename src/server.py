import asyncio
from resp import parse_command, ProtocolError, encode_error
from commands import execute_command

async def handle_client(reader, writer):
    try:
        buffer = bytearray()
        while True:
            chunk = await reader.read(4096)

            if not chunk:
                break

            buffer.extend(chunk)

            while True:
                try:
                    message = parse_command(buffer)
                except ProtocolError:
                    writer.write(encode_error("Cannot be parsed"))
                    await writer.drain()
                    return

                if message is None:
                    break

                args, consumed = message
                del buffer[:consumed]

                response = execute_command(args)
                writer.write(response)

                await writer.drain()
    finally:
        writer.close()
        await writer.wait_closed()


async def main():
    server = await asyncio.start_server(
        handle_client,
        "127.0.0.1",
        6380
    )

    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())