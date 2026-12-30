"""Concatenate clips, write YouTube description with chapters and a merged SRT caption file."""
import pathlib
import re
import subprocess

from render import LEAD, timeline
from scenes import SCENES

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "dist"
OUT.mkdir(exist_ok=True)
NAME = "EP04_Agentic_AI_LangGraph_MCP_Multi-Agent_Orchestration_on_Azure"


def hms(sec, srt=False):
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if srt:
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
    return f"{int(m)}:{int(s):02d}" if h < 1 else f"{int(h)}:{int(m):02d}:{int(s):02d}"


def to_sec(ts):
    h, m, rest = ts.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


rows, total = timeline()
clips = sorted((ROOT / "clips").glob("*.mp4"))
assert len(clips) == len(SCENES), f"{len(clips)} clips"
(ROOT / "clips" / "list.txt").write_text("".join(f"file '{c.name}'\n" for c in clips))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(ROOT / "clips" / "list.txt"),
                "-c", "copy", "-movflags", "+faststart", str(OUT / f"{NAME}.mp4")], check=True)

GROUPS = {"code_state": "Code: LangGraph state, agents & critic loop", "code_agents": None, "code_critic": None,
          "code_mcp_server": "Code: MCP server & client in Python", "code_mcp_client": None,
          "title": "Intro: Agentic AI, LangGraph & MCP"}
chapters = []
for s, r in zip(SCENES, rows):
    label = GROUPS.get(s["id"], s["chapter"])
    if label:
        chapters.append(f"{hms(r['start'])} {label}")

cues, n = [], 1
for s, r in zip(SCENES, rows):
    srt = (ROOT / "audio" / f"{s['id']}.srt").read_text().strip()
    for block in re.split(r"\n\s*\n", srt):
        lines = block.splitlines()
        if len(lines) < 3:
            continue
        a, b = lines[1].split(" --> ")
        off = r["start"] + LEAD
        cues.append(f"{n}\n{hms(to_sec(a) + off, True)} --> {hms(to_sec(b) + off, True)}\n" + "\n".join(lines[2:]))
        n += 1
(OUT / f"{NAME}.en.srt").write_text("\n\n".join(cues) + "\n")

desc = f"""TITLE
Agentic AI, LangGraph & MCP Servers: Build a Multi-Agent System on Azure (Python) | Ep 4

DESCRIPTION
Episode 4 of Enterprise GenAI & Agentic AI on Azure. We turn the Contoso Pharma RAG assistant into a team of cooperating AI agents: a LangGraph supervisor fans out to R&D and Finance agents in parallel, calls two Python MCP servers, applies deterministic compliance policy, self-corrects with a critic loop and pauses for human approval with interrupt() before producing a cited report. Then we design the secure production architecture on Azure (Container Apps, API Management as MCP gateway, Entra ID, Key Vault, Azure OpenAI in Azure AI Foundry, AI Search, App Insights).

What you will learn
- What an AI agent is, and when NOT to use one
- Agent patterns: ReAct, plan-and-execute, reflection/critic, router, supervisor, hierarchical, parallel, human-in-the-loop
- LangGraph: StateGraph, reducers, conditional edges, Send, Command, checkpointers, interrupt/resume
- MCP: host/client/server, tools, resources, prompts, stdio vs streamable HTTP, MCP vs function calling
- Building MCP servers with the official MCP Python SDK v2 (MCPServer)
- Security, reliability and cost guardrails for agents; framework landscape (Microsoft Agent Framework, Semantic Kernel, AutoGen, LlamaIndex, Azure AI Foundry Agent Service)

Tested with: Python 3.12, langgraph 1.3.6, mcp 2.4.1. All data is synthetic (fictional Contoso Pharma).

CHAPTERS
{chr(10).join(chapters)}

Like the video if it helped, subscribe and turn on notifications for the rest of the series, and tell me in the comments which agent pattern you are building.

#AgenticAI #LangGraph #MCP #ModelContextProtocol #AzureOpenAI #AzureAIFoundry #MultiAgent #GenAI #Python #Azure

TAGS
agentic ai, langgraph, model context protocol, mcp server python, multi-agent system, azure openai, azure ai foundry, langgraph tutorial, mcp tutorial, ai agents python, supervisor agent, human in the loop, enterprise ai architecture, pharma ai, genai on azure

THUMBNAIL: thumbnail_ep04.png (1280x720)   CAPTIONS: {NAME}.en.srt   LENGTH: {hms(total)}
"""
(OUT / "youtube_metadata.txt").write_text(desc)
print(desc[:200], "...\nchapters:", len(chapters), "cues:", n - 1, "total", hms(total))
