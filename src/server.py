import asyncio
from resp import parse_command
from commands import execute_command

async def handle_client(reader, writer):
    try:
        buffer = bytearray()
        while True:
            if await reader.read(65536):
                break
            chunk = await reader.read(4096)
            buffer.extend(chunk)

            while True:
                message = parse_command(buffer)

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