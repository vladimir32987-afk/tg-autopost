# TG Autopost Community

A standalone Python tool for scheduling Telegram posts from local folders, adapted from the scheduling concept in the author's operational TG Autopost project.

- No dependencies beyond Python 3.10+.
- Text, images, video, albums and PDF attachments.
- Timestamped queue, configurable UTC offset, expiration window.
- Dry run by default; explicit opt-in to sending.
- Publication markers and a conservative retry guard.

## Quick start (no credentials needed)

From this directory:

```sh
python -c "from pathlib import Path; from datetime import datetime,timezone,timedelta; p=Path('posts')/(datetime.now(timezone(timedelta(hours=7))).strftime('%Y-%m-%d_%H%M')+'_demo'); p.mkdir(parents=True,exist_ok=True); (p/'text.md').write_text('Hello from the demo',encoding='utf-8')"
python autopost.py --posts posts
python -m unittest discover -s tests -v
```

The preview prints planned API methods, not message content. A post with an unresolved .sending marker is reported as a failure in preview, rather than appearing ready to publish. It does not send or write publication markers. Add JPG/PNG/WebP images, MP4/MOV video or PDF files to the dated folder to include them. Use plain text; HTML parsing is not enabled. At most 10 media files per post and 4096 text characters are accepted.

## Sending to your own Telegram channel

Create your own bot and grant it the appropriate publishing permissions for a channel you manage. Set `TG_BOT_TOKEN` and `TG_CHAT_ID` as environment variables (never commit actual values). The .env.example file lists variables only; this tool does not automatically load .env files.

Run the preview first. When ready, run:

```sh
python autopost.py --posts posts --send
```

To schedule it, use your own system scheduler. UTC+7 is the default; change with `--utc-offset`. Posts more than 48 hours late are skipped by default. Keep personal materials outside a public Git repository.

## Failure recovery

If a send fails or is interrupted, .sending remains in the folder. This intentionally prevents automatic retries that might duplicate a partly published post. Inspect your own channel before clearing the marker. .published records completion of all operations. Use a single scheduled worker, and do not edit or remove markers while it runs. Markers provide conservative local protection, not guaranteed exactly-once delivery over the network. If you restore or move the queue, preserve its markers. Keep the queue in a directory that only trusted publishers can write.

## Scope

This is a separate community-oriented implementation, not a replacement for the original deployment. Threads/Instagram, pinned posts and hosted publishing workflows are outside this initial version. The standalone CI template in .github/workflows/ci.yml runs unit tests only when this directory is exported as a repository root; it does not publish posts. Unit tests mock network calls; real Telegram API integration has not been tested here.

## License

MIT (see [LICENSE](LICENSE)). Applies only to this community directory, not to the surrounding production repository or personal content.
