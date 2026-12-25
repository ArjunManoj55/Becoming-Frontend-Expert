from datetime import datetime      # to get the current date and time
from pathlib import Path           # to work with folders and files
from mcp.server import MCPServer   # the class that creates an MCP server

# Create the server. "work1" is its name.
mcp = MCPServer("work1")

def save(text: str) -> None:
    """Add one timestamped line to this run's history file."""
    with HISTORY_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {text}\n")


# @mcp.tool() makes the function available to Claude.
# Claude reads the docstring and type hints to learn how to use it.
@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers."""
    result = a + b
    save(f"{a} + {b} = {result}")   # store it before returning
    return result


@mcp.tool()
def current_time() -> str:
    """Return the current time as a string."""
    now = datetime.now().isoformat()
    save(f"time checked: {now}")    # store it before returning
    return now


def main() -> None:
    mcp.run()


# Don't use print() here, as it can break communication with Claude.
if __name__ == "__main__":
    main()