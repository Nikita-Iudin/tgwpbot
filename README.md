# Инструкция по установке и запуску WP Register Bot

## Описание

Telegram-бот для регистрации пользователей. Данные (имя, фамилия, телефон, e-mail) отправляются в WordPress, где создаётся пользователь с ролью **People**. Администратор получает уведомление о каждой регистрации.

---

## 1. Требования

- **WordPress** 5.6+ с доступом к админке
- **Python** 3.11 или 3.12
- **Telegram Bot Token** (получить у [@BotFather](https://t.me/BotFather))
- **Git** (для скачивания проекта)

---

## 2. Скачать проект с GitHub

```bash
git clone https://github.com/Nikita-Iudin/tgwpbot.git
cd tgwpbot
```

---

## 3. Настройка WordPress

### 3.1. Установить плагин JWT Authentication

1. WP-админка → **Плагины → Добавить новый**
2. Найти **JWT Authentication for WP REST API**
3. Установить и активировать

### 3.2. Добавить секрет в wp-config.php

Открыть файл `wp-config.php` (в корне WordPress) и добавить **перед** строкой:

```php
/* That's all, stop editing! Happy publishing. */
```

Следующий код:

```php
define('JWT_AUTH_SECRET_KEY', 'СЮДА_ВСТАВЬ_СЛУЧАЙНУЮ_СТРОКУ');
define('JWT_AUTH_CORS_ENABLE', true);
```

Сгенерировать случайную строку можно здесь: https://api.wordpress.org/secret-key/1.1/salt/

### 3.3. Включить постоянные ссылки

WP-админка → **Настройки → Постоянные ссылки** → выбрать любой вариант кроме «Простой» → **Сохранить изменения**

Это обязательно для работы REST API.

### 3.4. Создать роль People

Открыть файл `functions.php` активной темы (Внешний вид → Редактор тем → functions.php) и добавить в конец:

```php
add_action('after_setup_theme', function() {
    add_role('people', 'People', [
        'read' => true,
    ]);
});
```

После сохранения роль **People** появится в WordPress.

### 3.5. Создать Application Password для бота

1. WP-админка → **Пользователи → Все пользователи**
2. Кликнуть на свой админ-профиль
3. Прокрутить вниз до **Application Passwords**
4. В поле «New Application Password Name» ввести: `Telegram Bot`
5. Нажать **Add New Application Password**
6. **Сразу скопировать** сгенерированный пароль (вида `abcd efgh ijkl mnop qrst uvwx`) — он показывается один раз

### 3.6. Проверить, что JWT работает

Открыть в браузере:

```
https://ВАШ-САЙТ.com/wp-json/jwt-auth/v1/token
```

Должен вернуться JSON (ошибка — нормально, главное не 404).

---

## 4. Создать Telegram-бота

1. Открыть [@BotFather](https://t.me/BotFather) в Telegram
2. Отправить `/newbot`
3. Указать имя бота (например: `WP Register Bot`)
4. Указать username (например: `wp_register_bot`)
5. Скопировать **Bot Token** (вида `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Узнать свой ADMIN_CHAT_ID

1. Написать [@userinfobot](https://t.me/userinfobot) любое сообщение
2. Он ответит вашим числовым ID (например: `987654321`)

---

## 5. Настройка переменных окружения

Скопировать шаблон и заполнить:

```bash
cp .env.example .env
```

Открыть `.env` и заполнить реальными данными:

```env
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
WP_URL=https://ВАШ-САЙТ.com
WP_JWT_USER=admin
WP_JWT_PASSWORD=abcd efgh ijkl mnop qrst uvwx
ADMIN_CHAT_ID=987654321
REDIS_URL=redis://localhost:6379/0
```

| Переменная | Описание |
|-----------|----------|
| `BOT_TOKEN` | Токен от BotFather |
| `WP_URL` | URL вашего WordPress (без слэша в конце) |
| `WP_JWT_USER` | Логин администратора WordPress |
| `WP_JWT_PASSWORD` | Application Password из шага 3.5 |
| `ADMIN_CHAT_ID` | Ваш Telegram ID для уведомлений |
| `REDIS_URL` | Оставить как есть (Redis не обязателен для работы) |

---

## 6. Установка Python-зависимостей

### macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Если `python3` версии 3.14 и возникают ошибки:

```bash
brew install python@3.12
python3.12 -m venv venv --without-pip
source venv/bin/activate
curl -sS https://bootstrap.pypa.io/get-pip.py | python3
pip install -r requirements.txt
```

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install python3.12 python3.12-venv python3-pip
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Windows

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

---

## 7. Запуск бота

```bash
source venv/bin/activate   # если venv не активирован
python3 -m bot.main
```

В терминале должно появиться:

```
2026-05-07 15:00:00 [INFO] __main__: Bot starting...
```

После этого открыть бота в Telegram, отправить `/start` и пройти регистрацию.

---

## 8. Запуск через Docker (альтернатива)

Если установлен Docker и Docker Compose:

```bash
cp .env.example .env        # заполнить данные
docker-compose up -d
```

Остановить:

```bash
docker-compose down
```

Логи:

```bash
docker-compose logs -f bot
```

---

## 9. Проверка работы

1. Написать боту `/start` в Telegram
2. Нажать «Зарегистрироваться»
3. Ввести имя → фамилию → телефон (+7XXXXXXXXXX) → e-mail
4. Подтвердить данные
5. Проверить:
   - Бот ответил «✅ Вы успешно зарегистрированы!»
   - Администратор получил уведомление в Telegram
   - В WP-админке появился пользователь с ролью **People** (Пользователи → Все пользователи)

---

## 10. Возможные проблемы

| Проблема | Решение |
|----------|---------|
| `rest_no_route` (404) при проверке JWT | Включить постоянные ссылки (шаг 3.3) |
| `existing_user_email` | E-mail уже зарегистрирован в WP — ввести другой |
| `ModuleNotFoundError: No module named 'aiogram'` | Активировать venv: `source venv/bin/activate` |
| `No space left on device` | Очистить место на диске: `pip cache purge`, `brew cleanup` |
| Бот не отвечает | Проверить `BOT_TOKEN` в `.env` и что бот запущен |
| Ошибка JWT авторизации | Проверить `WP_JWT_USER` и `WP_JWT_PASSWORD` в `.env` |
| Роль People не назначается | Проверить что роль создана (шаг 3.4) |

---

## Структура проекта

```
tgwpbot/
├── .env.example            # Шаблон переменных окружения
├── .gitignore
├── config.py               # Настройки из .env
├── requirements.txt        # Python-зависимости
├── Dockerfile
├── docker-compose.yml
└── bot/
    ├── main.py             # Точка входа
    ├── handlers/
    │   ├── start.py        # /start, кнопка регистрации
    │   └── registration.py # Флоу регистрации (FSM)
    ├── services/
    │   ├── wp_client.py    # Клиент WordPress REST API
    │   └── notifier.py     # Уведомления в Telegram
    └── utils/
        └── validators.py   # Валидация телефона, e-mail
```
