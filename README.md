
# J.A.R.V.I.S

**Just A Rather Very Intelligent System**

J.A.R.V.I.S is a personal AI assistant project built with Python. Its goal is to provide an intelligent assistant that can communicate with the user, manage AI providers, remember conversations, and eventually interact with the computer.

## Current Features

- AI conversation using Google Gemini.
- Arabic and English interaction.
- Multiple AI provider architecture with strict production/test provider isolation (`is_test_only`).
- Recent-failure scoring with time decay and automatic provider selection (health tier, priority, then response speed).
- Fallback provider mechanism and exponential cooldown handling.
- Provider health monitoring aligned with router selection (including `recent_failure_score`).
- Response time tracking.
- Persistent lifetime provider performance storage using SQLite (recent failure state is memory-only).
- Conversation history storage.
- Application logging.
- Isolated automated `unittest` suite under `core/tests/` with real-database SHA-256 guard.

## Technology Stack

- Python 3.13
- Google Gemini API
- Google Gen AI SDK
- SQLite
- python-dotenv
- Git and GitHub

## Project Structure

```text
JARVIS/
├── core/
│   ├── brain.py
│   ├── health_monitor.py
│   ├── logger.py
│   ├── model_router.py
│   ├── personality.py
│   ├── providers.py
│   ├── router.py
│   └── tests/
│       ├── __init__.py
│       ├── fakes.py
│       ├── real_db_guard.py
│       ├── router_case.py
│       ├── test_health_status.py
│       ├── test_performance_store.py
│       ├── test_provider_selection.py
│       ├── test_router_production.py
│       ├── test_router_restart_behavior.py
│       ├── test_test_provider_isolation.py
│       └── test_zz_real_database_untouched.py
├── database/
│   ├── memory.py
│   └── performance.py
├── actions/
├── voice/
├── interface/
├── logs/
├── main.py
├── config.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/AhmedRG-77/JARVIS.git
cd JARVIS
```

2. Create a virtual environment:

```bash
python -m venv .venv
```

3. Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Create a `.env` file in the project root and add your own Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Optional settings: `GEMINI_MODEL`, `GEMINI_FALLBACK_MODEL` and `GEMINI_TIMEOUT_SECONDS`.

Never publish your API key or share your `.env` file.

## Running J.A.R.V.I.S

```bash
python main.py
```

Type `exit` to shut down the application.

## Running Tests

```bash
python -m unittest discover -s core/tests -v
```

The test suite uses mocks, `FakeProvider` (`is_test_only = True`), `FakeClock`, and in-memory SQLite (`":memory:"`). Logging is disabled during test runs and `core/tests/real_db_guard.py` verifies `database/jarvis_memory.db` remains byte-for-byte unchanged.

## Current Development Status

J.A.R.V.I.S is an experimental project under active development.

The current version includes a working terminal-based assistant, Gemini integration, provider routing with recent-failure scoring and decay, production/test provider isolation, health monitoring, SQLite storage, logging, and an isolated automated test suite.

`Gemini AI` is the main production provider, and `Gemini Fallback` (another Gemini model, using the same API key) answers when it fails. The previous fake `TestProvider` backup has been removed; local AI (e.g., Ollama) is not yet integrated.

## Planned Features

- Local AI model integration.
- Hybrid local and cloud AI architecture.
- Smarter long-term memory.
- Voice recognition and speech generation.
- Desktop automation.
- File management and document understanding.
- Futuristic graphical interface.

## Security

- API keys must remain private.
- Local databases and logs should not be uploaded.
- Never commit `.env` or virtual environment files.

## Author

AhmedRG-77

Project: J.A.R.V.I.S
