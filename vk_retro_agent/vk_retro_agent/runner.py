from __future__ import annotations

import argparse
import os
from typing import List
import requests

from .config import AppConfig, load_config, load_sources_from_yaml
from .rss import gather_from_sources
from .state import JsonStateStore, StateData
from .summarizer import summarize_to_ru
from .vk_client import VkClient


def run_once(
    sources_path: str,
    state_path: str,
    max_posts: int,
    vk_access_token: str | None,
    vk_group_id: int | None,
    vk_api_version: str,
    dry_run: bool,
) -> int:
    sources = load_sources_from_yaml(sources_path)
    items = gather_from_sources([{"name": s.name, "url": s.url} for s in sources])

    store = JsonStateStore(state_path)
    state: StateData = store.load()

    posted = 0
    for item in items:
        if posted >= max_posts:
            break
        if item.guid in state.seen_ids:
            continue

        summary = summarize_to_ru(item.title, item.source_name, item.summary_text, item.link)

        if dry_run:
            print("---- DRY RUN ----")
            print(summary.body)
            if item.image_url:
                print(f"[image] {item.image_url}")
            print("-----------------")
        else:
            if not vk_access_token or not vk_group_id:
                raise RuntimeError("VK access token or group id is not configured")
            vk = VkClient(vk_access_token, api_version=vk_api_version)
            attachments = None
            if item.image_url:
                try:
                    resp = requests.get(item.image_url, timeout=30)
                    resp.raise_for_status()
                    attachments = vk.upload_wall_photo(vk_group_id, resp.content)
                except Exception:
                    attachments = None
            vk.post_to_group(vk_group_id, message=summary.body, attachments=attachments)

        state.seen_ids.add(item.guid)
        posted += 1

    store.save(state)
    return posted


def main() -> None:
    parser = argparse.ArgumentParser(description="VK Retro Games News Agent")
    parser.add_argument("--sources", default="sources.yaml", help="Path to YAML sources file")
    parser.add_argument("--state", default="state.json", help="Path to JSON state file")
    parser.add_argument("--max-posts", type=int, default=None, help="Max posts per run (override)")
    parser.add_argument("--dry-run", action="store_true", help="Do not post to VK, just print")
    parser.add_argument("--dotenv", default=None, help="Path to .env file")

    args = parser.parse_args()

    cfg = load_config(args.sources, dotenv_path=args.dotenv)

    posted = run_once(
        sources_path=args.sources,
        state_path=args.state,
        max_posts=args.max_posts if args.max_posts is not None else cfg.max_posts,
        vk_access_token=cfg.vk_access_token,
        vk_group_id=cfg.vk_group_id,
        vk_api_version=cfg.vk_api_version,
        dry_run=args.dry_run,
    )

    print(f"Processed and posted: {posted}")


if __name__ == "__main__":
    main()

