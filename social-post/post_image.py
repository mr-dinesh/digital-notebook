#!/usr/bin/env python3
"""Post one image to X, Mastodon, Bluesky and Tumblr.

Usage: post_image.py IMAGE [-t TEXT] [-a ALT] [--only x,mastodon,bluesky,tumblr] [--dry-run]

Credentials come from environment variables (never hard-code them):
  X:        X_API_KEY X_API_SECRET X_ACCESS_TOKEN X_ACCESS_SECRET   (OAuth 1.0a, app needs Read+Write)
  Mastodon: MASTODON_BASE_URL (e.g. https://mastodon.social)  MASTODON_TOKEN (scope write:media write:statuses)
  Bluesky:  BSKY_HANDLE  BSKY_APP_PASSWORD  (an app password, not your login password)
  Tumblr:   TUMBLR_CONSUMER_KEY TUMBLR_CONSUMER_SECRET TUMBLR_TOKEN TUMBLR_TOKEN_SECRET TUMBLR_BLOG (blog name, e.g. myblog)
Needs: pip install requests requests_oauthlib pillow
"""
import argparse, io, mimetypes, os, sys
import requests

def need(*names):
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        raise RuntimeError("missing env: " + ", ".join(missing))
    return [os.environ[n] for n in names]

def shrink(data, limit):
    """Bluesky rejects blobs over ~1 MB; re-encode as JPEG until it fits."""
    if len(data) <= limit:
        return data, "image/png"
    from PIL import Image
    img = Image.open(io.BytesIO(data)).convert("RGB")
    for q in (92, 85, 78, 70, 60):
        buf = io.BytesIO(); img.save(buf, "JPEG", quality=q, optimize=True)
        if buf.tell() <= limit:
            return buf.getvalue(), "image/jpeg"
    raise RuntimeError("could not shrink image under limit")

def post_x(data, mime, text, alt):
    from requests_oauthlib import OAuth1
    k, ks, t, ts = need("X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET")
    auth = OAuth1(k, ks, t, ts)
    r = requests.post("https://upload.twitter.com/1.1/media/upload.json",
                      auth=auth, files={"media": ("image", data, mime)}, timeout=60)
    r.raise_for_status()
    mid = r.json()["media_id_string"]
    if alt:
        requests.post("https://upload.twitter.com/1.1/media/metadata/create.json", auth=auth,
                      json={"media_id": mid, "alt_text": {"text": alt[:1000]}}, timeout=30)
    r = requests.post("https://api.twitter.com/2/tweets", auth=auth,
                      json={"text": text, "media": {"media_ids": [mid]}}, timeout=30)
    r.raise_for_status()
    return "https://x.com/i/status/" + r.json()["data"]["id"]

def post_mastodon(data, mime, text, alt):
    base, tok = need("MASTODON_BASE_URL", "MASTODON_TOKEN")
    h = {"Authorization": "Bearer " + tok}
    r = requests.post(base.rstrip("/") + "/api/v2/media", headers=h,
                      files={"file": ("image", data, mime)}, data={"description": alt}, timeout=120)
    r.raise_for_status()
    mid = r.json()["id"]
    r = requests.post(base.rstrip("/") + "/api/v1/statuses", headers=h,
                      data={"status": text, "media_ids[]": mid, "visibility": "public"}, timeout=30)
    r.raise_for_status()
    return r.json()["url"]

def post_bluesky(data, mime, text, alt):
    handle, pw = need("BSKY_HANDLE", "BSKY_APP_PASSWORD")
    s = requests.post("https://bsky.social/xrpc/com.atproto.server.createSession",
                      json={"identifier": handle, "password": pw}, timeout=30)
    s.raise_for_status(); s = s.json()
    h = {"Authorization": "Bearer " + s["accessJwt"]}
    data, mime = shrink(data, 950_000)
    b = requests.post("https://bsky.social/xrpc/com.atproto.repo.uploadBlob",
                      headers={**h, "Content-Type": mime}, data=data, timeout=60)
    b.raise_for_status()
    from datetime import datetime, timezone
    rec = {"$type": "app.bsky.feed.post", "text": text,
           "createdAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
           "embed": {"$type": "app.bsky.embed.images",
                     "images": [{"alt": alt, "image": b.json()["blob"],
                                 "aspectRatio": {"width": 1, "height": 1}}]}}
    r = requests.post("https://bsky.social/xrpc/com.atproto.repo.createRecord", headers=h,
                      json={"repo": s["did"], "collection": "app.bsky.feed.post", "record": rec}, timeout=30)
    r.raise_for_status()
    return "https://bsky.app/profile/%s/post/%s" % (handle, r.json()["uri"].rsplit("/", 1)[1])

def post_tumblr(data, mime, text, alt):
    import json
    from requests_oauthlib import OAuth1
    k, ks, t, ts, blog = need("TUMBLR_CONSUMER_KEY", "TUMBLR_CONSUMER_SECRET",
                              "TUMBLR_TOKEN", "TUMBLR_TOKEN_SECRET", "TUMBLR_BLOG")
    npf = {"content": [
        {"type": "image", "media": [{"type": mime, "identifier": "img"}], "alt_text": alt},
        {"type": "text", "text": text}]}
    r = requests.post("https://api.tumblr.com/v2/blog/%s/posts" % blog,
                      auth=OAuth1(k, ks, t, ts),
                      files={"json": (None, json.dumps(npf), "application/json"),
                             "img": ("image", data, mime)}, timeout=120)
    r.raise_for_status()
    return "https://www.tumblr.com/%s/%s" % (blog, r.json()["response"]["id"])

TARGETS = {"tumblr": post_tumblr, "x": post_x, "mastodon": post_mastodon, "bluesky": post_bluesky}
LIMITS = {"tumblr": 4096, "x": 280, "mastodon": 500, "bluesky": 300}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("-t", "--text", default="Image of the day")
    ap.add_argument("-a", "--alt", default="Image of the day")
    ap.add_argument("--only", default="x,mastodon,bluesky,tumblr")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    data = open(a.image, "rb").read()
    mime = mimetypes.guess_type(a.image)[0] or "image/png"
    failed = 0
    for name in [n.strip() for n in a.only.split(",")]:
        if len(a.text) > LIMITS[name]:
            print(f"{name}: text over {LIMITS[name]} chars, skipped"); failed += 1; continue
        if a.dry_run:
            print(f"{name}: would post {len(data)} bytes, {a.text!r}"); continue
        try:
            print(f"{name}: {TARGETS[name](data, mime, a.text, a.alt)}")
        except Exception as e:  # one failing network must not block the others
            print(f"{name}: FAILED {e}", file=sys.stderr); failed += 1
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
