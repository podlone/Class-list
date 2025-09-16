from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List, Optional

from dotenv import load_dotenv
from ruamel.yaml import YAML


@dataclass
class SourceConfig:
    name: str
    url: str


@dataclass
class AppConfig:
    sources: List[SourceConfig]
    vk_access_token: Optional[str]
    vk_group_id: Optional[int]
    vk_api_version: str = "5.131"
    max_posts: int = 3


def load_sources_from_yaml(path: str) -> List[SourceConfig]:
    yaml = YAML(typ="safe")
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.load(f) or {}
    sources_data = data.get("sources", [])
    sources: List[SourceConfig] = []
    for item in sources_data:
        name = str(item.get("name", "")).strip()
        url = str(item.get("url", "")).strip()
        if not name or not url:
            continue
        sources.append(SourceConfig(name=name, url=url))
    return sources


def load_config(sources_path: str = "sources.yaml", dotenv_path: Optional[str] = None) -> AppConfig:
    if dotenv_path:
        load_dotenv(dotenv_path)
    else:
        # Load default .env if present
        load_dotenv()

    sources = load_sources_from_yaml(sources_path)

    vk_access_token = os.getenv("VK_ACCESS_TOKEN")
    vk_group_id_env = os.getenv("VK_GROUP_ID")
    vk_group_id = int(vk_group_id_env) if vk_group_id_env and vk_group_id_env.isdigit() else None
    vk_api_version = os.getenv("VK_API_VERSION", "5.131")

    max_posts_env = os.getenv("MAX_POSTS")
    try:
        max_posts = int(max_posts_env) if max_posts_env else 3
    except ValueError:
        max_posts = 3

    return AppConfig(
        sources=sources,
        vk_access_token=vk_access_token,
        vk_group_id=vk_group_id,
        vk_api_version=vk_api_version,
        max_posts=max_posts,
    )

