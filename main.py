import asyncio
import sqlite3
import time
import random
import math
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# ============================
# 1. НАСТРОЙКИ И БАЗА ДАННЫХ
# ============================
BOT_TOKEN = "8821784841:AAFl-Rp4yOpr8EoAZBcQ2kol8Zxeg-q8Iqo"  # ЗАМЕНИТЬ!
ADMIN_IDS = [8792151915]        # ЗАМЕНИТЬ НА СВОЙ ID!

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

conn = sqlite3.connect('game_data.db')
cursor = conn.cursor()

# ============================
# 2. СОЗДАНИЕ ВСЕХ ТАБЛИЦ
# ============================
cursor.execute('''
    CREATE TABLE IF NOT EXISTS players (
        user_id INTEGER PRIMARY KEY,
        lvl INTEGER DEFAULT 1,
        exp INTEGER DEFAULT 0,
        money REAL DEFAULT 0.0,
        ore REAL DEFAULT 0.0,
        ether REAL DEFAULT 0.0,
        indigonium REAL DEFAULT 0.0,
        plasma REAL DEFAULT 0.0,
        fuel REAL DEFAULT 0.0,
        star_dust INTEGER DEFAULT 0,
        essence INTEGER DEFAULT 0,
        scrap INTEGER DEFAULT 0,
        sketches INTEGER DEFAULT 0,
        bones INTEGER DEFAULT 0,
        heatstone INTEGER DEFAULT 0,
        scales INTEGER DEFAULT 0,
        energy_cube INTEGER DEFAULT 0,
        negritos INTEGER DEFAULT 0,
        quantum INTEGER DEFAULT 0,
        palette INTEGER DEFAULT 0,
        materials INTEGER DEFAULT 0,
        potions INTEGER DEFAULT 0,
        pet_food INTEGER DEFAULT 0,
        water INTEGER DEFAULT 0,
        selected_mine INTEGER DEFAULT 0,
        mining_end_time REAL DEFAULT 0,
        clan_chance REAL DEFAULT 1.0,
        pickaxe_power REAL DEFAULT 1.0,
        pickaxe_lvl INTEGER DEFAULT 1,
        luck_lvl INTEGER DEFAULT 1,
        mine_time_lvl INTEGER DEFAULT 1,
        indy_quantity_lvl INTEGER DEFAULT 1,
        indy_chance_lvl INTEGER DEFAULT 1,
        max_hp INTEGER DEFAULT 100,
        current_hp INTEGER DEFAULT 100,
        regen_lvl INTEGER DEFAULT 1,
        dodge_lvl INTEGER DEFAULT 1,
        miss_lvl INTEGER DEFAULT 1,
        bosses_killed INTEGER DEFAULT 0,
        critical_dmg INTEGER DEFAULT 0,
        star_power INTEGER DEFAULT 0,
        auto_drill_owned INTEGER DEFAULT 0,
        auto_drill_power_lvl INTEGER DEFAULT 1,
        auto_drill_tank_lvl INTEGER DEFAULT 1,
        auto_drill_fuel REAL DEFAULT 0,
        auto_drill_next_time REAL DEFAULT 0,
        auto_drill_ore_module_lvl INTEGER DEFAULT 1,
        auto_drill_luck_module_lvl INTEGER DEFAULT 1,
        auto_drill_plasma_module_lvl INTEGER DEFAULT 1,
        auto_drill_eff_module_lvl INTEGER DEFAULT 1,
        pet_slots INTEGER DEFAULT 16
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS equipment (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        item_id TEXT,
        name TEXT,
        emoji TEXT,
        rarity TEXT,
        lvl INTEGER DEFAULT 1,
        durability INTEGER DEFAULT 70,
        max_durability INTEGER DEFAULT 70,
        FOREIGN KEY(user_id) REFERENCES players(user_id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        item_id TEXT,
        name TEXT,
        emoji TEXT,
        rarity TEXT,
        lvl INTEGER DEFAULT 1,
        FOREIGN KEY(user_id) REFERENCES players(user_id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS pets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        pet_id TEXT,
        name TEXT,
        emoji TEXT,
        ptype TEXT,
        rarity TEXT,
        lvl INTEGER DEFAULT 1,
        exp INTEGER DEFAULT 0,
        hunger INTEGER DEFAULT 100,
        thirst INTEGER DEFAULT 100,
        happiness INTEGER DEFAULT 100,
        energy INTEGER DEFAULT 100,
        age INTEGER DEFAULT 1,
        alive INTEGER DEFAULT 1,
        FOREIGN KEY(user_id) REFERENCES players(user_id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS clans (
        clan_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        prefix TEXT,
        description TEXT,
        lvl INTEGER DEFAULT 1,
        leader_id INTEGER,
        type TEXT DEFAULT 'open',
        min_lvl INTEGER DEFAULT 1,
        treasury REAL DEFAULT 0,
        medals INTEGER DEFAULT 0,
        premium INTEGER DEFAULT 0,
        max_members INTEGER DEFAULT 10
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS clan_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        clan_id INTEGER,
        user_id INTEGER,
        role TEXT DEFAULT 'Участник',
        medals INTEGER DEFAULT 0,
        FOREIGN KEY(clan_id) REFERENCES clans(clan_id),
        FOREIGN KEY(user_id) REFERENCES players(user_id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS achievements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        description TEXT,
        reward INTEGER
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS user_achievements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        achiev_id INTEGER,
        completed INTEGER DEFAULT 0,
        progress INTEGER DEFAULT 0,
        FOREIGN KEY(user_id) REFERENCES players(user_id),
        FOREIGN KEY(achiev_id) REFERENCES achievements(id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS runes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        rune_id TEXT,
        name TEXT,
        rarity TEXT,
        lvl INTEGER DEFAULT 1,
        FOREIGN KEY(user_id) REFERENCES players(user_id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS rune_slots (
        user_id INTEGER PRIMARY KEY,
        slot1 TEXT,
        slot2 TEXT,
        slot3 TEXT,
        FOREIGN KEY(user_id) REFERENCES players(user_id)
    )
''')

