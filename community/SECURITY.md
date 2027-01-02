# Security

Never commit actual Telegram tokens, channel identifiers, private posts, or local publication markers. Set credentials in your environment. Use a dedicated bot with only the necessary permissions on channels you own or manage.

Preview mode makes no API requests. Use `--send` only on approved content. An ambiguous provider failure leaves a local `.sending` marker; check actual delivery before clearing it. No automatic retry may occur until you reconcile that marker.

Please report vulnerabilities using the repository's private vulnerability reporting feature if available. Do not include secrets or private content in a public issue.
