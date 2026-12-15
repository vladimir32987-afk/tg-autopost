Claude Code можно вести из Telegram: пишешь боту с телефона, а работу делает сессия на твоём компе, с твоими файлами.

Что бы вы отдали агенту с телефона первым?
---
Настройка за 10 минут:

1. В BotFather /newbot, скопируй токен
2. В Claude Code: /plugin install telegram@claude-plugins-official
3. /telegram:configure и токен
4. Перезапуск: claude --channels plugin:telegram@claude-plugins-official
---
5. Напиши боту, введи код через /telegram:access pair и закрой доступ: /telegram:access policy allowlist

Бот отвечает, только пока сессия запущена. Комп выключен - агент спит.

Подробнее в телеге, ссылка в шапке профиля
