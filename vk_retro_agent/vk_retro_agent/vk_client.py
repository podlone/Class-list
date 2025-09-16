from __future__ import annotations

import time
from typing import Dict, Optional

import requests


class VkClient:
    def __init__(self, access_token: str, api_version: str = "5.131") -> None:
        self.access_token = access_token
        self.api_version = api_version
        self.session = requests.Session()

    def _api(self, method: str, params: Dict) -> Dict:
        url = f"https://api.vk.com/method/{method}"
        payload = {
            **params,
            "access_token": self.access_token,
            "v": self.api_version,
        }
        response = self.session.post(url, data=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        if "error" in data:
            raise RuntimeError(f"VK API error: {data['error']}")
        return data.get("response", data)

    def upload_wall_photo(self, group_id: int, image_bytes: bytes, filename: str = "image.jpg") -> str:
        # Step 1: get upload server
        upload_info = self._api(
            "photos.getWallUploadServer",
            {
                "group_id": abs(int(group_id)),
            },
        )
        upload_url = upload_info.get("upload_url") or upload_info.get("response", {}).get("upload_url")
        if not upload_url:
            raise RuntimeError(f"No upload_url in response: {upload_info}")

        # Step 2: upload file
        files = {"photo": (filename, image_bytes, "image/jpeg")}
        r = self.session.post(upload_url, files=files, timeout=60)
        r.raise_for_status()
        uploaded = r.json()

        # Step 3: save photo
        saved = self._api(
            "photos.saveWallPhoto",
            {
                "group_id": abs(int(group_id)),
                "photo": uploaded["photo"],
                "server": uploaded["server"],
                "hash": uploaded["hash"],
            },
        )
        photo_obj = saved[0] if isinstance(saved, list) and saved else saved
        owner_id = photo_obj.get("owner_id")
        media_id = photo_obj.get("id")
        if owner_id is None or media_id is None:
            raise RuntimeError(f"Unexpected saveWallPhoto response: {saved}")
        return f"photo{owner_id}_{media_id}"

    def post_to_group(self, group_id: int, message: str, from_group: int = 1, attachments: Optional[str] = None) -> int:
        # owner_id for groups is negative group_id
        owner_id = -abs(int(group_id))
        resp = self._api(
            "wall.post",
            {
                "owner_id": owner_id,
                "from_group": from_group,
                "message": message,
                **({"attachments": attachments} if attachments else {}),
            },
        )
        post_id = resp.get("post_id") or resp.get("response", {}).get("post_id")
        if post_id is None:
            raise RuntimeError(f"Unexpected VK response: {resp}")
        return int(post_id)

