import asyncio


class RESPError(Exception):
    pass


class RESPParser:
    @staticmethod
    async def read_command(reader):
        line = await reader.readline()

        if not line:
            return None

        if not line.endswith(b"\r\n"):
            raise RESPError("Invalid array header")