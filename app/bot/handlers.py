from datetime import date, datetime, timedelta, timezone

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    ErrorEvent,
    InlineKeyboardButton,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.bot.api import ApiError, api
from app.core.constants import SHOP_TZ

router = Router()

DAYS_AHEAD = 7

def menu_kb():
    kb = InlineKeyboardBuilder()
    kb.button(text="Записаться", callback_data="book")
    kb.button(text="Мои записи", callback_data="my")
    kb.adjust(1)
    return kb.as_markup()


def to_stamp(dt: datetime) -> str:
    """Время слота в UTC -> короткая строка для callback_data (лимит Telegram 64 байта)."""
    return dt.astimezone(timezone.utc).strftime("%Y%m%d%H")


def from_stamp(stamp: str) -> datetime:
    return datetime.strptime(stamp, "%Y%m%d%H").replace(tzinfo=timezone.utc)


def fmt(dt: datetime) -> str:
    """Показываем людям время барбершопа, а не UTC."""
    return dt.astimezone(SHOP_TZ).strftime("%d.%m в %H:%M")


def error_text(e: ApiError) -> str:
    if e.status == 0:
        return "Сервис записи временно недоступен. Попробуйте чуть позже."
    if e.status in (404, 409, 422):
        return e.detail
    return "Что-то пошло не так. Попробуйте ещё раз или нажмите /start."


async def on_api_error(event: ErrorEvent):
    """Общий обработчик: любая ApiError из любого хендлера попадает сюда."""
    text = error_text(event.exception)
    update = event.update
    if update.callback_query:
        await update.callback_query.answer(text, show_alert=True)
    elif update.message:
        await update.message.answer(text)


# ---------- регистрация ----------

@router.message(CommandStart())
async def cmd_start(message: Message):
    user = await api.get_user_by_telegram(message.from_user.id)
    if user:
        await message.answer(f"Привет, {user['full_name']}! Что делаем?", reply_markup=menu_kb())
        return
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Отправить номер телефона", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await message.answer("Для записи нужен ваш номер телефона. Нажмите кнопку ниже.", reply_markup=kb)


@router.message(F.contact)
async def on_contact(message: Message):
    contact = message.contact
    # защита от чужого контакта: Telegram сам кладёт в contact.user_id владельца номера
    if contact.user_id != message.from_user.id:
        await message.answer("Отправьте, пожалуйста, свой номер кнопкой, а не чужой контакт.")
        return
    phone = contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone
    try:
        await api.register_user(message.from_user.full_name[:100], phone, message.from_user.id)
    except ApiError as e:
        if e.status == 409:
            await message.answer(
                "Этот номер или аккаунт уже зарегистрирован. Если это ошибка, напишите администратору.",
                reply_markup=ReplyKeyboardRemove(),
            )
            return
        raise
    await message.answer("Готово, вы зарегистрированы!", reply_markup=ReplyKeyboardRemove())
    await message.answer("Что делаем?", reply_markup=menu_kb())


@router.callback_query(F.data == "menu")
async def show_menu(callback: CallbackQuery):
    await callback.message.edit_text("Что делаем?", reply_markup=menu_kb())
    await callback.answer()


# ---------- запись: барбер -> услуга -> день -> время ----------

@router.callback_query(F.data == "book")
async def choose_barber(callback: CallbackQuery):
    barbers = await api.get_barbers()
    kb = InlineKeyboardBuilder()
    for b in barbers:
        kb.button(text=b["name"], callback_data=f"barber:{b['id']}")
    kb.adjust(1)
    await callback.message.edit_text("Выберите барбера:", reply_markup=kb.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("barber:"))
async def choose_service(callback: CallbackQuery):
    barber_id = int(callback.data.split(":")[1])
    barbers = await api.get_barbers()
    barber = next((b for b in barbers if b["id"] == barber_id), None)
    if barber is None:
        await callback.answer("Барбер не найден", show_alert=True)
        return
    kb = InlineKeyboardBuilder()
    for s in barber["services"]:
        kb.button(text=f"{s['name']}, {s['price']} ₽", callback_data=f"svc:{barber_id}:{s['id']}")
    kb.adjust(1)
    await callback.message.edit_text(f"{barber['name']}: выберите услугу", reply_markup=kb.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("svc:"))
