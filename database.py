import sqlite3
import hashlib
import secrets
import smtplib
from email.mime.text import MIMEText
from email.utils import formataddr
from dotenv import load_dotenv
import os

load_dotenv()

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")

def create_database():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                verified INTEGER DEFAULT 0,
                verification_code TEXT)''')
    conn.commit()
    conn.close()

def register_user(name, email, password):  # Добавлен параметр name
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    verification_code = secrets.token_urlsafe(16)
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    try:
        c.execute("INSERT INTO users (name, email, password, verification_code) VALUES (?, ?, ?, ?)",
                  (name, email, hashed_password, verification_code))
        conn.commit()
        return verification_code
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def verify_email(code):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("UPDATE users SET verified = 1 WHERE verification_code = ?", (code,))
    conn.commit()
    updated = c.rowcount > 0
    conn.close()
    return updated

def get_user_name(email):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT name FROM users WHERE email = ?", (email,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else "Пользователь"

def authenticate_user(email, password):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    c.execute("SELECT * FROM users WHERE email = ? AND password = ? AND verified = 1",
              (email, hashed_password))
    user = c.fetchone()
    conn.close()
    return user is not None

def send_verification_email(receiver_email, code):
    """Отправка письма с кодом верификации"""
    # Проверка наличия SMTP-учетных данных
    if not SMTP_USERNAME or not SMTP_PASSWORD:
        error_msg = "SMTP учетные данные не настроены. Обратитесь к администратору."
        print(error_msg)
        return False
    
    message = MIMEText(
        f"<h2>Подтверждение регистрации</h2>"
        f"<p>Ваш код верификации: <strong>{code}</strong></p>"
        f"<p>Введите этот код в приложении для завершения регистрации.</p>",
        "html"
    )
    
    message['Subject'] = 'Код подтверждения регистрации'
    message['From'] = formataddr(('Structurize App', SMTP_USERNAME))
    message['To'] = receiver_email
    
    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.sendmail(SMTP_USERNAME, receiver_email, message.as_string())
        return True
    except Exception as e:
        error_msg = f"Ошибка отправки письма: {str(e)}"
        print(error_msg)
        return False

# Инициализация БД при импорте
create_database()