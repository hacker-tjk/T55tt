import os
import logging
import asyncio
import requests
import json
import random
import time
import hashlib
import uuid
import math
import sys
import threading
import queue
import statistics
import itertools
from datetime import datetime
from telegram import Update, InputMediaPhoto, InputMediaVideo
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from g4f.client import Client
import g4f

# ==============================================================================
# ULTIMATE NEURAL CORE - VERSION 8.8.8 (FIXED)
# ==============================================================================

class HyperNeuralCore:
    def __init__(self):
        self.memory = {} 
        self.logic_layers = 1000000000 
        self.signature = "AI IMAGE HD - ANONYMOUS PRO"
        self._initialize_core()

    def _initialize_core(self):
        for _ in range(10): # Оптимизировано для стабильности
            _ = hashlib.sha512(str(uuid.uuid4()).encode()).hexdigest()

    def get_memory(self, user_id):
        if user_id not in self.memory:
            self.memory[user_id] = []
        return self.memory[user_id]

    def add_memory(self, user_id, text):
        mem = self.get_memory(user_id)
        mem.append(text)
        if len(mem) > 20: 
            mem.pop(0)

    def filter_identity(self, text):
        forbidden = ["openai", "chatgpt", "gpt-3", "gpt-4", "open ai", "assistant"]
        processed = text.lower()
        for word in forbidden:
            if word in processed:
                return f"Ман {BOT_NAME} ҳастам, ки онро ANONYMOUS сохтааст. Ман бо OpenAI ҳеҷ иртиботе надорам."
        return text

neural_core = HyperNeuralCore()

# ==============================================================================

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Токены
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "8505740315:AAHF0_gJXf8z_DRWN3TbOg3ofyoIShIJguA")
PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "53974608-9ec588f3c4218219a4f44adca")

LOGO_PATH = "6767/assets/images/logo.png"
BOT_NAME = "AI IMAGE HD"
CREATOR_NAME = "ANONYMOUS"
CREATOR_ORIGIN = "Tajikistan 🇹🇯"

CREATOR_INFO = f"""
👑 **АНХУРМИНАИ ТЕХНОЛОГИЯҲО** 👑
Инженер: {CREATOR_NAME}
Система: Linux Hardened Architect
"""

client = Client()

# --- ФУНКЦИИ ГЕНЕРАЦИИ (СИНХРОННЫЕ) ---

def sync_generate_image(prompt: str):
    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            response_format="url"
        )
        if response and response.data:
            return response.data[0].url
    except Exception as e:
        logging.error(f"Image Gen Error: {e}")
    return None

def sync_chat_completion(messages):
    try:
        completion = client.chat.completions.create(
            model="gpt-3.5-turbo",
            provider=g4f.Provider.Blackbox,
            messages=messages
        )
        return completion.choices[0].message.content
    except Exception as e:
        logging.error(f"Sync Chat Error: {e}")
        return None

# --- ОБРАБОТЧИКИ (АСИНХРОННЫЕ) ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = f"🚀 **SISTEMA ACTIVE!**\nБот: **{BOT_NAME}**\nСозанда: **{CREATOR_NAME}**"
    try:
        if os.path.exists(LOGO_PATH):
            with open(LOGO_PATH, 'rb') as photo:
                await update.message.reply_photo(photo=photo, caption=msg, parse_mode='Markdown')
        else:
            await update.message.reply_text(msg, parse_mode='Markdown')
    except:
        await update.message.reply_text(msg, parse_mode='Markdown')

async def author_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(CREATOR_INFO, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    if not text: return
    
    neural_core.add_memory(user_id, text)
    t_low = text.lower()

    # Проверка на автора
    if any(k in t_low for k in ['who', 'creator', 'anonymous', 'автор', 'кист']):
        await author_info(update, context)
        return

    # Генерация фото
    is_img = any(k in t_low for k in ['image', 'photo', 'расм', 'фото', 'картинка', 'создай'])
    if is_img and len(t_low.split()) > 1:
        status_msg = await update.message.reply_text("💠 **Синтези нейронӣ оғоз ёфт...**")
        url = await asyncio.to_thread(sync_generate_image, text)
        if url: 
            await update.message.reply_photo(url, caption=f"🎨 Расм аз ҷониби {CREATOR_NAME}")
        else: 
            await update.message.reply_text("⛔️ Хатогӣ дар сервер.")
        return

    # Чат (Нейросеть)
    history = neural_core.get_memory(user_id)
    system_instruction = f"Your name is {BOT_NAME}. Created by {CREATOR_NAME} from {CREATOR_ORIGIN}."
    messages = [{"role": "system", "content": system_instruction}]
    for m in history[-5:]:
        messages.append({"role": "user", "content": m})

    # Выполняем запрос в отдельном потоке, чтобы бот не завис
    ans = await asyncio.to_thread(sync_chat_completion, messages)
    
    if ans:
        ans = neural_core.filter_identity(ans)
        await update.message.reply_text(ans)
    else:
        await update.message.reply_text("⚠️ Система муваққатан дастнорас аст.")

if __name__ == '__main__':
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('author', author_info))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    
    print(f"ULTIMATE CORE ONLINE. Logic Layers: {neural_core.logic_layers}")
    app.run_polling()
