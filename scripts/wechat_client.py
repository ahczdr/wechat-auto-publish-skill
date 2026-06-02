#!/usr/bin/env python3
"""
WeChat Official Account API Client
Supports: token management, draft management, image upload
"""

import json
import time
import requests
import argparse
import sys
import os
import re

API_BASE = "https://api.weixin.qq.com/cgi-bin"


class WeChatClient:
    def __init__(self, appid, appsecret):
        self.appid = appid
        self.appsecret = appsecret
        self.token = None
        self.token_expires = 0

    def get_token(self, force=False):
        if not force and self.token and time.time() < self.token_expires - 60:
            return self.token
        url = f"{API_BASE}/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.appid,
            "secret": self.appsecret,
        }
        resp = requests.get(url, params=params, timeout=10)
        data = resp.json()
        if "access_token" in data:
            self.token = data["access_token"]
            self.token_expires = time.time() + data.get("expires_in", 7200)
            return self.token
        raise Exception(f"Failed to get token: {data}")

    def upload_image(self, image_path):
        """Upload an image and get URL for article content"""
        token = self.get_token()
        url = f"{API_BASE}/media/uploadimg"
        with open(image_path, "rb") as f:
            files = {"media": f}
            params = {"access_token": token}
            resp = requests.post(url, params=params, files=files, timeout=30)
            data = resp.json()
        if "url" in data:
            return data["url"]
        raise Exception(f"Failed to upload image: {data}")

    def upload_material(self, image_path, title=""):
        """Upload image as permanent material for cover"""
        token = self.get_token()
        url = f"{API_BASE}/material/add_material"
        with open(image_path, "rb") as f:
            files = {"media": (os.path.basename(image_path), f, "image/jpeg")}
            params = {"access_token": token, "type": "image"}
            resp = requests.post(url, params=params, files=files, timeout=30)
            data = resp.json()
        if "media_id" in data:
            return data["media_id"]
        raise Exception(f"Failed to upload material: {data}")

    def add_draft(self, articles, retry=True, ip_retry=5):
        """
        Add draft to draft box.
        articles: list of dicts with title, content, digest, etc.
        """
        import json as _json
        # IP whitelist auto-retry
        for ip_attempt in range(ip_retry):
            try:
                token = self.get_token()
                url = f"{API_BASE}/draft/add"
                payload = {"articles": articles}
                params = {"access_token": token}
                headers = {"Content-Type": "application/json; charset=utf-8"}
                resp = requests.post(url, params=params, headers=headers, data=_json.dumps(payload, ensure_ascii=False).encode("utf-8"), timeout=15)
                data = resp.json()
                if "media_id" in data:
                    return data["media_id"]
                if retry and data.get("errcode") in (40001, 42001):
                    self.get_token(force=True)
                    return self.add_draft(articles, retry=False, ip_retry=0)
                if data.get("errcode") == 40164 and ip_attempt < ip_retry - 1:
                    __import__('time').sleep(3)
                    self.get_token(force=True)
                    continue
                raise Exception(f"Failed to add draft: {data}")
            except requests.exceptions.RequestException as e:
                if ip_attempt < ip_retry - 1:
                    __import__('time').sleep(5)
                    self.get_token(force=True)
                    continue
                raise

    def update_draft(self, media_id, article, index=0, retry=True):
        """Update an existing draft"""
        import json as _json
        token = self.get_token()
        url = f"{API_BASE}/draft/update"
        payload = {"media_id": media_id, "index": index, "articles": article}
        params = {"access_token": token}
        headers = {"Content-Type": "application/json; charset=utf-8"}
        resp = requests.post(url, params=params, headers=headers, data=_json.dumps(payload, ensure_ascii=False).encode("utf-8"), timeout=15)
        data = resp.json()
        if data.get("errcode") == 0:
            return data
        if retry and data.get("errcode") in (40001, 42001):
            self.get_token(force=True)
            return self.update_draft(media_id, article, index, retry=False)
        raise Exception(f"Failed to update draft: {data}")

    def batchget_drafts(self, offset=0, count=20):
        token = self.get_token()
        url = f"{API_BASE}/draft/batchget"
        payload = {"offset": offset, "count": count, "no_content": 1}
        params = {"access_token": token}
        resp = requests.post(url, params=params, json=payload, timeout=10)
        return resp.json()

    def publish_draft(self, media_id):
        """Publish a draft (submit for release)"""
        token = self.get_token()
        url = f"{API_BASE}/freepublish/submit"
        payload = {"media_id": media_id}
        params = {"access_token": token}
        resp = requests.post(url, params=params, json=payload, timeout=15)
        return resp.json()

    def get_draft(self, media_id):
        """Get a single draft's content"""
        token = self.get_token()
        url = f"{API_BASE}/draft/get"
        payload = {"media_id": media_id}
        params = {"access_token": token}
        resp = requests.post(url, params=params, json=payload, timeout=10)
        return resp.json()

    def delete_draft(self, media_id):
        """Delete a draft"""
        token = self.get_token()
        url = f"{API_BASE}/draft/delete"
        payload = {"media_id": media_id}
        params = {"access_token": token}
        resp = requests.post(url, params=params, json=payload, timeout=10)
        return resp.json()


