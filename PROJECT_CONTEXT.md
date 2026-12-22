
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
- providers.py: Defines `BaseProvider` (with `is_test_only = False`) and production provider implementations (`GeminiProvider`). Test-only doubles live in `core/tests/fakes.py`.
- model_router.py: Selects providers using recent-failure scoring and decay, handles failures and exponential cooldowns, isolates test-only providers, and persists lifetime performance statistics.
- health_monitor.py: Reports provider health using `ModelRouter.get_provider_state()` as the single source of truth, including `recent_failure_score`.
- errors.py: Defines provider error types and turns failures into clear user messages.
- router.py: Connects the assistant components, registers production providers (`Gemini AI`, `Gemini Fallback`), formats health reports (including `recent_failure_score`), and processes commands.
- logger.py: Handles application logging.
- tests/: Isolated `unittest` suite using `FakeProvider` (`is_test_only = True`), `FakeClock`, in-memory `PerformanceStore(":memory:")`, mocks, and `real_db_guard.py` SHA-256 verification.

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
7. Exponential cooldown after provider failures (15s base, 120s max).
8. Recent-failure scoring with time decay (`FAILURE_ALPHA = 0.3`, `DECAY_HALF_LIFE = 300s`, `DEGRADED_THRESHOLD = 0.4`).
9. Separation of persisted lifetime statistics from memory-only temporary failure state.
10. Production/test provider isolation (`is_test_only` guard in `ModelRouter`).
11. Health monitoring aligned with router selection (including `recent_failure_score` in both `HealthMonitor` and `JarvisRouter.get_health_report()`).
12. SQLite persistent performance storage with dependency injection for testing.
13. Conversation history storage.
14. Application logging.
15. Basic command-line interface.
16. Isolated automated `unittest` suite under `core/tests/` with SHA-256 real-database protection.

## 6. Current AI Providers

### Gemini AI
- Main production AI provider (`priority=10`).
- Uses Google Gen AI SDK.
- Connected through `GeminiProvider`.

### Test Providers
- `TestProvider` has been removed from `core/providers.py`, and `"Backup AI"` is no longer registered in `core/router.py`.
- `FakeProvider` (`core/tests/fakes.py`) is marked `is_test_only = True` and exists exclusively for automated testing.
- No local/backup AI model (such as Ollama) is integrated yet.

## 7. Current Model Router

The `ModelRouter` currently:
- Registers production providers and refuses `is_test_only` providers unless `allow_test_providers=True`.
- Supports dependency injection for `performance_store`, `allow_test_providers`, and `clock`.
- Computes a decayed recent failure score in memory (`FAILURE_ALPHA = 0.3`, `DECAY_HALF_LIFE = 300` seconds, `DEGRADED_THRESHOLD = 0.4`).
- Selects providers in order:
  1. Health tier (healthy beats degraded; degraded is still used as fallback if no healthy provider is available and not in cooldown).
  2. Priority (higher first).
  3. Average response time (faster first).
- Applies exponential cooldown after failures (`base_cooldown = 15s`, `max_cooldown = 120s`).
- Persists lifetime `success_count`, `failure_count`, and `average_response_time` in SQLite. The `consecutive_failures` column is kept only for schema compatibility and is always written as `0`.
- Keeps `consecutive_failures`, `failure_score`, `score_updated_at`, and `next_retry_time` in memory only so restarts begin cleanly.
- Exposes `get_provider_state()`, `get_failure_score()`, and `get_cooldown_remaining()` so `HealthMonitor` and provider selection always agree.
- Attempts another available provider when one fails.

## 8. Known Limitations

- Gemini response time was previously around 81 seconds in one successful test.
- Timeout handling needs improvement.
- `Gemini Fallback` (a second Gemini model, `priority=5`, same API key) answers when `Gemini AI` fails; no local AI model is integrated yet.
- Future improvement: `JarvisRouter.process()` currently persists the returned string to conversation memory even when all providers fail (`"All AI providers are currently unavailable."`).
- Memory currently stores conversation history but does not implement intelligent long-term memory.
- Voice features are not implemented.
- Desktop automation is not implemented.
- Graphical interface is not implemented.
- Local AI integration (e.g., Ollama) is not implemented.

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

The project has completed its core routing, health monitoring, provider isolation, and automated test hardening (Batches A, B, and C).

The current focus is:
- Reviewing and committing Batches B and C.
- Planning and implementing future improvements (such as avoiding saving unavailable-provider error strings to conversation memory).
- Evaluating local AI integration (e.g., Ollama) as a real secondary provider.

## 12. Repository

GitHub:
https://github.com/AhmedRG-77/JARVIS

Repository visibility: Private

Default branch: main

---

This document is the technical context for J.A.R.V.I.S.

Any AI assistant or developer continuing this project should read this document and README.md before making changes.
