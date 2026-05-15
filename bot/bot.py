import asyncio
import sqlite3
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

# Наш секретный токен, который связывает этот скрипт с @pripomienka_bot
TOKEN = "8520986233:AAH7BLhjCe-yXC7rS9KWLMVtJD-REFfAH3M"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- БАЗА ДАННЫХ (SQLite) ---
# Создаем или подключаемся к файлу базы данных прямо на диске
conn = sqlite3.connect("notes.db")
cursor = conn.cursor()

# Создаем таблицу, если ее нет.
# У каждого юзера (user_id) будет свой список заметок (text).
cursor.execute("""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    text TEXT
)
""")
conn.commit()


# --- ХЕНДЛЕРЫ (Обработчики команд) ---

# Реакция на команду /start
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    # message.answer — это метод отправки сообщения обратно пользователю
    await message.answer(
        "Привет! Я твой личный заметочник.\n\n"
        "Вот мои команды:\n"
        "/add [текст] — добавить заметку\n"
        "/list — показать все твои заметки\n"
        "/del [номер] — удалить заметку"
    )


# Реакция на команду /add
@dp.message(Command("add"))
async def add_note(message: types.Message):
    # Разделяем строку. Например: "/add Купить хлеб" превратится в список: ["/add", "Купить хлеб"]
    # maxsplit=1 означает, что мы делим строку максимум на 2 части (по первому пробелу)
    parts = message.text.split(maxsplit=1)
    
    # Проверка: если пользователь написал просто "/add" без текста
    if len(parts) < 2:
        await message.answer("Ошибка! Напиши текст после команды. Пример: /add Помыть кота")
        return # Выходим из функции, дальше код не пойдет

    note_text = parts[1] # Забираем сам текст заметки
    user_id = message.from_user.id # Узнаем уникальный ID человека в Telegram

    # SQL-запрос для записи данных в файл notes.db
    cursor.execute("INSERT INTO notes (user_id, text) VALUES (?, ?)", (user_id, note_text))
    conn.commit() # Сохраняем изменения в файле

    await message.answer(f"Заметка добавлена: \"{note_text}\"")


# Реакция на команду /list
@dp.message(Command("list"))
async def list_notes(message: types.Message):
    user_id = message.from_user.id

    # Достаем из базы только те строки, где user_id совпадает с ID этого пользователя
    cursor.execute("SELECT text FROM notes WHERE user_id = ?", (user_id,))
    user_notes = cursor.fetchall() # Загружаем всё в список Python

    if not user_notes:
        await message.answer("У тебя пока нет сохраненных заметок.")
        return

    response = "Твои заметки:\n"
    # Функция enumerate автоматически нумерует строки по порядку (1, 2, 3...)
    for index, note in enumerate(user_notes, start=1):
        response += f"{index}. {note[0]}\n" # note[0] — это текст из кортежа базы данных
    
    await message.answer(response)


# --- ЗАПУСК ---
async def main():
    print("Бот успешно запущен локально!")
    # start_polling заставляет программу бесконечно опрашивать Telegram на наличие новых сообщений
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())