# =============================================================================
# Mental Wellness Practice Suggester -- A LangGraph Learning Project
# =============================================================================
#
# This project teaches you how LangGraph works by building a mental wellness
# assistant that suggests personalized calming practices.
#
# WHAT THIS DOES:
# A user enters how they are feeling (e.g. "I feel stressed", "I can't sleep",
# "I feel anxious and overwhelmed"). The system runs 3 suggestion engines in
# PARALLEL (breathing, mindfulness, movement), then a decision node picks the
# best approach and routes to either a QUICK practice (under 5 minutes) or a
# DEEPER session (10-15 minutes) based on severity.
#
# LANGGRAPH CONCEPTS COVERED:
# 1. State Management (Pydantic) -- user feeling flows through the graph
# 2. Nodes -- each function does one job (suggest breathing, mindfulness, etc.)
# 3. Parallel Execution -- 3 suggestion nodes run at the same time
# 4. Fan-in -- waiting for all 3 suggestions before picking the best
# 5. Conditional Edges -- routing to quick vs deep based on severity
# 6. Graph Compilation -- turning the graph definition into a runnable app
#
# GRAPH STRUCTURE:
#
#   START
#     |
#   understand_mood
#     |
#     +---> suggest_breathing --------+
#     |                               |
#     +---> suggest_mindfulness ------+---> pick_best_practice
#     |                               |         |
#     +---> suggest_movement ---------+    (conditional)
#                                        /          \
#                                   quick?         deep?
#                                     |               |
#                               quick_practice   deep_practice
#                                     |               |
#                                    END             END
#
# HOW TO RUN:
#   python mental_wellness_graph.py
#
# DEPENDENCIES (same as requirements.txt):
#   langgraph, langchain-openai, python-dotenv, pydantic
#
# =============================================================================

import sys
import operator
import json
from typing import Annotated

from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

sys.stdout.reconfigure(encoding="utf-8")
load_dotenv()


class DebugState(BaseModel):
    code: str = ""
    error: str = ""
    syntax_analysis: str = ""
    logic_analysis: str = ""
    performance_analysis: str = ""
    language: list = []
    needs_refactor: bool = False
    reason: str = ""
    final_output: str = ""
    messages: Annotated[list, operator.add] = [] 

# -------------------------------
# LLM
# -------------------------------
llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

# -------------------------------
# NODES
# -------------------------------

def analyze_input(state: DebugState) -> dict:
    return {
        "messages": [f"[INPUT RECEIVED] Error + Code captured"]
    }

#Langauge deteection agent
def detect_language(state: DebugState) -> dict:
    response = llm.invoke(
        f"Detect programming language of code if code is empty that time give the solution of following language like 'python','java', 'javascript','.NET':\n\n{state.code}"
    )
    return {
        "language": [response.content.strip()],
        "messages": [f"[language] detected:{response.content.strip()}"]
    }
# Syntax Agent
def analyze_syntax(state: DebugState) -> dict:
    response = llm.invoke(
        f"Analyze syntax issues in this code:\n\n{state.code}\n\nError:\n{state.error}"
    )
    return {
        "syntax_analysis": response.content,
        "messages": ["[syntax] done"]
    }

# Logic Agent
def analyze_logic(state: DebugState) -> dict:
    response = llm.invoke(
        f"Analyze logical errors in code:\n\n{state.code}\n\nError:\n{state.error}"
    )
    return {
        "logic_analysis": response.content,
        "messages": ["[logic] done"]
    }

# Performance Agent
def analyze_performance(state: DebugState) -> dict:
    response = llm.invoke(
        f"Analyze performance issues in this code:\n\n{state.code}"
    )
    return {
        "performance_analysis": response.content,
        "messages": ["[performance] done"]
    }

