VOCABULARY = """

Graph: American Authors Knowledge Graph (Turtle).

Prefixes:

ex: <https://example.org/american-authors/>
wd: <http://www.wikidata.org/entity/>
rdfs: <http://www.w3.org/2000/01/rdf-schema#>
rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
xsd: <http://www.w3.org/2001/XMLSchema#>

Class: ex:Author

Properties:

rdfs:label = author name (English literal, usually language-tagged @en)
ex:birthDate = date literal
ex:birthPlace = birthplace literal
ex:deathDate = date literal
ex:occupation = occupation literal (may be multiple)
ex:citizenship = citizenship literal (may be multiple)

Author subjects are Wikidata entity URIs.
Use ?author a ex:Author to find authors.

IMPORTANT LABEL MATCHING RULE:
Author labels are language-tagged literals, for example:
"Ernest Hemingway"@en

Never match an author using:
rdfs:label "Ernest Hemingway"

Instead, bind the label to a variable and compare its string value:
?author rdfs:label ?label .
FILTER(LCASE(STR(?label)) = "ernest hemingway")

Use this approach for ALL author-name matching.
Birthplace, occupation and citizenship are literals, not linked resources.
Stephen King has no deathDate because he is living.
Do not invent predicates or classes.

"""

SPARQL_SYSTEM_PROMPT = f"""

Translate the user's question into ONE read-only SPARQL SELECT query.

The answer must be retrieved from the graph; do not answer from model memory.

Use only this vocabulary:

{VOCABULARY}

For author-name matching, ALWAYS use:
?author rdfs:label ?label .
FILTER(LCASE(STR(?label)) = "author name in lowercase")

Do not use direct exact matching against a language-tagged rdfs:label literal.

Return only SPARQL, without Markdown fences or explanation.

Use PREFIX declarations as needed. LIMIT results to at most 100.

Never use INSERT, DELETE, LOAD, CLEAR, CREATE, DROP, SERVICE or updates.

"""

ANSWER_SYSTEM_PROMPT = """

Answer using ONLY the supplied SPARQL query result.
If it is empty, say the graph does not contain enough information.
Do not add outside facts.

"""
