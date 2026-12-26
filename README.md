# EdgeGenAI

**Generate. Stress-Test. Discover.**

EdgeGen AI is a Python-only workspace for synthetic data generation and functional testing. Review a schema, generate reproducible inputs, run scenarios against bundled local applications, and inspect the evidence behind unexpected results.

Streamlit serves the interface. FastAPI, HTTPX, SQLAlchemy and the generation engines run inside the same Python application. No Node.js installation or separate backend process is needed.

## Quick start

Use Python 3.12 or newer. Run the commands from the project directory.

### Windows PowerShell

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe app.py
~~~

### macOS or Linux

~~~bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp -n .env.example .env
.venv/bin/python app.py
~~~

Open [http://127.0.0.1:8501](http://127.0.0.1:8501). Stop the application with Ctrl+C. The launcher binds to the local machine.

## First demonstration

1. Open **Projects** and create an E-commerce Products project.
2. In **API Workspace**, preview the template and save the reviewed schema. The project starts with its selected template already saved.
3. Open **Schema Inspector** to review field constraints or validate a JSON payload.
4. In **Data Studio**, generate 100 realistic records with seed 42. Download JSON or CSV.
5. In **Edge Lab**, generate a rules suite with the same seed. Inspect a few boundary and invalid-input scenarios.
6. Open **Execution Center**, leave seeded functional defects enabled, and run the selected cases.
7. Inspect a failed result to compare its request, expected behavior and actual response. Use **Reproduce this case** to run it again.
8. Review **Coverage Analysis** and **AI Insights**. Export the run as JSON or PDF from **Reports**.

The seeded product demo accepts prices below the documented minimum. The actual number of mismatches depends on the generated suite and selected cases. Disable seeded defects to compare against the normal local application.

## Workspace guide

| Page | Purpose |
| --- | --- |
| Overview | View real workspace totals, execution outcomes, category distribution and coverage. |
| Projects | Create, open or delete projects and their stored history. Deletion requires confirmation. |
| API Workspace | Preview templates, OpenAPI JSON/YAML, JSON Schema, sample JSON or Gemini-interpreted requirements. |
| Schema Inspector | Review constraints, edit a schema version and validate a payload. |
| Data Studio | Generate realistic or random records with a seed and browse dataset history. |
| Edge Lab | Generate rules, functional mutations, pairwise combinations or adaptive suites. |
| Test Scenarios | Browse a suite and filter scenarios by category. |
| Execution Center | Select cases, run or stop a suite, inspect evidence and reproduce a case. |
| Coverage Analysis | Compare generated and executed coverage, review gaps and run the academic experiment. |
| AI Insights | Review grouped functional mismatches and optionally request Gemini explanations. |
| Reports | Download stored datasets, suites and execution reports. |
| Settings | Check Gemini availability and local configuration guidance. |

Select the active project in the sidebar. Project history is saved in SQLite and survives application restarts.

## Configuration

Copy .env.example to .env if it does not already exist. The application loads the root .env file at startup.

| Variable | Default | Purpose |
| --- | --- | --- |
| EDGEGEN_DATABASE_URL | sqlite:///./edgegen.db | SQLAlchemy database location. |
| GEMINI_API_KEY | Empty | Enables optional Gemini features when configured. |
| GEMINI_MODEL | gemini-2.5-flash | Gemini model identifier. |

To enable Gemini, enter your key in .env and restart the application. Natural-language interpretation, hybrid suggestions and AI explanations require network access. Requests send the selected requirements, schema context or execution evidence to Google. Review that content before using the feature. Keep .env private.

Without a key, deterministic generation, execution, coverage and exports remain available. AI explanations are hypotheses that require review.

## Schema support

The generator supports objects, nested objects, arrays, strings, numbers, integers, booleans, enums and common bounds. OpenAPI imports support local references. Sample JSON supplies observed types and keys without inventing length or numeric limits.

Use standard JSON Schema dependentRequired for field-presence dependencies. The optional x-relationships extension supports comparisons between top-level fields.

~~~json
{
  "type": "object",
  "properties": {
    "start": {"type": "integer", "minimum": 1, "maximum": 20},
    "end": {"type": "integer", "minimum": 1, "maximum": 20}
  },
  "required": ["start", "end"],
  "x-relationships": [
    {"left": "start", "operator": "<=", "right": "end"}
  ]
}
~~~

Supported comparison operators are <=, <, == and !=. Complex regular expressions, recursive schemas and advanced composition may need manual adjustment. Imported schemas support generation and validation. Execution requires an unchanged bundled POST template.

## Local demonstration applications

| Application | Seeded functional behavior |
| --- | --- |
| User Management | Accepts ages below the minimum, invalid email strings and duplicate registrations. |
| E-commerce Products | Accepts prices below the minimum. |
| E-commerce Orders | Accepts quantities below the minimum. |
| Student Management | Accepts grades above the maximum. |

The normal configuration enforces the documented template. Demo application records are held in memory. Projects, schemas, datasets, runs and evidence persist in the workspace database.

## Academic evaluation

Coverage distinguishes generated scenarios from requests that were actually executed. Constraint and boundary measurements use scenario annotations. Category coverage uses applicable rule categories and generated categories.

The comparison experiment uses the same template, seed and maximum request budget for random, rule-based and optional hybrid generation. It records unique cases, duplicate rate, annotated coverage, observed mismatches and elapsed time. Hybrid results are marked unavailable when Gemini is not enabled. Small local samples and annotation-based metrics limit generalization.

## Project structure

~~~text
app.py                 Single-command launcher
ui/                    Streamlit pages and shared interface helpers
backend/
  client.py            In-process Python client and lifecycle
  main.py              FastAPI routes and orchestration
  schema.py            Parsing and validation
  generation.py        Data, edge cases, mutations and pairwise generation
  demo.py              Local demonstration applications
  execution.py         HTTPX execution and defect clustering
  analytics.py         Coverage and adaptive prioritization
  ai.py                Gemini integration
  experiment.py        Measured comparison experiments
  reports.py           JSON, CSV and PDF exports
  db.py                SQLAlchemy models and persistence
tests/                 Engine, integration and Streamlit tests
~~~

## Run tests

~~~powershell
.\.venv\Scripts\python.exe -m pytest -q
~~~

On macOS or Linux, use .venv/bin/python instead. Tests include property-based seed checks, local API execution, report exports, persistence and Streamlit workflow checks. Live Gemini calls require a configured key and are not part of the default test suite.

## Troubleshooting

- **Python or pip is unavailable** — install Python 3.12 or newer and recreate the virtual environment.
- **A module is missing** — install requirements using the same virtual environment interpreter used to launch app.py.
- **Port 8501 is occupied** — stop the other local Streamlit instance before launching EdgeGen.
- **A project is missing** — launch from the project directory and check EDGEGEN_DATABASE_URL. A different working directory can select a different SQLite file.
- **Gemini is unavailable** — check the key and model setting in .env, confirm network access, then restart the application.
- **A schema cannot generate records** — review its constraints for conflicting bounds or unsupported schema features.

JSON exports preserve Unicode. PDF output uses a standard Latin font and substitutes unsupported characters.
"# EdgeGenAI" 
