"""
LAMINOX DIZAYN BOT
─────────────────────────────────────────────────────────
Mijozlar oshxona, shkaf va garderob variantlarini tanlaydi,
rang/material tanlaydi va bot mos render rasmini yuboradi.

Texnologiya: Python 3.11+ | Aiogram 3 | Railway
"""

import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    URLInputFile,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

# ─── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ─── Sozlamalar ───────────────────────────────────────────────────────────────
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
ADMIN_CHAT_ID: str = os.getenv("ADMIN_CHAT_ID", "")

# Rasmlar manbai:
#   - Agar RENDERS_BASE_URL berilgan bo'lsa, URL orqali yuklanadi
#     (GitHub raw yoki Cloudflare R2)
#   - Aks holda lokal "renders/" papkasidan olinadi
RENDERS_BASE_URL: str = os.getenv("RENDERS_BASE_URL", "").rstrip("/")
RENDERS_DIR: Path = Path("renders")

if not BOT_TOKEN:
    raise EnvironmentError("BOT_TOKEN muhit o'zgaruvchisi o'rnatilmagan!")

# ─── Ma'lumotlar ──────────────────────────────────────────────────────────────
CATEGORIES: dict[str, str] = {
    "oshxona":  "🍽 Oshxona",
    "shkaf":    "🚪 Shkaf",
    "garderob": "🧥 Garderob",
}

MODELS: dict[str, dict[str, str]] = {
    "oshxona": {
        "model1": "Oshxona 1",
        "model2": "Oshxona 2",
        "model3": "Oshxona 3",
    },
    "shkaf": {
        "model1": "Shkaf 1",
        "model2": "Shkaf 2",
        "model3": "Shkaf 3",
    },
    "garderob": {
        "model1": "Garderob 1",
        "model2": "Garderob 2",
        "model3": "Garderob 3",
    },
}

COLORS: dict[str, str] = {
    "yongoq":        "🤎 Yong'oq",
    "oq":            "🤍 Oq",
    "grafit":        "⚫ Grafit",
    "qora_mat":      "🖤 Qora mat",
    "eman":          "🟤 Eman",
    "kulrang":       "🌫 Kulrang",
    "krem":          "🥛 Krem",
    "tabiiy_yogoch": "🌰 Tabiiy yog'och",
    "oltin_eman":    "🔶 Oltin eman",
    "antrasit":      "⬛ Antrasit",
}

# ─── FSM holatlari ────────────────────────────────────────────────────────────
class DesignFlow(StatesGroup):
    choosing_category = State()
    choosing_model    = State()
    choosing_color    = State()
    viewing_result    = State()
    waiting_phone     = State()

# ─── Klaviaturalar ────────────────────────────────────────────────────────────
def kb_categories() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for key, label in CATEGORIES.items():
        b.button(text=label, callback_data=f"cat:{key}")
    b.adjust(1)
    return b.as_markup()


def kb_models(category: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for key, label in MODELS[category].items():
        b.button(text=label, callback_data=f"mdl:{key}")
    b.button(text="⬅️ Orqaga", callback_data="back:cat")
    b.adjust(1)
    return b.as_markup()


def kb_colors() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for key, label in COLORS.items():
        b.button(text=label, callback_data=f"clr:{key}")
    b.button(text="⬅️ Orqaga", callback_data="back:mdl")
    b.adjust(2)
    return b.as_markup()


def kb_result() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="📞 Menejer bilan bog'lanish", callback_data="act:contact")
    b.button(text="🔁 Boshqa rang tanlash",      callback_data="act:recolor")
    b.button(text="🏠 Bosh menyu",               callback_data="act:home")
    b.adjust(1)
    return b.as_markup()


def kb_phone() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Raqamimni yuborish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )

# ─── Yordamchi funksiyalar ────────────────────────────────────────────────────
def build_caption(category: str, model: str, color: str) -> str:
    return (
        "✅ <b>Siz tanlagan dizayn:</b>\n\n"
        f"🗂 Tur:   <b>{CATEGORIES[category]}</b>\n"
        f"📐 Model: <b>{MODELS[category][model]}</b>\n"
        f"🎨 Rang:  <b>{COLORS[color]}</b>\n\n"
        "<i>LAMINOX — premium mebel va rang tanlovi.</i>"
    )


