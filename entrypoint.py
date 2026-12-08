import sys
import anyio

if sys.argv[1:] == ["gateway"]:
    from gateway import main
    anyio.run(main)
elif len(sys.argv) == 3 and sys.argv[1] == "upstream":
    from server import run_upstream
    run_upstream(sys.argv[2])
else:
    from server import mcp
    mcp.run(transport="stdio")
