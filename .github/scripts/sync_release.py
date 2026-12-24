#!/usr/bin/env python3
"""Sync gh-pages index.html with the latest GitHub release.

Called by .github/workflows/sync-pages-release.yml:
    gh api "repos/$GITHUB_REPOSITORY/releases/latest" | python3 .github/scripts/sync_release.py
"""
import json
import re
import sys
from pathlib import Path


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception as exc:  # noqa: BLE001
        print(f"invalid release json: {exc}")
        return 1
    tag = (data.get("tag_name") or "").strip()
    if not tag:
        print("no release tag; skip")
        return 0
    version = tag.lstrip("vV")
    assets = data.get("assets") or []
    apk = next((a for a in assets if str(a.get("name", "")).lower().endswith(".apk")), None)
    page = Path("index.html")
    html = page.read_text(encoding="utf-8")
    new = re.sub(
        r'(<p class="ver" id="release-ver">)V[^<\s]*',
        lambda m: m.group(1) + "V" + version,
        html,
    )
    if apk:
        name = apk["name"]
        url = apk["browser_download_url"]
        size = int(apk.get("size") or 0)
        mb = f"{size / 1024 / 1024:.1f}".rstrip("0").rstrip(".") if size else "?"
        new = re.sub(
            r'<a class="dl" id="release-dl"[^>]*>[^<]*</a>',
            f'<a class="dl" id="release-dl" href="{url}" download="{name}">下载 ZERO 安装包（约 {mb} MB）</a>',
            new,
        )
        new = re.sub(
            r'(<a class="alt" id="gitee-dl" href=")[^"]*(")',
            lambda m: f'{m.group(1)}https://gitee.com/xyy2026/zero-release/releases/download/v{version}/{name}{m.group(2)}',
            new,
        )
    if new != html:
        page.write_text(new, encoding="utf-8")
        print(f"index.html synced to v{version}")
    else:
        print(f"index.html already at v{version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