async def send_design_result(target: Message, state: FSMContext) -> None:
    """Tanlangan dizayn rasmini chiqaradi. Lokal → URL → xato xabari."""
    data = await state.get_data()
    category = data["category"]
    model    = data["model"]
    color    = data["color"]
    caption  = build_caption(category, model, color)

    local_path = RENDERS_DIR / category / model / f"{color}.jpg"

    photo = None
    if local_path.exists():
        photo = FSInputFile(str(local_path))
    elif RENDERS_BASE_URL:
        url   = f"{RENDERS_BASE_URL}/renders/{category}/{model}/{color}.jpg"
        photo = URLInputFile(url, filename=f"{color}.jpg")
        logger.info("Rasm URL'dan yuklanmoqda: %s", url)

    await state.set_state(DesignFlow.viewing_result)

    if photo is None:
        logger.warning("Rasm topilmadi: %s", local_path)
        await target.answer(
            f"❌ Kechirasiz, bu kombinatsiya uchun rasm hali yuklanmagan.\n\n{caption}",
            parse_mode="HTML",
            reply_markup=kb_result(),
        )
        return

    try:
        await target.answer_photo(
            photo=photo,
            caption=caption,
            parse_mode="HTML",
            reply_markup=kb_result(),
        )
    except Exception as exc:
        logger.error("Rasm yuborib bo'lmadi: %s", exc)
        await target.answer(
            f"❌ Kechirasiz, bu kombinatsiya uchun rasm hali yuklanmagan.\n\n{caption}",
            parse_mode="HTML",
            reply_markup=kb_result(),
        )

# ─── Handler: /start ──────────────────────────────────────────────────────────
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(DesignFlow.choosing_category)
    await message.answer(
        "👋 <b>Assalomu alaykum! LAMINOX DIZAYN BOT'ga xush kelibsiz.</b>\n\n"
        "Mebelingiz turini tanlang va ranglarda qanday ko'rinishini oldindan ko'ring.",
        parse_mode="HTML",
        reply_markup=kb_categories(),
    )

# ─── Handler: Kategoriya tanlash ─────────────────────────────────────────────
async def on_category(callback: CallbackQuery, state: FSMContext) -> None:
    category = callback.data.split(":", 1)[1]
    if category not in CATEGORIES:
        await callback.answer("Noma'lum kategoriya.")
        return

    await state.update_data(category=category)
    await state.set_state(DesignFlow.choosing_model)
    await callback.message.edit_text(
        f"<b>{CATEGORIES[category]}</b> tanlandi.\n\nQaysi modelni ko'rmoqchisiz?",
        parse_mode="HTML",
        reply_markup=kb_models(category),
    )
    await callback.answer()

# ─── Handler: Model tanlash ───────────────────────────────────────────────────
async def on_model(callback: CallbackQuery, state: FSMContext) -> None:
    model    = callback.data.split(":", 1)[1]
    data     = await state.get_data()
    category = data.get("category", "oshxona")

    if model not in MODELS.get(category, {}):
        await callback.answer("Noma'lum model.")
        return

    await state.update_data(model=model)
    await state.set_state(DesignFlow.choosing_color)
    await callback.message.edit_text(
        f"<b>{MODELS[category][model]}</b> tanlandi.\n\nRang yoki materialini tanlang:",
        parse_mode="HTML",
        reply_markup=kb_colors(),
    )
    await callback.answer()

# ─── Handler: Rang tanlash ────────────────────────────────────────────────────
async def on_color(callback: CallbackQuery, state: FSMContext) -> None:
    color = callback.data.split(":", 1)[1]
    if color not in COLORS:
        await callback.answer("Noma'lum rang.")
        return

    await state.update_data(color=color)
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    await callback.answer()
    await send_design_result(callback.message, state)

