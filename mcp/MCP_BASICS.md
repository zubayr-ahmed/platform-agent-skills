# MCP Basics: What It Is, How to Set It Up, and How to Deploy It

New to MCP? Start here. This guide explains how MCP (Model Context Protocol) works from scratch, using [`tf-module-scaffolder`](./tf-module-scaffolder/) as the concrete example.

---

## 1. What is MCP in plain English?

An AI assistant (Gemini CLI, Claude Code, Antigravity, Cursor) is good at reading and writing text, but on its own it cannot safely talk to your internal tools, GitHub orgs, or cloud APIs.

**MCP (Model Context Protocol)** is a standard way to plug tools into an AI assistant—like USB-C for AI.

- **You write an MCP server once** (a small program that exposes specific actions, called **tools**).
- **Any MCP-compatible AI client** can connect to it and use those tools when you chat.

> [!IMPORTANT]
> **You do not type commands into an MCP server directly.**
> You talk to your AI assistant in plain English. The AI assistant calls your MCP server behind the scenes, reads the structured response, and replies to you.

---

## 2. The two sides: Client vs. Server

```mermaid
flowchart LR
  U[You] -->|Plain English| C[MCP Client<br/>Gemini CLI / Antigravity / Claude]
  C -->|MCP protocol<br/>JSON messages| S[MCP Server<br/>tf-module-scaffolder]
  S -->|git / HTTPS| E[External Systems<br/>GitHub, Terraform module]
```

- **MCP Client:** The app you chat in (Gemini CLI, Antigravity, Claude Code, Cursor). It decides *when* to call a tool and asks for your approval when needed.
- **MCP Server:** Your program (`tf-module-scaffolder`). It does the actual work (reading the Terraform module, validating inputs, creating a GitHub repo) and returns structured JSON.

### Why each AI app needs its own setup

Every AI client keeps its own list of MCP servers. Registering a server in **Gemini CLI** (`gemini mcp add ...`) only tells Gemini CLI about it—**Antigravity**, **Claude Code**, and **Cursor** will not see it until you register it in their settings too.

---

## 3. What happens when you send a message

Suppose you open Gemini CLI (where `tf-module-scaffolder` is connected) and type:

> *"List the Terraform modules the scaffolder supports."*

Behind the scenes:

1. **Startup:** Gemini CLI reads its config, starts `tf-module-scaffolder`, and asks: *"What tools do you have?"*
2. **Discovery:** The server replies with its 6 tools (`list_modules`, `get_module_spec`, `get_example`, `validate_config_tool`, `preview_repo`, `create_repo`) and their descriptions.
3. **Tool call:** The AI sees that `list_modules` matches your question and sends a request to run it.
4. **Execution:** Your Python code runs `list_modules()`, queries the module repo's git tags, and returns JSON.
5. **Answer:** The AI reads that JSON and formats a human-readable answer for you.

---

## 4. Two ways an MCP server can run (Transports)

MCP servers communicate in one of two ways:

| Mode | How it runs | Best for | What `tf-module-scaffolder` uses |
| --- | --- | --- | --- |
| **Local (`stdio`)** | The AI client launches your program directly on your computer and talks to it over stdin/stdout. No port, no URL. | Personal use, local dev, tools using local credentials. | **Yes (default today)** |
| **Remote (`Streamable HTTP`)** | You host your server as a web service (e.g., Cloud Run, Kubernetes, a VM) at an HTTPS URL like `https://mcp.company.com/mcp`. | Sharing one server across a whole team without local installs. | Not enabled yet (requires small code + auth changes; see Section 6) |

---

## 5. Setting up a local (`stdio`) MCP server

Every local MCP server needs the same **3 things**:

1. **An executable command** on your machine (for example, `/path/to/.venv/bin/tf-module-scaffolder`).
2. **Environment variables** the server needs (for example, `GITHUB_TOKEN`).
3. **An entry in the AI client you plan to chat in:**

| AI Client | Where you register it | How to verify |
| --- | --- | --- |
| **Gemini CLI** | `gemini mcp add --scope user -e GITHUB_TOKEN=... <name> <command>` (writes `~/.gemini/settings.json`) | `gemini mcp list` or `/mcp` in chat |
| **Claude Code** | `claude mcp add <name> -e GITHUB_TOKEN=... -- <command>` | `claude mcp list` or `/mcp` in chat |
| **Antigravity** | Add under `"mcpServers"` in `~/.gemini/config/mcp_config.json`, then start a new session | **Additional Options (...) → MCP Servers** |
| **Cursor** | Add under `"mcpServers"` in `~/.cursor/mcp.json` (or **Cursor Settings → Tools & MCP → New MCP Server**) | Green indicator in **Cursor Settings → Tools & MCP** |

