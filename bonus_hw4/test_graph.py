from pathlib import Path
from rdflib import Graph

graph_path = Path(__file__).resolve().parent.parent / "output" / "authors_knowledge_graph.ttl"
if not graph_path.exists():
    raise SystemExit(f"Graph not found: {graph_path}")
g = Graph()
g.parse(str(graph_path), format="turtle")
print("Turtle parsing: SUCCESS")
print("Triple count:", len(g))
query = """
PREFIX ex: <https://example.org/american-authors/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?birthDate ?birthPlace WHERE {
  ?author a ex:Author ;
          rdfs:label "Ernest Hemingway"@en ;
          ex:birthDate ?birthDate ;
          ex:birthPlace ?birthPlace .
}
"""
rows = list(g.query(query))
print("Hemingway query rows:", len(rows))
for date, place in rows:
    print("Birth date:", date)
    print("Birthplace:", place)