conn.commit()

# ============================
# 3. ФУНКЦИИ-ПОМОЩНИКИ
# ============================
def get_player(user_id):
    cursor.execute("SELECT * FROM players WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    if not user:
        cursor.execute('''INSERT INTO players (user_id) VALUES (?)''', (user_id,))
        conn.commit()
        cursor.execute("SELECT * FROM players WHERE user_id = ?", (user_id,))
        user = cursor.fetchone()
    return user

def format_number(num):
    if num < 1000: return f"{num:.2f}"
    elif num < 1_000_000: return f"{num/1000:.2f}K"
    elif num < 1_000_000_000: return f"{num/1_000_000:.2f}M"
    elif num < 1_000_000_000_000: return f"{num/1_000_000_000:.2f}B"
    elif num < 1e15: return f"{num/1e12:.2f}T"
    elif num < 1e18: return f"{num/1e15:.2f}Aa"
    else: return f"{num/1e18:.2f}Zz"

# ============================
# 4. ОСНОВНАЯ КЛАВИАТУРА
# ============================
main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="⛏ Добывать")],
        [KeyboardButton(text="🐲 Боссы"), KeyboardButton(text="⛏ Шахты")],
        [KeyboardButton(text="🎒 Рюкзак"), KeyboardButton(text="☀️ Меню")]
    ],
    resize_keyboard=True
)

# ============================
# 5. КОМАНДЫ И КНОПКИ
# ============================
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    get_player(message.from_user.id)
    text = (
        "Основные команды:\n\n"
        "Отобразить это сообщение /start\n"
        "Помощь по боту - Помощь\n"
        "Профиль - Профиль\n"
        "Магазин - Магазин\n"
        "Прочее - Прочее\n"
        "Пропала клавиатура - Старт\n\n"
        "🤗 Добавить бота в группу!"
    )
    await message.answer(text, reply_markup=main_kb)

@dp.message(lambda message: "добывать" in message.text.lower() or "⛏" in message.text)
async def cmd_digging(message: types.Message):
    await cmd_mine_status(message)

@dp.message(lambda message: "шахты" in message.text.lower() or "⛏" in message.text)
async def cmd_mines(message: types.Message):
    await show_mines(message)

@dp.message(lambda message: "рюкзак" in message.text.lower() or "🎒" in message.text)
async def cmd_bag(message: types.Message):
    await show_backpack(message)

@dp.message(lambda message: "меню" in message.text.lower() or "☀️" in message.text)
async def cmd_menu_button(message: types.Message):
    await open_main_menu(message)

@dp.message(lambda message: "боссы" in message.text.lower() or "🐲" in message.text)
async def cmd_bosses(message: types.Message):
    await show_bosses(message)

