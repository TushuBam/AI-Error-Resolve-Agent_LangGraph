# AI code Debugger -- Architecture

## How It Works

```
User pastes error + code snippet
        |
        v
  [understand_input] -- extracts error type, language, context
        |
        +---> [analyze_syntax]    \
        |                          |
        +---> [analyze_logic]      +--> run in PARALLEL
        |                          |
        +---> [analyze_performance] /
        |
        v
  [decide_root_cause] -- picks most likely issue
        |
        +-- QUICK FIX ------> [quick_fix]
        |
        +-- DEEP REFACTOR --> [deep_refactor]
        |
        v
  Final solution returned to user
```

## Interactive Mode

```
$ python debug_agent.py

  =======================================================
    AI ERROR DEBUGGING AGENT
  =======================================================

    Paste your error and code snippet.
    Type 'quit' to exit.

    Enter error/code > TypeError: unsupported operand...

    🔍 Analyzing...
    ⚙ Running parallel diagnostics...

    ROOT CAUSE: Syntax Error

    QUICK FIX:
    - Convert string to int before addition
    - Example fix:
        int(a) + int(b)

    Enter error/code > quit
    Goodbye!
```

## Graph Structure (Detailed)

```
                    | START |
                    +---+---+
                        |
                        v
            +-----------+-----------+
            |    understand_input   |
            |                       |
            | Extract error type    |
            | Identify language     |
            | Parse code snippet    |
            +-----------+-----------+
                        |
         PARALLEL FAN-OUT (3 analysis nodes)
         /               |               \
        v                v                v

+--------+------+ +------+---------+ +------+-------------+
| analyze_syntax| | analyze_logic | | analyze_performance |
|               | |               | |                     |
| Missing colons| | Wrong logic   | | Inefficient loops   |
| wrong indent  | | wrong cond    | | memory heavy ops    |
+--------+------+ +------+---------+ +------+-------------+

         \               |               /
          FAN-IN (wait for all 3 nodes)
                        |
                        v
        +---------------+----------------+
        |    decide_root_cause           |
        |                                |
        | Compare all 3 analyses         |
        | Select highest confidence      |
        | Output JSON:                   |
        | {issue_type, severity}         |
        +---------------+----------------+
                        |
               CONDITIONAL EDGE
              route_based_on_issue()
                   /         \
            simple issue     complex issue
             (syntax)         (logic/perf)
                 v                v

     +-----------+----+   +------+------------+
     |  quick_fix     |   | deep_refactor     |
     |                |   |                   |
     | Small fix      |   | Code redesign     |
     | Minimal change |   | Optimization      |
     | Example patch  |   | Best practices    |
     +-----------+----+   +------+------------+
                \              /
                 \            /
                  v          v
                  +----+----+
                  |   END   |
                  +---------+
```

## State Fields

```
DebugState
|
|-- user_input              <-- raw input (error + code)
|-- parsed_error            <-- extracted error message
|-- code_snippet            <-- extracted code
|
|-- syntax_analysis         <-- output of analyze_syntax
|-- logic_analysis          <-- output of analyze_logic
|-- performance_analysis    <-- output of analyze_performance
|
|-- root_cause              <-- selected issue
|-- severity                <-- LOW / MEDIUM / HIGH
|
|-- final_solution          <-- quick_fix OR deep_refactor
|-- messages                <-- accumulated logs
```

## LangGraph Concepts Used

| Concept | Where in Code | What It Does |
|---------|--------------|--------------|
| State (Pydantic) | `DebugState` class | Typed data that flows through every node |
| Nodes | `analyze_input`, `detect_language*`, etc. | Functions that read state, do one job, return updates |
| Parallel Execution | 3 edges from `detect_language` | LangGraph runs all 3 suggest nodes simultaneously |
| Fan-In | 3 edges into `decide_root_cause` | Waits for all parallel nodes to finish |
| Conditional Edge | `rroute_decision()` | Routes to quick or deep based on `deep_refactor` |
| Graph Compilation | `graph.compile()` | Turns graph definition into runnable `app` |
| Invocation | `app.invoke({...})` | Runs the graph with initial state |
| Message Accumulation | `Annotated[list, operator.add]` | Parallel nodes append without overwriting |

## Tech Stack

| Component | Purpose |
|-----------|---------|
| LangGraph | Graph orchestration -- nodes, edges, parallel, conditional |
| LangChain | OpenAI LLM wrapper (ChatOpenAI) |
| OpenAI | gpt-4o-mini -- cheap, fast, good enough for demo |
| Pydantic | State validation and type safety |
| python-dotenv | Load OPENAI_API_KEY from .env |

## File Structure

```
LangGraph_AgentFramework/
Error_Debug_Agent/
|
|-- debug_agent.py          # Main graph + interactive CLI
|-- architecture.md         # This documentation
|-- architecture.drawio     # Diagram (optional)
|
|-- nodes/
|   |-- analyze_syntax.py
|   |-- analyze_logic.py
|   |-- analyze_performance.py
|   |-- decision.py
|   |-- fixes.py
|
|-- state/
|   |-- debug_state.py
|
|-- utils/
|   |-- parser.py
|
|-- requirements.txt
|-- .env
|-- .env.example
|-- .gitignore
```
