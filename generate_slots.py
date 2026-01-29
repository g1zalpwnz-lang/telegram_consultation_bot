import sqlite3
from datetime import datetime, timedelta

conn = sqlite3.connect('slots.db')
c = conn.cursor()

# Создаем таблицу слотов, если не существует
c.execute('''
CREATE TABLE IF NOT EXISTS slots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    available INTEGER DEFAULT 1,
    client_name TEXT,
    client_chat_id INTEGER
)
''')

# Генерация слотов на 30 дней вперед
start_date = datetime.today()
for i in range(30):
    day = start_date + timedelta(days=i)
    if day.weekday() >= 5:  # Пропускаем Сб и Вс
        continue
    for hour in range(9, 16):  # с 9 до 16
        for minute in [0, 30]:
            c.execute(
                "INSERT INTO slots (date, time) VALUES (?, ?)",
                (day.strftime("%Y-%m-%d"), f"{hour:02d}:{minute:02d}")
            )

conn.commit()
conn.close()
print("Слоты сгенерированы!")