async def choose_day(callback: CallbackQuery):
    _, barber_id, service_id = callback.data.split(":")
    today = datetime.now(SHOP_TZ).date()
    kb = InlineKeyboardBuilder()
    for i in range(DAYS_AHEAD):
        d = today + timedelta(days=i)
        kb.button(text=d.strftime("%d.%m"), callback_data=f"day:{barber_id}:{service_id}:{d.strftime('%Y%m%d')}")
    kb.adjust(4)
    await callback.message.edit_text("Выберите день:", reply_markup=kb.as_markup())
    await callback.answer()


async def show_slots(callback: CallbackQuery, barber_id: int, service_id: int, day: date):
    """Показывает свободные часы дня. Вынесено в функцию, чтобы вызывать из двух мест."""
    slots = await api.get_slots(barber_id, day)
    kb = InlineKeyboardBuilder()
    for iso in slots:
        dt = datetime.fromisoformat(iso)
        kb.button(
            text=dt.astimezone(SHOP_TZ).strftime("%H:%M"),
            callback_data=f"slot:{barber_id}:{service_id}:{to_stamp(dt)}",
        )
    kb.adjust(4)
    kb.row(InlineKeyboardButton(text="В меню", callback_data="menu"))
    text = f"Свободное время на {day.strftime('%d.%m')}:" if slots else "На этот день мест нет. Выберите другой день."
    await callback.message.edit_text(text, reply_markup=kb.as_markup())


@router.callback_query(F.data.startswith("day:"))
async def choose_slot(callback: CallbackQuery):
    _, barber_id, service_id, day_str = callback.data.split(":")
    day = datetime.strptime(day_str, "%Y%m%d").date()
    await show_slots(callback, int(barber_id), int(service_id), day)
    await callback.answer()


@router.callback_query(F.data.startswith("slot:"))
async def confirm_screen(callback: CallbackQuery):
    _, barber_id, service_id, stamp = callback.data.split(":")
    kb = InlineKeyboardBuilder()
    kb.button(text="Подтвердить", callback_data=f"ok:{barber_id}:{service_id}:{stamp}")
    kb.button(text="Отмена", callback_data="menu")
    kb.adjust(2)
    await callback.message.edit_text(
        f"Записать вас на {fmt(from_stamp(stamp))}?", reply_markup=kb.as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("ok:"))
async def confirm_booking(callback: CallbackQuery):
    _, barber_id, service_id, stamp = callback.data.split(":")
    start_at = from_stamp(stamp)
    
    user = await api.get_user_by_telegram(callback.from_user.id)
    if user is None:
        await callback.answer("Сначала нажмите /start", show_alert=True)
        return
    try:
        appointment = await api.create_appointment(user["id"], int(barber_id), int(service_id), start_at)
    except ApiError as e:
        if e.status == 409:
            day = start_at.astimezone(SHOP_TZ).date()
            await show_slots(callback, int(barber_id), int(service_id), day)
            await callback.answer("Это время только что заняли, выберите другое", show_alert=True)
            return
        raise
    text = (
    f"Вы записаны на {fmt(start_at)}.\n"
    f"Стоимость: {appointment['price_at_booking']} ₽"
    )
    await callback.message.edit_text(text, reply_markup=menu_kb())
    await callback.answer()


# ---------- мои записи и отмена ----------

@router.callback_query(F.data == "my")
async def my_appointments(callback: CallbackQuery):
    user = await api.get_user_by_telegram(callback.from_user.id)
    if user is None:
        await callback.answer("Сначала нажмите /start", show_alert=True)
        return
    items = await api.list_appointments(user["id"])
    now = datetime.now(timezone.utc)
    active = [
        a for a in items
        if a["status"] == "booked" and datetime.fromisoformat(a["start_at"]) > now
    ]
    if not active:
        await callback.message.edit_text("У вас нет активных записей.", reply_markup=menu_kb())
        await callback.answer()
        return
    kb = InlineKeyboardBuilder()
    for a in active:
        start = datetime.fromisoformat(a["start_at"])
        kb.button(text=f"Отменить: {fmt(start)}", callback_data=f"cancel:{a['id']}")
    kb.button(text="В меню", callback_data="menu")
    kb.adjust(1)
    await callback.message.edit_text("Ваши записи (нажмите, чтобы отменить):", reply_markup=kb.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("cancel:"))
async def cancel(callback: CallbackQuery):
    appointment_id = int(callback.data.split(":")[1])
    user = await api.get_user_by_telegram(callback.from_user.id)
    if user is None:
        await callback.answer("Сначала нажмите /start", show_alert=True)
        return
    await api.cancel_appointment(appointment_id, user["id"])
    await callback.message.edit_text("Запись отменена.", reply_markup=menu_kb())
    await callback.answer()