import requests
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

# Разрешаем нашему index.html слать запросы на этот сервер
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ⚠️ ВСТАВЬ СЮДА СВОИ ДАННЫЕ ОТ ТЕЛЕГРАМА:
BOT_TOKEN = "8974685744:AAFA11r-iyo0C0GwzYxW0xMjLmrRBJsi0Ss"
MY_CHAT_ID = "6389687629"  # Твой личный ID в ТГ

class Visitor(BaseModel):
    source: str
    tg_id: Optional[int] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    device_info: str

def parse_device(user_agent: str) -> str:
    """Определяем, с какого девайса зашел человек"""
    if "iPhone" in user_agent:
        return "📱 iPhone"
    elif "Android" in user_agent:
        return "📱 Android"
    elif "Macintosh" in user_agent:
        return "💻 MacBook"
    elif "Windows" in user_agent:
        return "💻 Windows PC"
    return "🌐 Неизвестное устройство"

def send_telegram_notification(text: str):
    """Отправка сообщения тебе в личку бота"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": MY_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print(f"Ошибка отправки в ТГ: {e}")

@app.post("/track")
async def track_visitor(visitor: Visitor):
    device = parse_device(visitor.device_info)
    
    # Формируем красивый отчет для Telegram
    if visitor.source == "telegram_bio":
        report = (
            "🚨 *Ловушка сработала! Гость из Telegram Bio!*\n\n"
            f"👤 *Имя:* {visitor.first_name}\n"
            f"🔗 *Юзернейм:* @{visitor.username}\n"
            f"🆔 *ID:* `{visitor.tg_id}`\n"
            f"📱 *Девайс:* {device}"
        )
    elif visitor.source == "instagram_bio":
        report = (
            "📸 *Кто-то перешел из твоего Instagram Bio!*\n\n"
            f"📱 *Девайс:* {device}\n"
            "💡 _Ник скрыт инстой, но мы зафиксировали переход!_"
        )
    else:
        report = (
            "🌐 *Новый посетитель на биосайте (обычный браузер)!*\n\n"
            f"📱 *Девайс:* {device}"
        )

    send_telegram_notification(report)
    return {"status": "success"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
    
