"""Live container discovery without credentials or upstream API calls."""
import asyncio
import logging
import pathlib
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = pathlib.Path(__file__).resolve().parent.parent


class ProtocolErrors(logging.Handler):
    def __init__(self):
        super().__init__(level=logging.ERROR)
        self.count = 0

    def emit(self, record):
        self.count += 1


async def main():
    errors = ProtocolErrors()
    logging.getLogger("mcp.client.stdio").addHandler(errors)
    params = StdioServerParameters(command=str(ROOT / "scripts/mcp-stdio.sh"))
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()
            for _ in range(10):
                tools = (await session.list_tools()).tools
                names = {t.name for t in tools}
                expected = {"first__bluesky_author_feed", "second__bluesky_author_feed", "third__mastodon_home"}
                if names == expected:
                    assert all(t.annotations.readOnlyHint for t in tools)
                    assert errors.count == 0, "Gateway stdout contained invalid MCP messages"
                    print("Gateway discovered three isolated account namespaces")
                    return
                await asyncio.sleep(1)
            raise AssertionError(f"Unexpected gateway tools: {names}")


if __name__ == "__main__":
    asyncio.run(main())
