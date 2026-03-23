# AI code Debugger -- Learn LangGraph Step by Step

A beginner-friendly project to learn the LangGraph framework by building a code issue check system.

---

## Understanding LangGraph Through the Tiffin Box Analogy

Before diving into code, let us understand how LangGraph works using the **Tiffin Box** (Indian lunch box) analogy.

A tiffin box has multiple compartments. Imagine a kitchen where 3 cooks prepare different compartments at the same time (parallel), a supervisor checks the quality (conditional), and either packs it for delivery or sends it back for fixing.

LangGraph works the same way -- but instead of food, we pass **data (state)** through **nodes (functions)** connected by **edges (arrows)**.

```
    THE TIFFIN BOX ANALOGY FOR LANGGRAPH
    =====================================

    Think of LangGraph as a kitchen assembly line:

    +----------------------------------------------------------+
    |                                                          |
    |   TIFFIN BOX = STATE (Pydantic Model)                   |
    |   The box travels through the kitchen.                   |
    |   Each station fills one compartment.                    |
    |                                                          |
    |   +-------------+  +-------------+  +-------------+     |
    |   | Compartment |  | Compartment |  | Compartment |     |
    |   |   (rice)    |  |   (curry)   |  |   (salad)   |     |
    |   +-------------+  +-------------+  +-------------+     |
    |                                                          |
    +----------------------------------------------------------+

    NODES = Kitchen Stations (each does one job)
    EDGES = Conveyor belts connecting stations
    PARALLEL NODES = Multiple cooks working at the same time
    CONDITIONAL EDGE = Supervisor deciding: "Pack it or fix it?"

    How data flows:

    [Customer Order]                         <-- START node
          |
          v
    +-----------+
    | Take Order|                            <-- Node 1
    +-----------+
          |
     _____|_____________________
    |            |              |
    v            v              v
  +------+   +-------+   +-------+
  | Rice |   | Curry |   | Salad |           <-- Parallel Nodes
  +------+   +-------+   +-------+              (Fan-Out)
    |            |              |
    |____________|______________|
                 |
                 v                               (Fan-In)
         +--------------+
         | Quality Check|                    <-- Decision Node
         +--------------+
                 |
           ______|______
          |             |
     [PASS]         [FAIL]                   <-- Conditional Edge
          |             |
          v             v
    +----------+   +----------+
    |  Pack    |   |   Fix    |--+
    |  Tiffin  |   |   Meal   |  |
    +----------+   +----------+  |
          |             |        |
          v             +--------+           <-- Loop (retry)
        [END]


    KEY LANGGRAPH CONCEPTS:
    -----------------------
    1. STATE    = The tiffin box itself (holds all data)
    2. NODE     = A kitchen station (a function that does one thing)
    3. EDGE     = A conveyor belt (connects one node to the next)
    4. PARALLEL = Multiple stations working at the same time
    5. FAN-IN   = Waiting for all parallel stations to finish
    6. CONDITIONAL EDGE = A supervisor deciding the next step
```

---

## Our Project: AI code Debugger

Now we apply the same pattern to a real use case. A pharmacist enters a code and error, and the system runs parallel checks, then makes a decision.

```
      ERROR DEBUGGING GRAPH ARCHITECTURE
    ===================================

              +------------------+
              |      START       |
              +--------+---------+
                       |
              +--------v---------+
              | understand_input |
              +--------+---------+
                       |
          _____________|_________________
         |             |                |
         v             v                v

  +-------------+  +-------------+  +------------------+
  | analyze     |  | analyze     |  | analyze          |
  | syntax      |  | logic       |  | performance      |
  +-------------+  +-------------+  +------------------+

         |             |                |
         |_____________|________________|
                       |
              +--------v---------+
              | decide_root_cause|
              +--------+---------+
                       |
                 ______|______
                |             |

          [QUICK FIX]     [DEEP REFACTOR]

                |             |
         +------+-----+ +-----+--------+
         | quick_fix  | | deep_refactor|
         +------+-----+ +------+-------+
                |              |
                v              v
              [END]          [END]
```

---

## How LangGraph State Works

```
User pastes error message + code
        |
        v
  [understand_input] -- extracts error and code
        |
        +---> [analyze_syntax]     \
        |                            |
        +---> [analyze_logic]       +--> PARALLEL EXECUTION
        |                            |
        +---> [analyze_performance] /
        |
        v
  [decide_root_cause] -- selects main issue
        |
        +-- SIMPLE ISSUE --> [quick_fix]
        |
        +-- COMPLEX ISSUE --> [deep_refactor]
        |
        v
  Final solution returned
```

---

## Setup and Run

### Prerequisites
- Python 3.10 or higher
- An OpenAI API key

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/NisargKadam/langgraph_framework.git
cd langgraph_framework

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your API key
cp .env.example .env
# Edit .env and add your OpenAI API key

# 5. Run the inventory check
python Agentic AI Code Debugger.py
```

### Expected Output

```
============================================================
  AI ERROR DEBUGGING AGENT
============================================================

Enter error/code > TypeError: unsupported operand...

--- Understanding input ---
--- Running parallel analysis ---

Syntax issue: Type mismatch
Logic issue: Wrong handling
Performance: OK

--- Decision ---
ROOT CAUSE: Syntax Error

--- Fix Suggestion ---
Convert both variables to same type:

Example:
    a = int(a)
    b = int(b)
    print(a + b)

------------------------------------------------------------
MESSAGE LOG
------------------------------------------------------------
[understand_input] Done
[analyze_syntax] Done
[analyze_logic] Done
[analyze_performance] Done
[decision] Root cause selected
[quick_fix] Generated
```




---

## Key Takeaways for Beginners

1. **State is just a data class** -- Define what data your graph needs using Pydantic fields with defaults.

2. **Nodes are just functions** -- Each function takes state, does one thing, returns a dict of updated fields.

3. **Parallel is automatic** -- Add multiple edges from one node to many, and LangGraph runs them in parallel.

4. **Conditional edges need a routing function** -- Write a function that returns a string key, map keys to node names.

5. **The graph is just a flowchart** -- You define it in code the same way you would draw it on paper.
