#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IndexNow 批量推送脚本（Bing / Yandex / Seznam / Naver 等参与引擎共享，Bing 索引亦被 Copilot 等引用）

用法:
    python3 scripts/indexnow_submit.py --site www.yingzhiliang.space
    python3 scripts/indexnow_submit.py --site www.wensen.space --dry-run

前置条件:
    1. 把 deploy/<domain>/ 下的全部文件上传到网站根目录
       （robots.txt / llms.txt / sitemap.xml / schema.jsonld / tags/ 整个目录）
    2. 设置 INDEXNOW_KEY 环境变量；同时把密钥内容发布为网站根目录下的
       https://<domain>/<key>.txt （内容就是密钥本身）。不要把真实密钥提交到 Git。
    3. 确认 https://<domain> 下所有 URL 返回 200

说明:
    - IndexNow 返回 200/202 只代表「引擎已收到」，收录与否由引擎决定。
    - 同一 URL 不要频繁重复推送；内容有实质更新时再推。
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY_FILE = ROOT / "scripts" / "indexnow_key.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"


def load_urls(domain: str, include_tags: bool):
    base = f"https://{domain}"
    urls = [base + "/", base + "/tags/index.html", base + "/llms.txt"]
    if include_tags:
        tags_dir = ROOT / "deploy" / domain / "tags"
        if not tags_dir.exists():
            sys.exit(f"找不到 {tags_dir}，请先生成 deploy 目录")
        for p in sorted(tags_dir.glob("*.html")):
            if p.name != "index.html":
                urls.append(f"{base}/tags/{p.name}")
    return urls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True, choices=["www.yingzhiliang.space", "www.wensen.space"])
    ap.add_argument("--dry-run", action="store_true", help="只打印请求内容，不真正发送")
    ap.add_argument("--include-tags", action="store_true", default=True,
                    help="同时推送 tags/ 下全部主题簇页（默认开启）")
    args = ap.parse_args()

    key = os.environ.get("INDEXNOW_KEY", "").strip()
    if not key and KEY_FILE.exists():  # local-only fallback; this file is gitignored
        key = KEY_FILE.read_text(encoding="utf-8").strip()
    if not key:
        sys.exit("请设置 INDEXNOW_KEY 环境变量（真实密钥不要提交到 Git）")
    if len(key) < 8:
        sys.exit("IndexNow 密钥格式不对（应为 8–128 位字符）")

    domain = args.site
    urls = load_urls(domain, args.include_tags)
    payload = {
        "host": domain,
        "key": key,
        "keyLocation": f"https://{domain}/{key}.txt",
        "urlList": urls,
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    print(f"目标站点: https://{domain}")
    print(f"待推送 URL 数: {len(urls)}")
    print(f"keyLocation: {payload['keyLocation']}")
    if args.dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2)[:2000])
        print("\n[dry-run] 未发送请求。")
        return

    req = urllib.request.Request(
        ENDPOINT, data=body,
        headers={"Content-Type": "application/json; charset=utf-8",
                 "User-Agent": "geo-pack-indexnow/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print("HTTP", resp.status, resp.reason)
            print("结果: 已提交（200/202 只表示引擎收到，不代表收录）")
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.reason)
        print(e.read().decode("utf-8", "ignore")[:500])
        print("排查: 403=密钥未放到网站根目录; 422=URL 与 host 不匹配或 URL 非 200; 429=推送过频")
    except Exception as e:  # noqa: BLE001
        print("请求失败:", e)


if __name__ == "__main__":
    main()