# -------------------------------
# DECISION NODE
# -------------------------------
def decide_root_cause(state: DebugState) -> dict:
    response = llm.invoke(
        f"""
        You are a debugging decision system.

        Laugnages Detected:
        {', '.join(state.language)}

        SYNTAX:
        {state.syntax_analysis}

        LOGIC:
        {state.logic_analysis}

        PERFORMANCE:
        {state.performance_analysis}

        Decide:
        - "quick_fix" if minor issue
        - "deep_refactor" if major issue

        Return JSON ONLY:
        {{"needs_refactor": true/false, "reason": "give a one-line reason"}}
        """
    )

    try:
        result = json.loads(response.content)
        return {
            "needs_refactor": result["needs_refactor"],
            "reason": result["reason"],
            "messages": [f"[decision] refactor={result['needs_refactor']}"],
            "messages": [f"[Reason]:{result['reason']}"]
        }
    except:
        return {
            "needs_refactor": False,
            "reason": "Default quick fix",
            "messages": ["[decision] fallback"]
        }

# -------------------------------
# FINAL NODES
# -------------------------------

def quick_fix(state: DebugState) -> dict:
    response = llm.invoke(
        f"""
        Provide minimal fix for this issue:

        Code:
        {state.code}

        Error:
        {state.error}
        """
    )
    return {
        "final_output": f"✅ QUICK FIX\n{'='*40}\n{response.content}",
        "messages": ["[quick_fix] done"]
    }

def deep_refactor(state: DebugState) -> dict:
    response = llm.invoke(
        f"""
        Completely refactor this code for correctness and performance:

        Code:
        {state.code}

        Error:
        {state.error}
        """
    )
    return {
        "final_output": f"🔧 DEEP REFACTOR\n{'='*40}\n{response.content}",
        "messages": ["[refactor] done"]
    }

# -------------------------------
# ROUTING
# -------------------------------
def route_decision(state: DebugState) -> str:
    return "deep" if state.needs_refactor else "quick"

# -------------------------------
# GRAPH
# -------------------------------
graph = StateGraph(DebugState)

graph.add_node("detect_language", detect_language)
graph.add_node("input", analyze_input)
graph.add_node("syntax", analyze_syntax)
graph.add_node("logic", analyze_logic)
graph.add_node("performance", analyze_performance)
graph.add_node("decision", decide_root_cause)
graph.add_node("quick_fix", quick_fix)
graph.add_node("refactor", deep_refactor)

graph.add_edge(START, "input")

# Parallel execution

graph.add_edge( "input","detect_language")

graph.add_edge("detect_language", "syntax")
graph.add_edge("detect_language", "logic")
graph.add_edge("detect_language", "performance")

# Fan-in
graph.add_edge("syntax", "decision")
graph.add_edge("logic", "decision")
graph.add_edge("performance", "decision")

# Conditional routing
graph.add_conditional_edges(
    "decision",
    route_decision,
    {
        "quick": "quick_fix",
        "deep": "refactor"
    }
)

graph.add_edge("quick_fix", END)
graph.add_edge("refactor", END)

app = graph.compile()

# -------------------------------
# RUN FUNCTION
# -------------------------------
def run_debugger(code: str, error: str):
    print("=" * 60)
    print("AGENTIC AI DEBUGGER")
    print("=" * 60)

    result = app.invoke({
        "code": code,
        "error": error,
        "messages": []
    })

    print("\n" + "=" * 60)
    print("FINAL RESULT")
    print("=" * 60)
    print(result["final_output"])

    print("\nLOGS:")
    for msg in result["messages"]:
        print(" ", msg)

    return result

# -------------------------------
# RUNTIME INPUT
# -------------------------------
def multiline_input(prompt):
    print(prompt)
    print("(Press ENTER twice to finish)\n")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    return "\n".join(lines)


if __name__ == "__main__":
    while True:
        print("\n" + "=" * 60)
        print("Paste your CODE and ERROR (type 'exit' to quit)")
        print("=" * 60)

        code = multiline_input("Enter CODE:")

        if code.lower() == "exit":
            break

        error = multiline_input("Enter ERROR:")

        run_debugger(code, error)