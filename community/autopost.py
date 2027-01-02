"""Standalone directory-based Telegram publishing tool.

Default mode is a dry run. Network calls require an explicit --send flag.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
import urllib.parse
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})_(\d{4})_.+$")
IMAGES = {".jpg", ".jpeg", ".png", ".webp"}
VIDEOS = {".mp4", ".mov"}


def natural_key(path):
    return tuple((0, int(p)) if p.isdigit() else (1, p.lower())
                 for p in re.split(r"(\d+)", path.name))


def due_posts(root, now, max_late_hours=48):
    """Return eligible folders. Invalid names and published posts are ignored."""
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    due = []
    for folder in root.iterdir():
        if folder.is_symlink() or not folder.is_dir() or os.path.lexists(folder / ".published"):
            continue
        match = NAME.fullmatch(folder.name)
        if not match:
            continue
        try:
            when = datetime.strptime("".join(match.groups()), "%Y-%m-%d%H%M").replace(tzinfo=now.tzinfo)
        except ValueError:
            continue
        if timedelta(0) <= now - when <= timedelta(hours=max_late_hours):
            due.append((when, folder))
    return [folder for _, folder in sorted(due)]


def plan(folder, chat_id):
    """Build an ordered list of (API method, fields, attachment files)."""
    textfile = folder / "text.md"
    if textfile.is_symlink():
        raise ValueError("Symlink text file is not supported")
    text = textfile.read_text(encoding="utf-8").strip() if textfile.is_file() else ""
    files = sorted((p for p in folder.iterdir() if p.is_file() and not p.is_symlink()), key=natural_key)
    media = [p for p in files if p.suffix.lower() in IMAGES | VIDEOS]
    documents = [p for p in files if p.suffix.lower() == ".pdf"]
    if len(media) > 10:
        raise ValueError("A post supports at most 10 media attachments")
    if len(text) > 4096:
        raise ValueError("Text exceeds the 4096-character limit")
    if not (text or media or documents):
        raise ValueError("Empty post")
    base = {"chat_id": chat_id}
    result = []
    caption = text if media and len(text) <= 1024 else ""
    if len(media) == 1:
        path = media[0]
        kind = "video" if path.suffix.lower() in VIDEOS else "photo"
        result.append(("sendVideo" if kind == "video" else "sendPhoto",
                       {**base, **({"caption": caption} if caption else {})}, {kind: path}))
    elif media:
        items, attachments = [], {}
        for i, path in enumerate(media):
            key = f"media{i}"
            attachments[key] = path
            item = {"type": "video" if path.suffix.lower() in VIDEOS else "photo",
                    "media": f"attach://{key}"}
            if i == 0 and caption:
                item["caption"] = caption
            items.append(item)
        result.append(("sendMediaGroup", {**base, "media": items}, attachments))
    if text and not caption:
        result.append(("sendMessage", {**base, "text": text}, {}))
    for path in documents:
        result.append(("sendDocument", base.copy(), {"document": path}))
    return result


def telegram_request(token, method, fields, attachments):
    boundary = uuid.uuid4().hex
    body = bytearray()
    for key, value in fields.items():
        value = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n'.encode())
        body.extend(value.encode("utf-8") + b"\r\n")
    for key, path in attachments.items():
        filename = urllib.parse.quote(path.name, safe="._-")
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"; filename="{filename}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode())
        body.extend(path.read_bytes() + b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode())
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/{method}", data=bytes(body),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"{method}: HTTP {exc.code}") from None
    except (OSError, ValueError):
        raise RuntimeError(f"{method}: request failed") from None
    if not result.get("ok"):
        raise RuntimeError(f"{method}: Telegram rejected the request")
    return result


def run(root, now, send=False, token="", chat_id="", max_late_hours=48, request=telegram_request):
    if send and not (token and chat_id):
        raise ValueError("Set TG_BOT_TOKEN and TG_CHAT_ID before using --send")
    failed = False
    for folder in due_posts(root, now, max_late_hours):
        try:
            pending = folder / ".sending"
            if os.path.lexists(pending):
                raise ValueError("Unresolved send marker; inspect channel before retrying")
            actions = plan(folder, chat_id if send else "dry-run")
            print(f"{folder.name}: {', '.join(method for method, _, _ in actions)}")
            if send:
                # Exclusive marker guards against concurrent sends and ambiguous retries.
                with pending.open("x", encoding="utf-8") as marker:
                    marker.write(now.isoformat() + "\n")
                if os.path.lexists(folder / ".published"):
                    pending.unlink()
                    continue
                for method, fields, files in actions:
                    request(token, method, fields, files)
                with (folder / ".published").open("x", encoding="utf-8") as marker:
                    marker.write(now.isoformat() + "\n")
                pending.unlink()
        except Exception as exc:
            failed = True
            # Provider errors and environment secrets must never appear in logs.
            print(f"{folder.name}: failed ({type(exc).__name__}); review before retrying", file=sys.stderr)
    return int(failed)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--posts", type=Path, default=Path("posts"))
    parser.add_argument("--utc-offset", type=float, default=7)
    parser.add_argument("--max-late-hours", type=int, default=48)
    parser.add_argument("--send", action="store_true", help="Enable actual Telegram API calls")
    args = parser.parse_args(argv)
    if not args.posts.is_dir():
        parser.error("--posts must point to an existing directory")
    if not -12 <= args.utc_offset <= 14 or args.max_late_hours < 0:
        parser.error("invalid time offset or lateness window")
    try:
        return run(args.posts, datetime.now(timezone(timedelta(hours=args.utc_offset))),
                   args.send, os.getenv("TG_BOT_TOKEN", ""), os.getenv("TG_CHAT_ID", ""),
                   args.max_late_hours)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
