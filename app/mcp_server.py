"""MCP server: read-only, parameterised access to Postgres."""
import os
import psycopg
from psycopg.rows import dict_row
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("employees")

def query(employee_id: str) -> dict:
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        conn.read_only = True
        row = conn.execute("SELECT * FROM employees WHERE id = %s",
                           (employee_id.upper(),)).fetchone()
    return row or {"error": "employee not found"}

@mcp.tool()
def get_leave_balance(employee_id: str) -> dict:
    """Leave days remaining for an employee ID such as E102."""
    r = query(employee_id)
    if "error" in r:
        return r
    return {"id": r["id"], "remaining": r["leave_total"] - r["leave_used"],
            "used": r["leave_used"], "total": r["leave_total"]}

@mcp.tool()
def get_employee_profile(employee_id: str) -> dict:
    """Department, laptop and contact details for an employee ID."""
    return query(employee_id)

if __name__ == "__main__":
    mcp.run()
