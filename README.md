# MUKESH AI STUDIO 2.1

Learning prototype using NVIDIA NIM chat completions.

UI: dark NVIDIA-inspired workspace with separate Chat, Memory, Knowledge, Tools, Agent Activity and Settings pages. Memory supports add, edit and delete.

Features: bounded agent loop, SQLite chat history, user-approved persistent notes, calculator, date/time, web search, PDF/DOCX/TXT/MD upload and local keyword retrieval, planner/executor/coordinator trace, optional critic review, human-in-the-loop memory approval, single-agent/team-workflow modes, chat export.

Course mapping: implements the core exercise discussed in the NVIDIA Agentic AI course — Loop + Memory + Tools — plus lightweight demonstrations of persistent memory, human approval and agent coordination. The course's discussion of LangChain, LangGraph, CrewAI and NeMo Agent Toolkit does not mean those frameworks are mandatory for this project. This app uses transparent Python orchestration.

Windows: copy .env.example to .env, put your NVIDIA key in NVIDIA_API_KEY, then run run_windows.bat. Do not share the key or commit .env.

Deployment: set NVIDIA_API_KEY, NVIDIA_BASE_URL and NVIDIA_MODEL in host Secrets/Environment Variables. Do not upload .env.

Limitations: document retrieval is keyword-based, not vector RAG; team workflow is lightweight orchestration, not distributed agents; image/audio/video understanding is not enabled in this text-model version. API access depends on NVIDIA account/model availability.
