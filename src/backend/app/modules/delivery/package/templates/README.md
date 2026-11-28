# Your AgentForge agent

This folder contains the agent that you approved on AgentForge. It runs on your own computer with
your own AI provider key and needs no connection to AgentForge.

## What is inside

- `agent.json`: the agent configuration (instructions, sample answers, skills, handoff rules and
  API actions).
- `knowledge/`: the documents of the agent and `index.json`, the search index of their passages.
- `run_agent.py`: the program that answers questions.
- `requirements.txt`: the Python packages the program needs.
- `.env.example`: the settings you fill in.

## Install

You need Python 3.10 or newer. Open a terminal in this folder and run:

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Settings

Copy `.env.example` to `.env` and fill in the three values of any provider that offers an
OpenAI-compatible chat completions API:

- `AI_BASE_URL`: the API address of the provider, for example `https://api.openai.com/v1`.
- `AI_API_KEY`: your key for that provider. Keep it secret and never share the `.env` file.
- `AI_MODEL`: the model name, for example `gpt-4o-mini`.

## Run

Ask one question and exit:

```bash
python run_agent.py --question "When are you open?"
```

Or start a chat in the terminal, and type `exit` to stop:

```bash
python run_agent.py
```

On the first run, the program downloads the embedding model named in `knowledge/index.json`
(about 220 MB) into the `.fastembed` folder. Set `FASTEMBED_CACHE_PATH` to use another folder.
Questions are embedded on your computer; only the question, the matching passages and the agent
configuration are sent to your AI provider.

API actions call the addresses in `agent.json` over HTTPS only. Private and local addresses,
redirects and answers larger than 5 MB are refused, as on AgentForge.
