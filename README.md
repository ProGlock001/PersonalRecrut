Video Analysis System
Система анализа личности по видеовизиткам с использованием OCEAN модели (Big Five).

🚀 Функциональность
Загрузка MP4 видеовизиток с прогресс-баром

Анализ личности по OCEAN модели (Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism)

Личный кабинет кандидата с результатами анализа

Интерфейс работодателя для создания вакансий

Автоматический подбор кандидатов по схожести OCEAN профилей

Визуализация профилей личности через радар-чарты

📋 Требования
Python 3.8+

pip (менеджер пакетов Python)

🛠 Установка и запуск
1. Клонирование репозитория
bash
git clone <repository-url>
cd video-analysis-app
2. Создание виртуального окружения
bash
# Создание виртуального окружения
python -m venv venv

# Активация виртуального окружения
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
3. Установка зависимостей
bash
pip install -r requirements.txt
4. Запуск приложения
bash
python app.py
5. Открытие в браузере
Перейдите по адресу: http://localhost:5000

📁 Структура проекта
text
video-analysis-app/
├── app.py                 # Основное приложение Flask
├── model.py              # Модель анализа OCEAN личности
├── config.py             # Конфигурация приложения
├── requirements.txt      # Зависимости Python
├── database.db          # База данных SQLite (создается автоматически)
├── templates/           # HTML шаблоны
│   ├── base.html
│   ├── index.html
│   ├── candidate_dashboard.html
│   ├── employer_dashboard.html
│   ├── upload.html
│   ├── create_vacancy.html
│   └── candidates_list.html
└── static/
    ├── uploads/         # Папка для загружаемых видео
    ├── css/
    │   └── style.css
    └── js/
        └── main.js
👥 Использование
Регистрация и вход
Откройте http://localhost:5000

Зарегистрируйтесь как кандидат или работодатель

Войдите в систему

Для кандидатов:
Загрузите видеовизитку в формате MP4

Просмотрите результаты анализа OCEAN профиля

Отслеживайте свои видеовизитки в личном кабинете

Для работодателей:
Создайте вакансию с требуемым OCEAN профилем

Просмотрите список подходящих кандидатов

Анализируйте соответствие кандидатов требованиям вакансии

🎯 OCEAN Модель личности
Openness (Открытость) - креативность, любознательность

Conscientiousness (Добросовестность) - организованность, ответственность

Extraversion (Экстраверсия) - общительность, активность

Agreeableness (Доброжелательность) - кооперативность, доверчивость

Neuroticism (Нейротизм) - эмоциональность, тревожность

🔧 Технические особенности
Backend: Flask + SQLAlchemy

База данных: SQLite

Модель ML: Встроенная нейросеть на PyTorch

Фронтенд: Bootstrap 5 + Chart.js

Обработка видео: OpenCV

🐛 Устранение неполадок
Проблема: ModuleNotFoundError
bash
# Переустановите зависимости
pip install -r requirements.txt
Проблема: Ошибка базы данных
bash
# Удалите старую базу данных
rm database.db
# Перезапустите приложение
python app.py
Проблема: Порт занят
bash
# Запустите на другом порту
python app.py --port=5001
📝 Примечания
Максимальный размер видеофайла: 100MB

Поддерживаемые форматы: MP4, AVI, MOV, MKV

Для анализа используется демо-версия модели

Все данные хранятся локально

👨‍💻 Разработка
Для разработки с активированным виртуальным окружением:

bash
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Установите зависимости для разработки
pip install -r requirements.txt

# Запустите в режиме разработки
python app.py
