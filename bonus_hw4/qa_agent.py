import asyncio
import json
import os
import re
import sys
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from prompts import SPARQL_SYSTEM_PROMPT, ANSWER_SYSTEM_PROMPT

load_dotenv()
HERE = Path(__file__).resolve().parent
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

def clean_query(text):
    text = (text or "").strip()
    text = re.sub(r"^```(?:sparql)?\\s*", "", text, flags=re.I)
    return re.sub(r"\\s*```$", "", text).strip()

def mcp_text(result):
    if getattr(result, "structuredContent", None):
        return json.dumps(result.structuredContent)
    return "\\n".join(x.text for x in (result.content or [])
                      if getattr(x, "text", None))

async def ask(question):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Set GEMINI_API_KEY in bonus_hw4/.env")
    llm = genai.Client(api_key=api_key)
    server = StdioServerParameters(
        command=sys.executable, args=[str(HERE / "sparql_server.py")],
        env={**os.environ})
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            available = await session.list_tools()
            if not any(t.name == "run_sparql" for t in available.tools):
                raise RuntimeError("MCP server did not expose run_sparql")
            query, parsed, last_error = "", {}, None
            for attempt in range(1, 4):
                prompt = (SPARQL_SYSTEM_PROMPT + "\\nQuestion: " + question)
                if last_error:
                    prompt += (f"\\nPrevious SPARQL failed: {last_error}"
                               f"\\nCorrect this query: {query}")
                response = llm.models.generate_content(
                    model=MODEL, contents=prompt,
                    config=types.GenerateContentConfig(temperature=0))
                query = clean_query(response.text)
                tool_result = await session.call_tool("run_sparql", {"query": query})
                raw = mcp_text(tool_result)
                try:
                    parsed = json.loads(raw)
                except json.JSONDecodeError:
                    parsed = {"ok": False, "error": raw}
                if parsed.get("ok"):
                    break
                last_error = parsed.get("error", "Unknown SPARQL error")
            else:
                print("SPARQL failed after 3 attempts:", last_error)
                return
            final_prompt = (ANSWER_SYSTEM_PROMPT + "\\nQuestion: " + question +
                            "\\nExecuted SPARQL: " + query +
                            "\\nQuery result: " + json.dumps(parsed))
            final = llm.models.generate_content(
                model=MODEL, contents=final_prompt,
                config=types.GenerateContentConfig(temperature=0))
            print("\\n--- SPARQL ---\\n", query)
            print("\\n--- Results ---\\n", json.dumps(parsed, indent=2))
            print("\\n--- Answer ---\\n", final.text)

def main():
    print("American Authors KG — SPARQL QA (type exit to quit)")
    while True:
        try:
            q = input("\\nQuestion> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if q.lower() in {"exit", "quit"}:
            break
        if q:
            try:
                asyncio.run(ask(q))
            except Exception as exc:
                print(f"Error: {type(exc).__name__}: {exc}")

if __name__ == "__main__":
    main()
