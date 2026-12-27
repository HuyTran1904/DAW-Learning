"""Loop factory for the desktop ASGI launchers."""
import sys

# On Windows 3.11 Proactor can finish AcceptEx after server.close()
# and attach to a closed listener. Use readiness polling for these
# loopback-only HTTP servers without changing the system loop policy.
SERVER_LOOP = "asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto"
