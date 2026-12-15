CLAUDE CODE В TELEGRAM: АГЕНТ НА КОМПЕ, ЗАДАЧИ С ТЕЛЕФОНА
У Claude Code есть каналы: пишешь боту в Telegram, а задачу выполняет сессия на твоём компьютере, с твоими файлами. Это исследовательская версия, есть ещё Discord и iMessage.

1. Бот. В BotFather отправь /newbot и скопируй токен.
2. Плагин. В Claude Code: /plugin install telegram@claude-plugins-official
3. Токен. Команда /telegram:configure и твой токен.
4. Запуск. Перезапусти Claude Code с флагом: claude --channels plugin:telegram@claude-plugins-official
5. Привязка. Напиши боту, он пришлёт код. Введи его через /telegram:access pair, потом /telegram:access policy allowlist - чтобы писать боту мог только ты.

Важно: бот отвечает, только пока сессия с каналом запущена. Выключил компьютер - агент спит.

Что бы ты отдал агенту с телефона первым?
