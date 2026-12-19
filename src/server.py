import asyncio

async def handle_client(reader, writer):
    try:
        while True:
            data = await reader.readline()

            if not data:
                break
            print(data)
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