# ============================
# 6. ШАХТЫ
# ============================
MINES_DATA = [
    {"name": "🌿 Лесная чаща", "lvl": 1},
    {"name": "🪨 Каменный карьер", "lvl": 2},
    {"name": "💎 Алмазный рудник", "lvl": 3},
    {"name": "🔥 Лавовая пещера", "lvl": 4},
    {"name": "❄️ Ледяной грот", "lvl": 5},
    {"name": "🌊 Морская бездна", "lvl": 6},
    {"name": "⚡ Энергетический разлом", "lvl": 7},
    {"name": "🦴 Долина скелетов", "lvl": 8},
    {"name": "☢️ Урановая шахта", "lvl": 9},
    {"name": "🌀 Портальный переход", "lvl": 10},
    {"name": "🌋 Вулканический кратер", "lvl": 11},
    {"name": "👻 Призрачный рудник", "lvl": 12},
    {"name": "🌌 Космическая жила", "lvl": 13},
    {"name": "🐉 Логово дракона", "lvl": 14},
    {"name": "🏆 Тронный зал", "lvl": 15},
]

async def show_mines(message: types.Message):
    # Создаем клавиатуру через список списков
    buttons = [
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_menu")],
        [InlineKeyboardButton(text="⚡ Выбрать Максимальную", callback_data="choose_max")]
    ]
    # Шахты добавляем по 3 в ряд
    row = []
    for mine in MINES_DATA:
        row.append(InlineKeyboardButton(text=f"{mine['name']} (LVL {mine['lvl']})", callback_data=f"mine_{mine['lvl']}"))
        if len(row) == 3:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("🏞️ **Выбери шахту:**", reply_markup=kb, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data and c.data.startswith('mine_'))
async def process_mine_selection(callback_query: types.CallbackQuery):
    mine_lvl = int(callback_query.data.split('_')[1])
    mine_index = next((i for i, m in enumerate(MINES_DATA) if m["lvl"] == mine_lvl), 0)
    cursor.execute("UPDATE players SET selected_mine = ? WHERE user_id = ?", (mine_index, callback_query.from_user.id))
    conn.commit()
    await callback_query.answer(f"✅ Выбрана шахта: {MINES_DATA[mine_index]['name']}!", show_alert=True)
    await callback_query.message.delete()
    await cmd_mine_status(callback_query.message)

async def cmd_mine_status(message: types.Message):
    user = get_player(message.from_user.id)
    mine_index = user[23]
    end_time = user[24]
    pickaxe_power = user[26]
    mine_time_lvl = user[30]
    clan_chance = user[25]
    
    if mine_index < len(MINES_DATA):
        current_mine = MINES_DATA[mine_index]
        mine_name = current_mine["name"]
        mine_lvl = current_mine["lvl"]
    else:
        mine_name = "⛔ Не выбрана"
        mine_lvl = 0

    base_hours = 8.0
    time_mult = 1.0 - (mine_lvl * 0.01) - (mine_time_lvl * 0.001)
    if time_mult < 0.3: time_mult = 0.3
    total_sec = base_hours * 3600 * time_mult

    buttons = []
    if end_time > 0:
        remaining = int(end_time - time.time())
        if remaining <= 0:
            buttons.append([InlineKeyboardButton(text="🧺 Собрать", callback_data="collect_mine")])
            buttons.append([InlineKeyboardButton(text="⛏️ Добывать ещё", callback_data="restart_mining")])
        else:
            buttons.append([InlineKeyboardButton(text="⛔ Остановить", callback_data="stop_mining")])
    else:
        if mine_index < len(MINES_DATA):
            buttons.append([InlineKeyboardButton(text="⛏️ Начать копать!", callback_data="start_mining")])
        else:
            buttons.append([InlineKeyboardButton(text="⛏️ Выбрать шахту", callback_data="none")])

    buttons.append([
        InlineKeyboardButton(text="❌ Закрыть", callback_data="close_menu"),
        InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_mining")
    ])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)

    if end_time > 0:
        remaining = max(0, int(end_time - time.time()))
        h, m, s = remaining // 3600, (remaining % 3600) // 60, remaining % 60
        progress = 1.0 - (remaining / max(1, total_sec))
        ether_mined = (10 + mine_index) * pickaxe_power * 2.5 * progress
        indy_mined = (5 + mine_index) * pickaxe_power * 1.5 * progress
        strikes = int(progress * 100)
        text = f"⛏️ **Ты копаешь**\n...........\n🪓 Шахта: {mine_name}\n🔨 Мощность: ×{pickaxe_power:.2f}\n⏳ Осталось: {h}ч. {m}м. {s}с.\n...........\n⛏️ Ударов: {strikes}\n✨ Эфир: {ether_mined:.2f}\n💜 Индигониум: {indy_mined:.2f}"
    else:
        text = f"⛏️ **Копание**\n...........\n🪓 Шахта: {mine_name}\n🔨 Мощность: ×{pickaxe_power:.2f}\n📦 Шанс клада: ×{clan_chance:.2f}\n⏳ Время: {total_sec/3600:.1f}ч.\n...........\n*Отправься в шахту!*"

    await message.answer(text, reply_markup=kb, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data == 'refresh_mining')
