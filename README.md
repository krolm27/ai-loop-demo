# AI Agent with Local Tool Execution

An implementation of an AI agent that can interact with your local file system and execute shell commands using LLM tool-calling capabilities. This agent uses an agentic loop to process user queries, decide which tools to use, execute them, and observe the results to continue the conversation until a final response is reached.

## Features

- **Agentic Loop**: Automatically handles multi-step reasoning and tool-calling sequences.
- **File System Access**:
  - `Read`: Read the contents of any file on your system.
  - `Write`: Write content to a specified file.
- **System Integration**:
  - `Bash`: Execute arbitrary shell commands directly on your machine.
- **OpenAI-Compatible**: Works with any provider supporting the OpenAI API format (e.g., OpenRouter, OpenAI, Anthropic via proxies).

## Prerequisites

- Python 3.x
- An OpenAI-compatible model like local gemma or API key (e.g., from [OpenRouter](https://openrouter.ai/)).

## Setup

1.  **Install Dependencies**:
    The recommended way is to use `uv`:
    ```bash
    uv sync
    ```
    Alternatively, you can use `pip`:
    ```bash
    pip install openai httpx
    ```

2.  **Configure Environment Variables**:
    Set the following environment variables to configure the agent:

    | Variable | Description | Default |
    |----------|-------------|---------|
    | `OPENROUTER_API_KEY` | Your API key for the LLM provider. | *Required* |
    | `OPENROUTER_BASE_URL` | The base URL for the API provider. | `https://openrouter.ai/api/v1` |
    | `AI_MODEL` | The model to use for the agent. | `anthropic/claude-haiku-4.5` |
    | `SAFE_MODE` | the agent will prompt for confirmation before running bash commands. You can override it | `false` |

    Example for Unix/macOS:
    ```bash
    export OPENROTE_API_KEY="your_api_key_here"
    ```

## Usage

Run the agent by passing a prompt via the `-p` (prompt) argument:

```bash
python -m app.main -p "Read the contents of README.md and summarize it."
```

## ⚠ Security Warning

**This agent can execute arbitrary shell commands on your system.**
