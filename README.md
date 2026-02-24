# Student Simulator

An AI-powered student simulator that generates realistic oral exam responses based on configurable mastery levels across probability concepts, paired with an adaptive questioning policy that adjusts follow-up questions in real time based on student performance.

Built as a full-stack application with a Flask REST API, React frontend, and GPT-4 at its core.

---

## Project Overview

### What It Does

This system simulates a student being orally examined on probability topics. Given a set of mastery levels (one per concept category), the simulator generates authentic student responses — complete with natural speech patterns, appropriate confidence levels, and knowledge gaps that reflect those mastery levels.

A separate **Questioning Policy** analyzes each response and intelligently selects the next question: harder, simpler, or clarifying, depending on the student's demonstrated understanding and confidence.

### Architecture

```
┌─────────────────────────────────────────────┐
│              Web Application                 │
│         (Flask + React Frontend)             │
└──────────────────────┬──────────────────────┘
                       │
          ┌────────────┴────────────┐
          │                         │
┌─────────▼──────────┐   ┌─────────▼──────────┐
│  StudentSimulator   │   │  QuestioningPolicy  │
│                     │   │                     │
│ • Builds persona    │   │ • Analyzes response │
│   from mastery      │   │ • Scores correctness│
│   levels            │   │   & confidence      │
│ • GPT-4 generates   │   │ • Selects next      │
│   realistic oral    │   │   question type     │
│   exam response     │   │ • Generates follow- │
└─────────────────────┘   │   up question       │
                          └─────────────────────┘
                                    │
                          ┌─────────▼──────────┐
                          │    questions.json   │
                          │  (Question Bank)    │
                          │  Easy / Median /    │
                          │  Difficult per      │
                          │  topic              │
                          └─────────────────────┘
```

### Core Components

| File | Description |
|------|-------------|
| `student_simulator.py` | Generates realistic student responses using GPT-4, parameterized by mastery levels |
| `questioning_policy.py` | Analyzes student responses and selects adaptive follow-up questions |
| `openai_client.py` | Singleton OpenAI client shared across components |
| `app.py` | Flask REST API backend |
| `run_app.py` | Convenience startup script |
| `data/questions.json` | Question bank with Easy / Median / Difficult questions across 4 topics |
| `frontend/index.html` | React-based web interface |
| `examples/example_usage.py` | Demonstrates StudentSimulator with different mastery profiles |
| `examples/integrated_example.py` | End-to-end demo of the full adaptive questioning pipeline |

### Concept Categories

The simulator tracks mastery across four probability concept categories:

| Index | Category | Topics Covered |
|-------|----------|----------------|
| 0 | **Foundations of Probability** | Sample space, events, equally likely outcomes |
| 1 | **Core Rules and Relationships** | Axioms, complement rule, independence, mutual exclusivity |
| 2 | **Conditional and Compositional Rules** | Conditional probability, chain rule, LOTP, inclusion-exclusion |
| 3 | **Bayes' Theorem** | Basic definition, medical testing, AI/LLM applications |

---

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure OpenAI API Key

Create a `.env` file in the project directory:

```
OPENAI_API_KEY=your_openai_api_key_here
```

Get your API key from [platform.openai.com/api-keys](https://platform.openai.com/api-keys).

### 3. Run the Application

```bash
python run_app.py
```

Then open your browser to **http://localhost:5000**.

Alternatively, start the Flask server directly:

```bash
python app.py
```

---

## Web Application

### Question Modes

**Random Question** — Pick any question from the bank at random across all topics and difficulties.

**Select Question** — Choose a specific topic and difficulty level from dropdowns.

**Oral Exam** — Question follow up mode: based on student's response, the system will ask appropriate follow up questions. 

### Mastery Level Controls

Use the sliders (0–100%) to configure the simulated student's knowledge:

- **High mastery (80–100%)** → Confident, accurate, detailed responses
- **Low mastery (0–40%)** → Uncertain, error-prone, hesitant responses
- **Mixed mastery** → Strong in some areas, weak in others — responses reflect exactly which concepts are being tested

---

## Scripts

### `examples/example_usage.py` — StudentSimulator Demo

Demonstrates how mastery levels affect student responses on two sample questions.

```bash
python examples/example_usage.py
```

### `examples/integrated_example.py` — Full Pipeline Demo

Demonstrates the complete adaptive questioning loop: student response generation → scoring → follow-up question selection, across multiple conversation turns. Supports interactive topic/mastery selection or non-interactive mode.

```bash
# Interactive mode
python examples/integrated_example.py

# Non-interactive mode (uses defaults)
python examples/integrated_example.py --non-interactive
```

---

## Adaptive Questioning Logic

### Overview

After each student response, the system runs a two-step process:

1. **Analysis** — GPT-4 scores the response on two dimensions (0–100 each):
   - **Correctness**: How accurate is the answer?
   - **Confidence**: How confident does the student appear?

2. **Policy** — A rule-based decision selects the next question type, then generates the question either from the question bank or via GPT-4.

### Decision Logic

```
IF correctness > 50% AND confidence > 50%
    → HARDER question  (difficulty moves up)

ELIF correctness ≥ 50% AND confidence ≤ 50%
    → CLARIFYING question  (difficulty stays same)

ELSE
    → SIMPLER question  (difficulty moves down)
```

### Decision Matrix

```
                    Confidence
                  ≤ 50%    > 50%
Correctness ≤ 50%  SIMPLER  SIMPLER
            > 50%  CLARIFY  HARDER
```

### Question Types

**HARDER** — Challenges students who demonstrate both correctness and confidence. Increases complexity, requires multi-step reasoning or advanced applications.

**CLARIFYING** — Probes students who have some understanding but appear uncertain. Asks them to explain their reasoning, walk through steps, or elaborate on specific parts of their response.

**SIMPLER** — Supports struggling students by stepping back to foundational concepts. Uses more accessible language and concrete examples.

### Question Generation

For each question type, the system:
1. First looks for an unused question in `questions.json` at the current difficulty level
2. Falls back to GPT-4 generation if the bank is exhausted, using the student's specific response as context to generate a targeted, non-repetitive follow-up

---

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/categories` | GET | Get all concept categories |
| `/api/questions/list` | GET | Get all questions organized by topic and difficulty |
| `/api/questions/random` | POST | Get a random question and simulated student response |
| `/api/questions/select` | POST | Get a specific question by topic and difficulty |
| `/api/adaptive-exam/start` | POST | Pick a random topic + median question, return first student response |
| `/api/adaptive-exam/next` | POST | Analyze last response via QuestioningPolicy; return analysis + next question + next student response |

All `POST` endpoints accept `mastery_levels` (array of 4 integers, 0–100).

`/api/adaptive-exam/start` also accepts `total_turns` (integer, default `3`).
`/api/adaptive-exam/next` accepts `topic`, `question`, and `student_response` alongside `mastery_levels`.

---

## Troubleshooting

**`OPENAI_API_KEY not found`** — Create a `.env` file with your key, or export it as an environment variable.

**`Failed to initialize OpenAI client`** — Verify your API key is valid and your account has available credits.

**Questions not loading** — Ensure `questions.json` exists in the project root and is valid JSON.

**Frontend not loading** — Make sure Flask is running on port 5000. Check the browser console for errors.