For the exact copy-paste commands for `tf-module-scaffolder`, see [HOWTO.md](./tf-module-scaffolder/HOWTO.md).

---

## 6. How to deploy & share an MCP server you created

"Deploying" an MCP server depends on how many people will use it. Start with the simplest option that fits.

### Option A: Share as a local install (still `stdio`)

Best when only a few engineers use it or each user needs their own credentials.

- **How it works:** Teammates clone the repo (or install it from an internal Python package index with `pip` / `uvx`), set their own `GITHUB_TOKEN`, and register the command in their AI client.
- **Pros:** No cloud infrastructure, no server to maintain, each user acts under their own GitHub identity.
- **Cons:** Teammates must install Python and pull updates themselves.

### Option B: Package as a Docker container (still `stdio`)

Best when you want teammates to run it locally without dealing with Python versions or virtualenvs.

- **How it works:** Build a small Docker image whose entrypoint is `tf-module-scaffolder`. Each user registers `docker` as the command in their AI client:
  ```json
  {
    "mcpServers": {
      "tf-module-scaffolder": {
        "command": "docker",
        "args": ["run", "-i", "--rm", "-e", "GITHUB_TOKEN", "your-registry/tf-module-scaffolder:v1"],
        "env": { "GITHUB_TOKEN": "<your-token>" }
      }
    }
  }
  ```
  Notice `-i` (interactive stdin) and `--rm` (clean up after exit).
- **Pros:** Identical environment on every laptop; easy version upgrades.
- **Cons:** Users need Docker running locally.

### Option C: Host it remotely as an HTTP service (e.g., Google Cloud Run)

Best when you want an entire org to connect with just a URL and zero local setup.

1. **Switch the transport in code:** In `server.py`, FastMCP defaults to `stdio`. To serve over HTTP instead:
   ```python
   # Instead of mcp.run() (which uses stdio):
   mcp.run(transport="streamable-http")
   ```
   Configure host/port (`0.0.0.0` and `$PORT`, e.g. `8080`) for Cloud Run or your container platform.
2. **Add authentication (required before exposing a URL):**
   - Never deploy an unauthenticated MCP server that holds a shared `GITHUB_TOKEN`—anyone who reaches the URL could create repos.
   - Put the service behind OAuth / Identity-Aware Proxy (IAP) or require a bearer token per user, and use a **GitHub App** with least-privilege permissions stored in Secret Manager rather than a personal access token.
3. **Deploy the container** (for example, to Cloud Run) so it gets an HTTPS URL like `https://tf-scaffolder-xyz.run.app/mcp`.
4. **Clients connect by URL** instead of a local binary:
   ```bash
   # Gemini CLI example for a remote HTTP MCP server
   gemini mcp add --scope user --transport http \
     -H "Authorization: Bearer <token>" \
     tf-module-scaffolder https://tf-scaffolder-xyz.run.app/mcp
   ```

---

## 7. Common points of confusion (FAQ)

- **"I ran `tf-module-scaffolder` in my terminal and it just sat there doing nothing!"**
  That is normal. A `stdio` MCP server waits silently for JSON messages on standard input. Press `Ctrl+C` to exit; let your AI client launch it.
- **"Does a local MCP server keep running in the background?"**
  No. With `stdio`, the AI client starts the process when you open a session and stops it when you close it. Only remote HTTP servers stay running.
- **"I configured it in Gemini CLI, why doesn't Antigravity or Claude see it?"**
  Each AI client reads its own configuration file. You have to register the server in whichever client you are actually chatting in.
- **"Where does my code run—in the cloud or on my laptop?"**
  The AI model runs in the cloud, but a `stdio` MCP server runs **on your laptop**. Only the tool inputs and outputs are sent to the AI model so it can answer you.
- **"What is the difference between a Skill and an MCP server?"**
  - An **MCP server** gives the AI *capabilities* (code that actually talks to GitHub, validates configs, etc.).
  - A **Skill** (like [`terraform-module-consumer`](../skills/terraform-module-consumer/SKILL.md)) gives the AI *instructions* on the workflow and rules for using those tools (for example: always preview and ask for confirmation before creating a repo).

---

## 8. Quick glossary

| Term | Meaning |
| --- | --- |
| **MCP** | Model Context Protocol — the standard for connecting AI clients to external tools. |
| **MCP Client** | The AI app you chat in (Gemini CLI, Antigravity, Claude Code, Cursor). |
| **MCP Server** | The program you build that provides tools to the client. |
| **Tool** | A function on the MCP server that the AI can call (e.g. `preview_repo`, `create_repo`). |
| **Transport** | How client and server exchange messages: `stdio` (local process) or `Streamable HTTP` (remote URL). |
| **`mcpServers`** | The standard JSON block used by most MCP clients to list configured servers. |
