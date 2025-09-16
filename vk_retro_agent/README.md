# VK Retro News Agent

Agent that posts Russian news summaries about retro video games to VK communities.

Features:
- Fetches RSS/Atom feeds from curated retro-gaming sources
- Summarizes headlines/contents in Russian
- Deduplicates already posted items
- Posts to VK groups with optional images
- CLI with dry-run mode for safe testing

Setup
1) Create venv and install deps:
   ./scripts/setup.sh

2) Copy env and fill VK credentials:
   cp .env.example .env
   # set VK_ACCESS_TOKEN and VK_GROUP_ID

3) Optionally edit sources in sources.yaml.

Usage
- Dry run (no posting):
  ./scripts/run.sh --dry-run

- Real posting:
  ./scripts/run.sh --state state.json --max-posts 3

Docker
- Build image:
  docker build -t vk-retro-agent .

- Dry run inside Docker:
  docker run --rm -v "$PWD/sources.yaml:/app/sources.yaml:ro" -v "$PWD/state.json:/app/state.json" --env-file .env vk-retro-agent --dry-run --sources sources.yaml --state state.json

- Real posting inside Docker:
  docker run --rm -v "$PWD/sources.yaml:/app/sources.yaml:ro" -v "$PWD/state.json:/app/state.json" --env-file .env vk-retro-agent --sources sources.yaml --state state.json

Environment variables (via .env):
- VK_ACCESS_TOKEN: service/user token with wall permissions
- VK_GROUP_ID: numeric group id without sign
- VK_API_VERSION: default 5.131
- MAX_POSTS: default 3

Scheduling
- Cron example: run every 3 hours
  0 */3 * * * /path/to/repo/scripts/run.sh --state /path/to/state.json >> /path/to/agent.log 2>&1

