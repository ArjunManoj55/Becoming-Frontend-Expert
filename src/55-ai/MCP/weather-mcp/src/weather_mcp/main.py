from mcp.server.fastmcp import FastMCP

from weather_mcp.tools.weather import get_weather_data

mcp = FastMCP("weather")


@mcp.tool()
async def check_weather(location: str) -> str:
    """
    Get weather information for a specific location.
    """
    return get_weather_data(location)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()