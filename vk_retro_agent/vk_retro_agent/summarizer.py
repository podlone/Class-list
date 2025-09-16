from __future__ import annotations

import textwrap
from dataclasses import dataclass


@dataclass
class Summary:
    title: str
    body: str


def summarize_to_ru(title: str, source_name: str, body_text: str, link: str) -> Summary:
    # Lightweight heuristic summary in Russian (no external LLM dependency)
    body_text = (body_text or "").strip()
    if len(body_text) > 600:
        body_text = body_text[:600].rsplit(" ", 1)[0] + "…"

    lines = []
    if title:
        lines.append(f"{title}")
    if source_name:
        lines.append(f"Источник: {source_name}")
    if body_text:
        lines.append("")
        lines.append(body_text)
    if link:
        lines.append("")
        lines.append(f"Подробнее: {link}")

    final = "\n".join(lines).strip()
    return Summary(title=title, body=final)

