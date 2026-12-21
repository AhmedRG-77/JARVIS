
# J.A.R.V.I.S — Project Context

## 1. Project Identity

Name: J.A.R.V.I.S
Full Name: Just A Rather Very Intelligent System
Author: AhmedRG-77
Language: Python
Platform: Windows
Python Version: 3.13.5

J.A.R.V.I.S is a personal AI assistant designed to become a powerful hybrid AI system capable of conversation, memory, voice interaction, computer automation, and intelligent task execution.

## 2. Main Vision

The long-term goal is to build a personal assistant that can:

- Communicate in Arabic and English.
- Understand natural language instructions.
- Use cloud and local AI models.
- Remember important user preferences and information.
- Control computer applications with permission.
- Read and manage files.
- Search and analyze information.
- Support voice input and output.
- Provide a futuristic desktop interface.

## 3. Development Environment

Operating System: Windows 10 Pro 64-bit

Hardware:
- CPU: Intel Core i5-3550
- RAM: 8 GB DDR3
- GPU: AMD Radeon HD 5450, 512 MB

Development Tools:
- Visual Studio Code
- PyCharm
- Python 3.13.5
- Git
- GitHub Desktop
- Node.js

Project Path:
C:\Projects\JARVIS

Virtual Environment:
C:\Projects\JARVIS\.venv

## 4. Current Architecture

The project currently uses a modular architecture.

### Core

- brain.py: Connects J.A.R.V.I.S to Google Gemini.
- personality.py: Defines the assistant personality and system instructions.
- providers.py: Defines the AI provider interface and implementations.
- model_router.py: Selects providers, handles failures, and tracks performance.
- health_monitor.py: Monitors provider health.
- router.py: Connects the assistant components and processes commands.
- logger.py: Handles application logging.

### Database

- memory.py: Stores and retrieves conversation history.
- performance.py: Stores AI provider performance statistics using SQLite.

### Main Files

- main.py: Application entry point.
- config.py: Loads application configuration and environment variables.
- requirements.txt: Python dependencies.
- .env: Private environment variables. Never share or publish this file.

## 5. Implemented Features

The following features have been implemented and tested:

1. Gemini AI integration.
2. Basic Arabic and English conversation.
3. Multiple provider architecture.
4. Provider registration and priorities.
5. Automatic provider selection.
6. Failure handling and fallback.
7. Exponential cooldown after provider failures.
8. Provider performance tracking.
9. Health monitoring.
10. SQLite persistent performance storage.
11. Conversation history storage.
12. Application logging.
13. Basic command-line interface.
14. Automated tests for provider selection, recovery, and health monitoring.

## 6. Current AI Providers

### Gemini AI
- Main cloud AI provider.
- Uses Google Gen AI SDK.
- Connected through GeminiProvider.

### Backup AI
- Currently a TestProvider.
- Returns a fixed test response.
- It is NOT a real AI model.

Do not describe the backup provider as a fully functional AI assistant.

## 7. Current Model Router

The ModelRouter currently:
- Registers multiple providers.
- Tracks success and failure counts.
- Tracks average response time.
- Selects providers based on performance and priority.
- Applies cooldown after failures.
- Saves performance data in SQLite.
- Attempts another available provider when one fails.

## 8. Known Limitations

- Gemini response time was previously around 81 seconds in one successful test.
- Timeout handling needs improvement.
- The backup provider is only a test implementation.
- Memory currently stores conversation history but does not implement intelligent long-term memory.
- Voice features are not implemented.
- Desktop automation is not implemented.
- Graphical interface is not implemented.
- Local AI integration is not implemented.

## 9. Planned Development Roadmap

### Phase 1: Core Infrastructure
- [x] Initial project structure.
- [x] Gemini integration.
- [x] Multiple provider architecture.
- [x] Model routing.
- [x] Health monitoring.
- [x] Persistent performance storage.
- [x] Logging.
- [x] Basic tests.

### Phase 2: Project Documentation and Sharing
- [x] GitHub repository.
- [x] Private repository.
- [x] README documentation.
- [ ] Complete project context documentation.
- [ ] Verify clean installation on another environment.

### Phase 3: Intelligent Memory
- Improve conversation context management.
- Introduce short-term and long-term memory.
- Store useful information with clear rules.
- Retrieve relevant information when needed.

### Phase 4: Local AI
- Evaluate lightweight local models.
- Integrate a local model runtime such as Ollama.
- Test performance on available hardware.
- Add local AI as another provider.
- Develop hybrid local/cloud routing.

### Phase 5: Voice System
- Speech recognition.
- Arabic and English speech support.
- Text-to-speech.
- Voice interaction.

### Phase 6: Computer Automation
- Open applications.
- Manage files with user permission.
- Interact with supported desktop applications.
- Execute safe system commands with confirmation when needed.

### Phase 7: Graphical Interface
- Futuristic desktop interface.
- Assistant status.
- AI provider monitoring.
- Conversation interface.
- Voice controls.

## 10. Important Development Rules

When continuing this project:

1. Preserve the existing architecture whenever possible.
2. Do not rewrite working components without a clear reason.
3. Make changes incrementally.
4. Provide the COMPLETE updated file whenever modifying code.
5. Always specify the exact file path.
6. Clearly state which files must remain untouched.
7. Test every major feature before moving forward.
8. Never expose API keys or private data.
9. Consider the available hardware before choosing local AI models.
10. Do not claim a feature is implemented until it has been tested.

## 11. Current Development Position

The project has completed its initial core infrastructure.

The current focus is:
- Preparing the repository for collaboration.
- Improving project documentation.
- Making the project portable.
- Planning local AI integration.

The next recommended development task is to finish documentation and verify that the project can be installed and launched from a clean environment.

## 12. Repository

GitHub:
https://github.com/AhmedRG-77/JARVIS

Repository visibility: Private

Default branch: main

---

This document is the technical context for J.A.R.V.I.S.

Any AI assistant or developer continuing this project should read this document and README.md before making changes.
