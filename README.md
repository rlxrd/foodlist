# Реестр еды - Food Registry App

Личный реестр блюд с возможностью добавления фотографий, описаний, калорий и тегов. Приложение состоит из backend на FastAPI и frontend на React + Vite.

## Технологии

### Backend
- **FastAPI** - современный веб-фреймворк для Python
- **SQLAlchemy** - ORM для работы с базой данных
- **SQLite** - легковесная база данных (легко мигрирует на мобильные платформы)
- **JWT** - авторизация через токены
- **Pillow** - обработка изображений

### Frontend
- **React 18** - библиотека для создания UI
- **TypeScript** - типизированный JavaScript
- **Vite** - быстрый сборщик
- **TanStack Query** - управление server state
- **React Router** - маршрутизация
- **Zustand** - управление состоянием авторизации
- **Tailwind CSS** - utility-first CSS фреймворк
- **Axios** - HTTP клиент

## Структура проекта

```
foodlist/
├── backend/               # Backend приложение
│   ├── main.py           # FastAPI приложение с endpoints
│   ├── models.py         # SQLAlchemy модели
│   ├── schemas.py        # Pydantic схемы
│   ├── auth.py           # JWT авторизация
│   ├── database.py       # Настройка БД
│   ├── requirements.txt  # Python зависимости
│   ├── .env.example      # Пример конфигурации
│   └── uploads/          # Загруженные изображения
├── frontend/             # Frontend приложение
│   ├── src/
│   │   ├── api/         # API клиенты
│   │   ├── components/  # React компоненты
│   │   ├── pages/       # Страницы приложения
│   │   ├── store/       # Zustand store
│   │   ├── types/       # TypeScript типы
│   │   ├── App.tsx      # Главный компонент
│   │   └── main.tsx     # Entry point
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## Установка и запуск

### Предварительные требования
- Python 3.9+
- Node.js 18+
- npm или yarn

### Backend

1. Перейдите в директорию backend:
```bash
cd backend
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Создайте файл .env (опционально):
```bash
cp .env.example .env
# Отредактируйте .env при необходимости
```

5. Запустите сервер:
```bash
python main.py
```

Backend будет доступен по адресу: `http://localhost:8000`

API документация (Swagger): `http://localhost:8000/docs`

### Frontend

1. Перейдите в директорию frontend:
```bash
cd frontend
```

2. Установите зависимости:
```bash
npm install
```

3. Создайте файл .env (опционально):
```bash
cp .env.example .env
# По умолчанию используется http://localhost:8000
```

4. Запустите dev сервер:
```bash
npm run dev
```

Frontend будет доступен по адресу: `http://localhost:5173`

## Использование

### Первый запуск

1. Зарегистрируйтесь через форму регистрации
2. Первый зарегистрированный пользователь автоматически становится **админом**
3. Админ может:
   - Добавлять новые блюда
   - Редактировать существующие блюда
   - Удалять блюда
   - Создавать новые теги

### Функции приложения

**Для всех пользователей:**
- Просмотр списка блюд с фотографиями
- Детальная информация о блюде
- Поиск по названию
- Фильтрация по тегам
- Пагинация результатов

**Для админа:**
- Все функции выше плюс:
- Добавление новых блюд с фотографиями
- Редактирование блюд
- Удаление блюд
- Создание тегов

## API Endpoints

### Авторизация
- `POST /api/auth/register` - регистрация
- `POST /api/auth/login` - вход
- `GET /api/auth/me` - информация о текущем пользователе

### Блюда (публичные)
- `GET /api/dishes` - список блюд (с фильтрами и пагинацией)
- `GET /api/dishes/{id}` - одно блюдо

### Блюда (админ)
- `POST /api/dishes` - добавить блюдо
- `PUT /api/dishes/{id}` - обновить блюдо
- `DELETE /api/dishes/{id}` - удалить блюдо

### Теги
- `GET /api/tags` - все теги
- `POST /api/tags` - создать тег (админ)

## База данных

SQLite используется для хранения данных. База данных автоматически создается при первом запуске backend.

**Таблицы:**
- `users` - пользователи
- `dishes` - блюда
- `tags` - теги
- `dish_tags` - связь many-to-many между блюдами и тегами

## Развертывание

### Production build Frontend

```bash
cd frontend
npm run build
```

Статические файлы будут в директории `frontend/dist/`

### Production Backend

Для production рекомендуется:
1. Использовать переменные окружения из .env
2. Изменить SECRET_KEY на случайную строку
3. Использовать gunicorn или аналогичный WSGI сервер
4. Настроить reverse proxy (nginx)

## Планы на будущее

- [ ] Мобильное приложение (React Native)
- [ ] Импорт/экспорт данных
- [ ] Добавление рецептов
- [ ] Оценки и комментарии
- [ ] Категории блюд
- [ ] Избранное

## Лицензия

MIT
