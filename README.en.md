# TG Autopost

A Python-based content publishing automation used to manage scheduled Telegram and Threads posts from a Git repository.

## Capabilities

- Schedule posts using timestamped directories in `posts/` (UTC+7).
- Publish text, images, albums, video and PDF documents to Telegram.
- Run scheduled publishing through GitHub Actions every 15 minutes.
- Track publication state using `.published` markers.
- Support HTML formatting and separate messages for long captions.
- Publish to Threads through a dedicated script. Instagram integration is currently paused in the scheduled workflow.

## Repository layout

| Path | Purpose |
| --- | --- |
| `scripts/` | Publishing scripts |
| `.github/workflows/` | Scheduling and maintenance workflows |
| `posts/` | Content queue |
| `pinned/` | Pinned-message materials |
| `instagram/` | Instagram content |

## Usage in the existing deployment

Create a directory such as `posts/2027-01-03_1800_example/`, add `text.md` and optional media, and commit it to the configured deployment branch. The scheduled workflow processes eligible posts. Posts older than 48 hours are skipped. See the [original Russian documentation](README.md) for details.

## Deployment and safety

This repository currently represents a live, owner-specific deployment, not a turnkey reusable distribution. Before deploying a separate instance, review destination identifiers, workflow permissions, content directories, credentials and platform API requirements. Use your own credentials stored in GitHub Actions secrets. Do not run workflows against someone else's channels or accounts. Never commit access tokens.

## Project status

Actively maintained as a content automation project. A reusable distribution, automated tests, and a license have not yet been established in this documentation. Public visibility alone does not grant permission to redistribute the code. No third-party adoption figures are claimed.