def html_to_wechat_content(md_or_html, image_urls=None):
    """
    Convert markdown-style content to WeChat-compatible HTML.
    WeChat official account content supports basic HTML tags.
    """
    content = md_or_html
    # Wrap in section tags if not already
    if not content.strip().startswith("<"):
        # Simple markdown-like conversion
        lines = content.split("\n")
        html_lines = []
        for line in lines:
            line = line.strip()
            if not line:
                html_lines.append("<p><br/></p>")
            elif line.startswith("## "):
                html_lines.append(f"<h2>{line[3:]}</h2>")
            elif line.startswith("# "):
                html_lines.append(f"<h1>{line[2:]}</h1>")
            elif line.startswith("**") and line.endswith("**"):
                html_lines.append(f"<p><strong>{line[2:-2]}</strong></p>")
            else:
                html_lines.append(f"<p>{line}</p>")
        content = "\n".join(html_lines)
    return content


def build_article(title, content_html, digest="", author="徽映清溪",
                  thumb_media_id="", source_url=""):
    """Build a single article dict for the draft API"""
    return {
        "title": title,
        "author": author,
        "digest": digest or title[:60],
        "content": content_html,
        "content_source_url": source_url,
        "thumb_media_id": thumb_media_id,
        "need_open_comment": 1,
        "only_fans_can_comment": 0,
    }


def main():
    parser = argparse.ArgumentParser(description="WeChat OA Client")
    parser.add_argument("action", choices=[
        "add_draft", "batchget", "publish", "upload_img",
        "upload_cover", "get_draft", "delete_draft", "test_token"
    ])
    parser.add_argument("--config",
                        default=os.path.join(os.path.dirname(__file__), "..", "config.json"))
    parser.add_argument("--title", help="Article title")
    parser.add_argument("--author", help="Article author")
    parser.add_argument("--content", help="Article content file path (HTML)")
    parser.add_argument("--digest", help="Article summary")
    parser.add_argument("--image", help="Image file path for upload")
    parser.add_argument("--media-id", help="Draft media_id")
    parser.add_argument("--source-url", help="Original source URL")

    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        config = json.load(f)

    client = WeChatClient(config["appid"], config["appsecret"])
    author = args.author or config.get("author", "徽映清溪")

    if args.action == "test_token":
        token = client.get_token()
        print(f"OK|{token}")

    elif args.action == "add_draft":
        if not args.content:
            print("ERROR|--content required")
            sys.exit(1)
        if not args.title:
            print("ERROR|--title required")
            sys.exit(1)
        with open(args.content, "r", encoding="utf-8") as f:
            content_html = f.read()
        thumb_id = args.image or config.get("cover_media_id", "")
        article = build_article(
            title=args.title,
            content_html=content_html,
            digest=args.digest or "",
            author=author,
            thumb_media_id=thumb_id,
            source_url=args.source_url or "",
        )
        result = client.add_draft([article])
        print(f"OK|media_id={result}")

    elif args.action == "batchget":
        result = client.batchget_drafts()
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.action == "publish":
        if not args.media_id:
            print("ERROR|--media-id required")
            sys.exit(1)
        result = client.publish_draft(args.media_id)
        print(json.dumps(result, ensure_ascii=False))

    elif args.action == "upload_img":
        if not args.image:
            print("ERROR|--image required")
            sys.exit(1)
        result = client.upload_image(args.image)
        print(f"OK|{result}")

    elif args.action == "upload_cover":
        if not args.image:
            print("ERROR|--image required")
            sys.exit(1)
        result = client.upload_material(args.image)
        print(f"OK|media_id={result}")

    elif args.action == "get_draft":
        if not args.media_id:
            print("ERROR|--media-id required")
            sys.exit(1)
        result = client.get_draft(args.media_id)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.action == "delete_draft":
        if not args.media_id:
            print("ERROR|--media-id required")
            sys.exit(1)
        result = client.delete_draft(args.media_id)
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
