# Bonus Homework 4 — KG Question Answering with a SPARQL MCP Agent

## Overview
A natural-language question-answering agent over the American Authors knowledge graph.

Workflow:
Natural-language question → Gemini generates SPARQL → MCP client calls the
`run_sparql` tool → MCP server executes the query with RDFLib → results are
sent to Gemini → natural-language answer.

## Components
- LLM: Google Gemini Developer API (API key required; free-tier availability,
  model access and quotas depend on Google's current terms).
- Agent/client: `qa_agent.py`
- MCP server/tool: `sparql_server.py`
- SPARQL engine: RDFLib
- Graph: `../output/authors_knowledge_graph.ttl`
- Vocabulary and prompts: `prompts.py`

## Vocabulary given to the LLM
Class: `ex:Author`
Properties: `rdfs:label`, `ex:birthDate`, `ex:birthPlace`, `ex:deathDate`,
`ex:occupation`, `ex:citizenship`.
Subjects are Wikidata entity URIs. Birthplace, occupation and citizenship
are literals, not linked entities. Multiple values may exist.

## Setup
Use Python 3.11+ (Python 3.12 recommended). From the project root:

```bash
python3.12 -m venv bonus_hw4/venv
source bonus_hw4/venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r bonus_hw4/requirements.txt
cp bonus_hw4/.env.example bonus_hw4/.env
```

Edit `bonus_hw4/.env` and set `GEMINI_API_KEY`. Keep `.env` private.
If the default model is unavailable to your account, set `GEMINI_MODEL` to
a Gemini model currently enabled for your API key.

## Offline graph test
Run from the project root:
```bash
python bonus_hw4/test_graph.py
```
This test checks Turtle parsing and a representative Hemingway SPARQL query.
It does not require an API key.

## Run the agent
```bash
python bonus_hw4/qa_agent.py
```
Try:
- Where was Ernest Hemingway born?
- When was Ernest Hemingway born?
- Which occupations are recorded for Ernest Hemingway?
- Which authors have citizenship recorded as United States?
- Which authors have a recorded death date?

The program prints the generated SPARQL, actual query results and final
natural-language answer. Keep actual terminal output for the submission.

## Retry and safety
The agent retries query generation/execution up to three times when a
SPARQL error occurs. The MCP tool only permits read-only SELECT queries and
rejects update operations and SERVICE. The answer prompt grounds the answer
in the returned graph results.

## Limitations
A Gemini API key and network access are required for LLM-backed operation.
Free-tier quotas and model availability are controlled by Google and can
change. The sample questions above are test suggestions, not claimed
execution results. Run the program to capture genuine results.
