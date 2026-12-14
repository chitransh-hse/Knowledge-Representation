import os
from pathlib import Path
from typing import Any
from dotenv import load_dotenv
from rdflib import Graph
from mcp.server.fastmcp import FastMCP

load_dotenv()
HERE = Path(__file__).resolve().parent
DEFAULT_GRAPH = HERE.parent / "output" / "authors_knowledge_graph.ttl"
GRAPH_PATH = Path(os.getenv("KG_PATH") or DEFAULT_GRAPH).expanduser()
mcp = FastMCP("American Authors SPARQL Knowledge Graph")

@mcp.tool()
def run_sparql(query: str) -> dict[str, Any]:
    """Run a read-only SPARQL SELECT query against the authors knowledge graph."""
    q = query.strip()
    upper = q.upper()
    if not upper.startswith(("SELECT", "PREFIX", "BASE")):
        return {"ok": False, "error": "Only SELECT queries are allowed."}
    forbidden = ("INSERT", "DELETE", "LOAD", "CLEAR", "CREATE", "DROP",
                 "MOVE", "COPY", "ADD", "SERVICE")
    if any(word in upper for word in forbidden):
        return {"ok": False, "error": "Prohibited SPARQL operation."}
    try:
        if not GRAPH_PATH.exists():
            raise FileNotFoundError(f"Graph not found: {GRAPH_PATH}")
        graph = Graph()
        graph.parse(str(GRAPH_PATH), format="turtle")
        result = graph.query(q)
        variables = [str(v) for v in result.vars]
        rows = [
            {variables[i]: str(row[i]) if row[i] is not None else None
             for i in range(len(variables))}
            for row in result
        ]
        return {"ok": True, "triple_count": len(graph),
                "variables": variables, "row_count": len(rows), "rows": rows}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

if __name__ == "__main__":
    mcp.run()
