"""Entry point for the Job Finder MCP server.

How MCP works here:
1. ``FastMCP`` creates an MCP server with a name and instructions.
2. Each Python function registered with ``mcp.tool()`` becomes a tool that an
   MCP client (Claude Desktop, Cursor, VS Code, MCP Inspector, etc.) can call.
3. The function's name, type hints, and docstring tell the AI client what the
   tool does and what arguments to pass.
4. ``mcp.run(transport="stdio")`` starts the server over standard input/output.
"""

from mcp.server.fastmcp import FastMCP

from job_finder_mcp.tools.analyze_resume import analyze_resume
from job_finder_mcp.tools.filter_jobs import filter_jobs
from job_finder_mcp.tools.get_job_details import get_job_details
from job_finder_mcp.tools.recommend_jobs import recommend_jobs_from_pdf
from job_finder_mcp.tools.search_jobs import search_jobs


# 1. Create the MCP server instance.
mcp = FastMCP(
    name="job-finder",
    instructions=(
        "Analyze a candidate's resume PDF with an LLM to build job search filters, "
        "search for matching jobs, filter results, and fetch job details."
    ),
)

# 2. Register each MCP tool (grouped in workflow order).
# Step A: Understand the PDF resume with an LLM
mcp.tool()(analyze_resume)

# Step B: Search, filter, and inspect jobs
mcp.tool()(search_jobs)
mcp.tool()(filter_jobs)
mcp.tool()(get_job_details)

# All-in-one shortcut: PDF -> LLM -> search -> filter
mcp.tool()(recommend_jobs_from_pdf)


def main() -> None:
    """Start the MCP server using stdio transport."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