async def refresh_mining(callback_query: types.CallbackQuery):
    await callback_query.answer()
    await cmd_mine_status(callback_query.message)

@dp.callback_query(lambda c: c.data == 'start_mining')
async def start_mining(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    mine_index = user[23]
    if mine_index >= len(MINES_DATA):
        await callback_query.answer("❌ Выбери шахту!", show_alert=True)
        return
    base_hours = 8.0
    time_mult = 1.0 - (MINES_DATA[mine_index]["lvl"] * 0.01) - (user[30] * 0.001)
    if time_mult < 0.3: time_mult = 0.3
    total_sec = base_hours * 3600 * time_mult
    cursor.execute("UPDATE players SET mining_end_time = ? WHERE user_id = ?", (time.time() + total_sec, callback_query.from_user.id))
    conn.commit()
    await callback_query.answer("⛏️ Добыча начата!", show_alert=True)
    await cmd_mine_status(callback_query.message)

@dp.callback_query(lambda c: c.data == 'stop_mining')
async def stop_mining(callback_query: types.CallbackQuery):
    cursor.execute("UPDATE players SET mining_end_time = ? WHERE user_id = ?", (time.time(), callback_query.from_user.id))
    conn.commit()
    await callback_query.answer("⏹️ Добыча остановлена!", show_alert=True)
    await cmd_mine_status(callback_query.message)

@dp.callback_query(lambda c: c.data == 'collect_mine')
async def collect_mine(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    end_time = user[24]
    if end_time == 0:
        await callback_query.answer("Нет добычи!", show_alert=True)
        return
    remaining = max(0, int(end_time - time.time()))
    mine_index = user[23]
    pickaxe_power = user[26]
    mine_time_lvl = user[30]
    base_hours = 8.0
    time_mult = 1.0 - (mine_index * 0.01) - (mine_time_lvl * 0.001)
    if time_mult < 0.3: time_mult = 0.3
    total_sec = base_hours * 3600 * time_mult
    progress = 1.0 - (remaining / max(1, total_sec))
    ether_reward = (10 + mine_index) * pickaxe_power * 2.5 * progress
    indy_reward = (5 + mine_index) * pickaxe_power * 1.5 * progress
    if random.random() < (0.05 * (user[25] + mine_index * 0.1)):
        bonus = ether_reward * 2
        ether_reward += bonus
    cursor.execute("UPDATE players SET ether = ether + ?, indigonium = indigonium + ?, mining_end_time = 0 WHERE user_id = ?", (ether_reward, indy_reward, callback_query.from_user.id))
    conn.commit()
    await callback_query.answer(f"✅ +{ether_reward:.1f} Эфира, +{indy_reward:.1f} Индигониума!", show_alert=True)
    await cmd_mine_status(callback_query.message)

@dp.callback_query(lambda c: c.data == 'restart_mining')
async def restart_mining(callback_query: types.CallbackQuery):
    await start_mining(callback_query)

# ============================
# 7. БОССЫ (СЛАЙМЫ)
# ============================
BOSSES_DATA = [
    {"name": "🟢 Малыш-Слайм", "drop": "Эскиз"},
    {"name": "🔵 Капелька-Слайм", "drop": "Эскиз"},
    {"name": "🟡 Светящийся Слайм", "drop": "Эскиз"},
    {"name": "🟣 Аморфный Слайм", "drop": "Эскиз"},
    {"name": "☠️ Скелет-Слайм", "drop": "Кости"},
    {"name": "🦴 Костяной Слайм", "drop": "Кости"},
    {"name": "💀 Слайм-Призрак", "drop": "Кости"},
    {"name": "🔥 Жгучий Слайм", "drop": "Кости"},
    {"name": "🪨 Каменный Слайм", "drop": "Жарколит"},
    {"name": "⚒️ Слайм-Голем", "drop": "Жарколит"},
    {"name": "🔮 Слайм-Хрусталь", "drop": "Жарколит"},
    {"name": "📦 Слайм-Кристалл", "drop": "Жарколит"},
    {"name": "🐉 Драконий Слайм", "drop": "Чешуя"},
    {"name": "🐍 Змеиный Слайм", "drop": "Чешуя"},
    {"name": "🦎 Ящеро-Слайм", "drop": "Чешуя"},
    {"name": "🌊 Слайм-Левиафан", "drop": "Чешуя"},
    {"name": "⚡ Электрический Слайм", "drop": "Энерго-Куб"},
    {"name": "🤖 Киборг-Слайм", "drop": "Энерго-Куб"},
    {"name": "🌀 Слайм-Измерение", "drop": "Энерго-Куб"},
    {"name": "🛸 Космо-Слайм", "drop": "Энерго-Куб"},
    {"name": "👑 Король Слаймов", "drop": "Негриты"},
    {"name": "💎 Алмазный Слайм", "drop": "Негриты"},
    {"name": "🌑 Слайм из Тьмы", "drop": "Негриты"},
    {"name": "🌀 Слайм Хаоса", "drop": "Негриты"},
]

async def show_bosses(message: types.Message):
    await message.answer("🧪 **Выбери слайма:**", reply_markup=get_bosses_keyboard(0))

def get_bosses_keyboard(page: int):
    per_page = 6
    start = page * per_page
    end = start + per_page
    page_bosses = BOSSES_DATA[start:end]
    
    buttons = []
    # Боссы (по 1 в ряд)
    for i, boss in enumerate(page_bosses):
        buttons.append([InlineKeyboardButton(text=f"🧬 {boss['name']}", callback_data=f"boss_{start+i}")])
    
    # Навигация
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"boss_page_{page-1}"))
    else:
        nav.append(InlineKeyboardButton(text="🔹", callback_data="none"))
    nav.append(InlineKeyboardButton(text=f"{page+1}/{(len(BOSSES_DATA)+per_page-1)//per_page}", callback_data="none"))
    if page < (len(BOSSES_DATA)+per_page-1)//per_page - 1:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"boss_page_{page+1}"))
    else:
        nav.append(InlineKeyboardButton(text="🔹", callback_data="none"))
    buttons.append(nav)
    
    buttons.append([InlineKeyboardButton(text="❌ Закрыть", callback_data="close_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

@dp.callback_query(lambda c: c.data and c.data.startswith('boss_page_'))
async def change_boss_page(callback_query: types.CallbackQuery):
    page = int(callback_query.data.split('_')[2])
    await callback_query.message.edit_reply_markup(reply_markup=get_bosses_keyboard(page))
    await callback_query.answer()

@dp.callback_query(lambda c: c.data and c.data.startswith('boss_') and not c.data.startswith('boss_page_'))
async def process_boss(callback_query: types.CallbackQuery):
    idx = int(callback_query.data.split('_')[1])
    boss = BOSSES_DATA[idx]
    drop_map = {
        "Эскиз": "sketches", "Кости": "bones", "Жарколит": "heatstone",
        "Чешуя": "scales", "Энерго-Куб": "energy_cube", "Негриты": "negritos"
    }
    col = drop_map.get(boss['drop'], "sketches")
    cursor.execute(f"UPDATE players SET {col} = {col} + 1, bosses_killed = bosses_killed + 1 WHERE user_id = ?", (callback_query.from_user.id,))
    conn.commit()
    await callback_query.answer(f"💥 Ты раздавил {boss['name']} и получил {boss['drop']}!", show_alert=True)
    await callback_query.message.edit_text(f"🧪 Победа над {boss['name']}!\n🎁 Дроп: {boss['drop']}", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 К слаймам", callback_data="back_to_bosses")]]))

@dp.callback_query(lambda c: c.data == 'back_to_bosses')
async def back_to_bosses(callback_query: types.CallbackQuery):
    await callback_query.message.edit_text("🧪 **Выбери слайма:**", reply_markup=get_bosses_keyboard(0))

# ============================
# 8. РЮКЗАК
# ============================
async def show_backpack(message: types.Message):
    user = get_player(message.from_user.id)
    text = f"🪨 **Руда**\n...........\nВсего: {format_number(user[4])}\n\n💜 **Индигониум**\nВсего: {format_number(user[6])}\n\n✨ **Эфир**\nВсего: {format_number(user[5])}"
    
    buttons = [
        [InlineKeyboardButton(text="💸 Продать", callback_data="sell_resources")],
        [
            InlineKeyboardButton(text="🪨 Руда", callback_data="inv_ore"),
            InlineKeyboardButton(text="🎨 Материалы", callback_data="inv_mats"),
            InlineKeyboardButton(text="🧪 Расходники", callback_data="inv_pots"),
            InlineKeyboardButton(text="🥩 Еда", callback_data="inv_food")
        ],
        [InlineKeyboardButton(text="❌ Закрыть", callback_data="close_menu")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(text, reply_markup=kb, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data.startswith('inv_'))
async def change_inv_tab(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    tab = callback_query.data.split('_')[1]
    text = {
        "ore": f"🪨 Руда: {format_number(user[4])}",
        "mats": f"🎨 Материалы: {user[21]}",
        "pots": f"🧪 Расходники: {user[22]}",
        "food": f"🥩 Еда: {user[23]}"
    }.get(tab, "Раздел")
    
    buttons = [
        [
            InlineKeyboardButton(text="🪨 Руда", callback_data="inv_ore"),
            InlineKeyboardButton(text="🎨 Материалы", callback_data="inv_mats"),
            InlineKeyboardButton(text="🧪 Расходники", callback_data="inv_pots"),
            InlineKeyboardButton(text="🥩 Еда", callback_data="inv_food")
        ],
        [InlineKeyboardButton(text="❌ Закрыть", callback_data="close_menu")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    await callback_query.message.edit_text(text, reply_markup=kb, parse_mode="Markdown")
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == 'sell_resources')
async def sell_ore(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    if user[4] > 0:
        earned = user[4] * 5.0
        cursor.execute("UPDATE players SET ore = 0, money = money + ? WHERE user_id = ?", (earned, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"💰 +{format_number(earned)} Zz!", show_alert=True)
    else:
        await callback_query.answer("🪨 Нет руды!", show_alert=True)
    await show_backpack(callback_query.message)

# ============================
# 9. МЕНЮ И УЛУЧШЕНИЯ
# ============================
async def open_main_menu(message: types.Message):
    buttons = []
    menu_items = [
        ("⭐ Уровень", "menu_lvl"), ("🔨 Улучшения", "menu_upgrades"),
        ("🔑 Кейсы", "menu_treasures"), ("🟥 Предметы", "menu_items"),
        ("🛡️ Экипировка", "menu_gear"), ("📦 Материалы", "menu_materials"),
        ("🐾 Питомцы", "menu_pets"), ("👥 Клан", "menu_clan"),
        ("⚡ Автобур", "menu_autofarm"), ("📊 Статистика", "menu_stats"),
        ("🌙 Торговец", "menu_trader"), ("❌ Закрыть", "close_menu")
    ]
    # Создаем ряды по 2 кнопки
    for i in range(0, len(menu_items), 2):
        row = []
        row.append(InlineKeyboardButton(text=menu_items[i][0], callback_data=menu_items[i][1]))
        if i + 1 < len(menu_items):
            row.append(InlineKeyboardButton(text=menu_items[i+1][0], callback_data=menu_items[i+1][1]))
        buttons.append(row)
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("☀️ **Главное меню**\nВыбери раздел:", reply_markup=kb, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data == 'menu_upgrades')
async def show_upgrades(callback_query: types.CallbackQuery):
    buttons = [
        [InlineKeyboardButton(text="🔨 Инструмент", callback_data="upg_tool")],
        [InlineKeyboardButton(text="🪙 Шахта", callback_data="upg_mine")],
        [InlineKeyboardButton(text="🔮 Индигониум", callback_data="upg_indy")],
        [InlineKeyboardButton(text="⚔️ Боевые", callback_data="upg_combat")],
        [InlineKeyboardButton(text="📦 Кейсы", callback_data="upg_cases")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_main_menu")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback_query.message.edit_text("🔨 **Улучшения**\nВыбери категорию:", reply_markup=kb, parse_mode="Markdown")
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == 'upg_tool')
async def upg_tool(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    buttons = []
    if user[28] < 20:
        buttons.append([InlineKeyboardButton(text="🔥 Мощность", callback_data="upg_power")])
    else:
        buttons.append([InlineKeyboardButton(text="🔥 Мощность [МАКС]", callback_data="none")])
    if user[29] < 20:
        buttons.append([InlineKeyboardButton(text="🍀 Удача", callback_data="upg_luck")])
    else:
        buttons.append([InlineKeyboardButton(text="🍀 Удача [МАКС]", callback_data="none")])
    buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_upgrades")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback_query.message.edit_text("🔨 **Инструмент**", reply_markup=kb, parse_mode="Markdown")
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == 'upg_power')
async def upg_power(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[28]
    if lvl >= 20: return
    need = 100 * (lvl ** 1.5)
    if user[6] >= need:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, pickaxe_lvl = pickaxe_lvl + 1 WHERE user_id = ?", (need, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Мощность {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer(f"❌ Нужно {format_number(need)} Индигониума!", show_alert=True)
    await upg_tool(callback_query)

@dp.callback_query(lambda c: c.data == 'upg_luck')
async def upg_luck(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[29]
    if lvl >= 20: return
    need = 100 * (lvl ** 1.65)
    if user[6] >= need:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, luck_lvl = luck_lvl + 1 WHERE user_id = ?", (need, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Удача {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer(f"❌ Нужно {format_number(need)} Индигониума!", show_alert=True)
    await upg_tool(callback_query)

@dp.callback_query(lambda c: c.data == 'upg_mine')
async def upg_mine(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[30]
    if lvl >= 1000: return
    need = (lvl * 2.5) + 500
    if user[6] >= need:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, mine_time_lvl = mine_time_lvl + 1 WHERE user_id = ?", (need, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Время копания {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer(f"❌ Нужно {format_number(need)} Индигониума!", show_alert=True)
    await show_upgrades(callback_query)

@dp.callback_query(lambda c: c.data == 'upg_indy')
async def upg_indy(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    buttons = []
    if user[31] < 20:
        buttons.append([InlineKeyboardButton(text="🔮 Количество Индигониума", callback_data="upg_indy_q")])
    else:
        buttons.append([InlineKeyboardButton(text="🔮 Количество Индигониума [МАКС]", callback_data="none")])
    if user[32] < 20:
        buttons.append([InlineKeyboardButton(text="🎯 Шанс выпадения", callback_data="upg_indy_c")])
    else:
        buttons.append([InlineKeyboardButton(text="🎯 Шанс выпадения [МАКС]", callback_data="none")])
    buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_upgrades")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback_query.message.edit_text("🔮 **Индигониум**", reply_markup=kb, parse_mode="Markdown")
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == 'upg_indy_q')
async def upg_indy_q(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[31]
    if lvl >= 20: return
    need = 100 * (lvl ** 1.8)
    if user[6] >= need:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, indy_quantity_lvl = indy_quantity_lvl + 1 WHERE user_id = ?", (need, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Количество Индигониума {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer(f"❌ Нужно {format_number(need)} Индигониума!", show_alert=True)
    await upg_indy(callback_query)

@dp.callback_query(lambda c: c.data == 'upg_indy_c')
async def upg_indy_c(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[32]
    if lvl >= 20: return
    need = 100 * (lvl ** 2.1)
    if user[6] >= need:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, indy_chance_lvl = indy_chance_lvl + 1 WHERE user_id = ?", (need, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Шанс выпадения {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer(f"❌ Нужно {format_number(need)} Индигониума!", show_alert=True)
    await upg_indy(callback_query)

@dp.callback_query(lambda c: c.data == 'upg_combat')
async def upg_combat(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    buttons = [
        [InlineKeyboardButton(text=f"❤️ Макс. ОЗ [{user[36]}/20]", callback_data="upg_hp")],
        [InlineKeyboardButton(text=f"💖 Реген [{user[37]}/20]", callback_data="upg_regen")],
        [InlineKeyboardButton(text=f"⚡ Уклонение [{user[38]}/20]", callback_data="upg_dodge")],
        [InlineKeyboardButton(text=f"🎯 Промах [{user[39]}/20]", callback_data="upg_miss")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu_upgrades")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback_query.message.edit_text("⚔️ **Боевые улучшения**", reply_markup=kb, parse_mode="Markdown")
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == 'upg_hp')
async def upg_hp(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[36]
    if lvl >= 20: return
    need_indy = 1000 * (lvl ** 1.8)
    need_bones = lvl * 5
    if user[6] >= need_indy and user[13] >= need_bones:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, bones = bones - ?, max_hp = max_hp + 55, regen_lvl = regen_lvl + 1 WHERE user_id = ?", (need_indy, need_bones, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Макс. ОЗ {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer("❌ Не хватает ресурсов!", show_alert=True)
    await upg_combat(callback_query)

@dp.callback_query(lambda c: c.data == 'upg_regen')
async def upg_regen(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[37]
    if lvl >= 20: return
    need_indy = 3800 * (lvl ** 2)
    need_heat = int(lvl * 3.6)
    if user[6] >= need_indy and user[14] >= need_heat:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, heatstone = heatstone - ?, regen_lvl = regen_lvl + 1 WHERE user_id = ?", (need_indy, need_heat, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Реген {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer("❌ Не хватает ресурсов!", show_alert=True)
    await upg_combat(callback_query)

@dp.callback_query(lambda c: c.data == 'upg_dodge')
async def upg_dodge(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[38]
    if lvl >= 20: return
    need_indy = 15000 * (lvl ** 1.4)
    need_essence = lvl * 2
    if user[6] >= need_indy and user[10] >= need_essence:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, essence = essence - ?, dodge_lvl = dodge_lvl + 1 WHERE user_id = ?", (need_indy, need_essence, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Уклонение {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer("❌ Не хватает ресурсов!", show_alert=True)
    await upg_combat(callback_query)

@dp.callback_query(lambda c: c.data == 'upg_miss')
async def upg_miss(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[39]
    if lvl >= 20: return
    need_indy = 25000 * (lvl ** 1.9)
    need_scrap = lvl * 10
    if user[6] >= need_indy and user[11] >= need_scrap:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, scrap = scrap - ?, miss_lvl = miss_lvl + 1 WHERE user_id = ?", (need_indy, need_scrap, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Промах {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer("❌ Не хватает ресурсов!", show_alert=True)
    await upg_combat(callback_query)

@dp.callback_query(lambda c: c.data == 'upg_cases')
async def upg_cases(callback_query: types.CallbackQuery):
    user = get_player(callback_query.from_user.id)
    lvl = user[29]
    if lvl >= 20: return
    need = 1000 * (lvl ** 2.6)
    if user[6] >= need:
        cursor.execute("UPDATE players SET indigonium = indigonium - ?, luck_lvl = luck_lvl + 1 WHERE user_id = ?", (need, callback_query.from_user.id))
        conn.commit()
        await callback_query.answer(f"✅ Шанс кейса {lvl+1}!", show_alert=True)
    else:
        await callback_query.answer(f"❌ Нужно {format_number(need)} Индигониума!", show_alert=True)
    await show_upgrades(callback_query)

@dp.callback_query(lambda c: c.data == 'back_to_main_menu')
async def back_to_main_menu(callback_query: types.CallbackQuery):
    await open_main_menu(callback_query.message)
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == 'close_menu')
async def close_menu(callback_query: types.CallbackQuery):
    await callback_query.answer("Меню закрыто")
    await callback_query.message.delete()

@dp.callback_query(lambda c: c.data == 'none' or c.data == 'choose_max')
async def not_impl(callback_query: types.CallbackQuery):
    await callback_query.answer("🚧 В разработке!", show_alert=True)

# ============================
# 10. АДМИН-ПАНЕЛЬ
# ============================
@dp.message(Command("admin"))
async def admin_panel(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("⛔ Доступ запрещён!")
        return
    
    buttons = [
        [InlineKeyboardButton(text="📊 Чекать игрока", callback_data="adm_check")],
        [InlineKeyboardButton(text="💰 Выдать ресурсы", callback_data="adm_give")],
        [InlineKeyboardButton(text="📦 Выдать кейс", callback_data="adm_case")],
        [InlineKeyboardButton(text="🛡️ Выдать экип", callback_data="adm_eq")],
        [InlineKeyboardButton(text="📥 Забрать ресурсы", callback_data="adm_take")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("🛠️ **Админ-панель**", reply_markup=kb, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data == 'adm_check')
async def adm_check(callback_query: types.CallbackQuery):
    if callback_query.from_user.id not in ADMIN_IDS: return
    await callback_query.message.answer("Введи ID игрока для проверки:")
    await callback_query.answer()

@dp.message(lambda message: message.from_user.id in ADMIN_IDS and message.text.isdigit())
async def adm_process_check(message: types.Message):
    uid = int(message.text)
    u = get_player(uid)
    if not u:
        await message.answer("❌ Игрок не найден.")
        return
    text = f"📊 **Статистика игрока {uid}**\nУровень: {u[1]}\nДенег: {format_number(u[3])}\nРуды: {format_number(u[4])}\nЭфира: {format_number(u[5])}\nИндигониума: {format_number(u[6])}\nПлазмы: {format_number(u[7])}"
    await message.answer(text)

# ============================
# 11. ЗАПУСК
# ============================
async def main():
    print("🤖 Бот запущен! ФИНАЛЬНАЯ ВЕРСИЯ")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())