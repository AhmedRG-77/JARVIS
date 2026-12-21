
# J.A.R.V.I.S

**Just A Rather Very Intelligent System**

J.A.R.V.I.S is a personal AI assistant project built with Python. Its goal is to provide an intelligent assistant that can communicate with the user, manage AI providers, remember conversations, and eventually interact with the computer.

## Current Features

- AI conversation using Google Gemini.
- Arabic and English interaction.
- Multiple AI provider architecture.
- Automatic provider selection.
- Fallback provider mechanism.
- Provider health monitoring.
- Response time tracking.
- Persistent provider performance storage using SQLite.
- Conversation history storage.
- Application logging.
- Basic automated tests for core components.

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

Never publish your API key or share your `.env` file.

## Running J.A.R.V.I.S

```bash
python main.py
```

Type `exit` to shut down the application.

## Current Development Status

J.A.R.V.I.S is an experimental project under active development.

The current version includes a working terminal-based assistant, Gemini integration, provider routing, health monitoring, SQLite storage, and logging.

The backup provider is currently a test provider and is not a fully functional AI model.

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
