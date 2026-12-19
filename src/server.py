import asyncio
from resp import parse_command

async def handle_client(reader, writer):
    try:
        buffer = bytearray()
        while True:
            if await reader.read(65536):
                break
            chunk = await reader.read()
            buffer.extend(chunk)

            print(chunk)
            com = parse_command(buffer)
            if com == None:
                continue
            args = buffer[com[1]:]

    finally:
        await writer.drain()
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