# ─── Handler: Orqaga navigatsiya ─────────────────────────────────────────────
async def on_back_cat(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(DesignFlow.choosing_category)
    await callback.message.edit_text(
        "Mebelingiz turini tanlang:",
        reply_markup=kb_categories(),
    )
    await callback.answer()


async def on_back_mdl(callback: CallbackQuery, state: FSMContext) -> None:
    data     = await state.get_data()
    category = data.get("category", "oshxona")
    await state.set_state(DesignFlow.choosing_model)
    await callback.message.edit_text(
        f"<b>{CATEGORIES[category]}</b> — Model tanlang:",
        parse_mode="HTML",
        reply_markup=kb_models(category),
    )
    await callback.answer()

# ─── Handler: Natija amallar ─────────────────────────────────────────────────
async def on_act_contact(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(DesignFlow.waiting_phone)
    await callback.message.answer(
        "📞 <b>Telefon raqamingizni yuboring.</b>\n\n"
        "Menejerimiz tez orada siz bilan bog'lanadi.",
        parse_mode="HTML",
        reply_markup=kb_phone(),
    )
    await callback.answer()


async def on_act_recolor(callback: CallbackQuery, state: FSMContext) -> None:
    data     = await state.get_data()
    category = data.get("category", "oshxona")
    model    = data.get("model", "model1")
    await state.set_state(DesignFlow.choosing_color)
    await callback.message.answer(
        f"<b>{MODELS[category][model]}</b> — Yangi rang tanlang:",
        parse_mode="HTML",
        reply_markup=kb_colors(),
    )
    await callback.answer()


async def on_act_home(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(DesignFlow.choosing_category)
    await callback.message.answer(
        "🏠 <b>Bosh menyu</b>\n\nMebelingiz turini tanlang:",
        parse_mode="HTML",
        reply_markup=kb_categories(),
    )
    await callback.answer()

# ─── Handler: Telefon raqami ─────────────────────────────────────────────────
async def on_phone(message: Message, state: FSMContext, bot: Bot) -> None:
    if message.contact:
        phone = message.contact.phone_number
    else:
        phone = (message.text or "").strip()
        if not phone:
            await message.answer("Iltimos, telefon raqamingizni yuboring yoki tugmani bosing.")
            return

    data      = await state.get_data()
    category  = data.get("category", "")
    model     = data.get("model", "")
    color     = data.get("color", "")

    user      = message.from_user
    full_name = user.full_name if user else "Noma'lum"
    username  = f"@{user.username}" if (user and user.username) else "—"

    cat_label = CATEGORIES.get(category, category or "—")
    mdl_label = MODELS.get(category, {}).get(model, model or "—")
    clr_label = COLORS.get(color, color or "—")

    # Admin guruhiga lead yuborish
    if ADMIN_CHAT_ID:
        admin_text = (
            "🔔 <b>Yangi dizayn so'rovi!</b>\n\n"
            f"👤 Ism:      <b>{full_name}</b>\n"
            f"💬 Username: <b>{username}</b>\n"
            f"📞 Telefon:  <b>{phone}</b>\n\n"
            f"🗂 Tur:    <b>{cat_label}</b>\n"
            f"📐 Model:  <b>{mdl_label}</b>\n"
            f"🎨 Rang:   <b>{clr_label}</b>"
        )
        try:
            await bot.send_message(
                chat_id=int(ADMIN_CHAT_ID),
                text=admin_text,
                parse_mode="HTML",
            )
            logger.info("Lead admin guruhiga yuborildi: %s", phone)
        except Exception as exc:
            logger.error("Admin guruhiga xabar yuborib bo'lmadi: %s", exc)

    await state.set_state(DesignFlow.viewing_result)
    await message.answer(
        "✅ <b>Rahmat!</b>\n\nMenejerimiz tez orada siz bilan bog'lanadi.",
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove(),
    )

# ─── Asosiy funksiya ──────────────────────────────────────────────────────────
async def main() -> None:
    bot = Bot(token=BOT_TOKEN)
    dp  = Dispatcher(storage=MemoryStorage())

    # /start
    dp.message.register(cmd_start, CommandStart())

    # Kategoriya → model → rang
    dp.callback_query.register(on_category, F.data.startswith("cat:"))
    dp.callback_query.register(on_model,    F.data.startswith("mdl:"))
    dp.callback_query.register(on_color,    F.data.startswith("clr:"))

    # Orqaga tugmalari
    dp.callback_query.register(on_back_cat, F.data == "back:cat")
    dp.callback_query.register(on_back_mdl, F.data == "back:mdl")

    # Natija amallar
    dp.callback_query.register(on_act_contact, F.data == "act:contact")
    dp.callback_query.register(on_act_recolor, F.data == "act:recolor")
    dp.callback_query.register(on_act_home,    F.data == "act:home")

    # Telefon raqami (contact yoki text)
    dp.message.register(on_phone, DesignFlow.waiting_phone, F.contact | F.text)

    logger.info("LAMINOX DIZAYN BOT ishga tushmoqda...")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
