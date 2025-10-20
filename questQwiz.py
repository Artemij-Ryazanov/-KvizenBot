from aiogram import types
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from database import get_quiz_index, update_quiz_index_and_score, reset_quiz, get_score
from config import DB_NAME



# Вопросы (остаются без изменений)
quiz_data = [
    {
        'question': 'Что такое Python?',
        'options': ['Язык программирования', 'Тип данных', 'Музыкальный инструмент', 'Змея на английском'],
        'correct_option': 0
    },
    {
        'question': 'Какой тип данных используется для хранения целых чисел?',
        'options': ['int', 'float', 'str', 'natural'],
        'correct_option': 0
    },
    {   'question': 'Какого языка программирования не существует?',
        'options': ['JavaScript', 'Java','Jaguar','Python'],
        'correct_option': 2
    },
    {   'question': 'Что такое "обучающая выборка" в машинном обучении?',
        'options': ['Данные, на которых модель учится находить закономерности',
                     'Данные, которые модель никогда не видит',
                     'Готовые ответы, которые выдаёт модель',
                     'Ошибки модели после обучения'],
        'correct_option': 0
    },
    {   'question': 'Какой метод в scikit-learn используется для обучения модели?',
        'options': ['.predict()', '.fit()','.train()','learn()'],
        'correct_option': 1
    },
    {   'question': 'Что делает функция pd.read_csv() из библиотеки pandas?',
        'options': ['Сохраняет данные в CSV-файл',
                     'Строит график по данным',
                     'Загружает данные из CSV-файла в таблицу',
                     'Удаляет пропущенные значения'],
        'correct_option': 2
    },
    {   'question': 'Зачем нужна функция train_test_split?',
        'options': ['Чтобы ускорить обучение модели',
                     'Чтобы разделить данные на обучение и проверку',
                     'Чтобы визуализировать данные',
                     'Чтобы удалить дубликаты из датасета'],
        'correct_option': 1
    },
    {   'question': 'Какой из этих параметров помогает избежать "переобучения" в деревьях решений?',
        'options': ['max_depth', 'learning_rate','n_clusters','random_state'],
        'correct_option': 0
    },
    {   'question': 'Зачем в проектах используют виртуальные окружения (например, venv)?',
        'options': ['Чтобы ускорить обучение модели',
                     'Чтобы изолировать зависимости одного проекта от других',
                     'Чтобы автоматически обновлять Python',
                     'Чтобы скрыть исходный код от других'],
        'correct_option': 1
    },
    {   'question': 'Почему важно разделять данные на обучающую, валидационную и тестовую выборки?',
        'options': ['Чтобы уменьшить размер датасета',
                     'Чтобы модель не "запомнила" данные и правильно оценивалась на новых',
                     'Чтобы ускорить загрузку данных',
                     'Чтобы избежать использования pandas'],
        'correct_option': 1
    }
]


def generate_options_keyboard(options):
    builder = InlineKeyboardBuilder()
    for i, option in enumerate(options):
        builder.add(types.InlineKeyboardButton(
            text=option,
            callback_data=f"answer_{i}"  # Передаём ИНДЕКС ответа
        ))
    builder.adjust(1)
    return builder.as_markup()

async def get_question(message, user_id):
    current_index = await get_quiz_index(user_id)
    if current_index >= len(quiz_data):
        return
    question = quiz_data[current_index]
    kb = generate_options_keyboard(question['options'])
    await message.answer(question['question'], reply_markup=kb)

async def new_quiz(message):
    user_id = message.from_user.id
    await reset_quiz(user_id, len(quiz_data))
    await get_question(message, user_id)

# === НОВЫЕ ХЭНДЛЕРЫ ===

async def cmd_start(message: types.Message):
    builder = ReplyKeyboardBuilder()
    builder.add(types.KeyboardButton(text="Начать игру"))
    await message.answer("Добро пожаловать в квиз!", reply_markup=builder.as_markup(resize_keyboard=True))

async def cmd_quiz(message: types.Message):
    await message.answer("Давайте начнём квиз!")
    await new_quiz(message)

async def show_stats(message: types.Message):
    user_id = message.from_user.id
    score, total = await get_score(user_id)
    if total == 0:
        await message.answer("Вы ещё не проходили квиз.")
    else:
        await message.answer(f"Ваш последний результат: {score} из {total}")

# === ОБРАБОТКА ОТВЕТОВ ===

async def handle_answer(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    current_index = await get_quiz_index(user_id)
    
    if current_index >= len(quiz_data):
        await callback.answer("Квиз уже завершён!")
        return

    question = quiz_data[current_index]
    correct_index = question['correct_option']
    selected_index = int(callback.data.split("_")[1])
    selected_text = question['options'][selected_index]
    is_correct = (selected_index == correct_index)

    # 1. Удаляем кнопки, оставляем текст выбора
    await callback.bot.edit_message_text(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id,
        text=f"{question['question']}\n\nВы выбрали: {selected_text}"
    )

    # 2. Отправляем результат
    if is_correct:
        await callback.message.answer("✅ Верно!")
        new_score = (await get_score(user_id))[0] + 1
    else:
        correct_text = question['options'][correct_index]
        await callback.message.answer(f"❌ Неправильно.\nПравильный ответ: {correct_text}")
        new_score = (await get_score(user_id))[0]

    # 3. Обновляем прогресс
    next_index = current_index + 1
    await update_quiz_index_and_score(user_id, next_index, new_score, len(quiz_data))

    # 4. Следующий вопрос или завершение
    if next_index < len(quiz_data):
        await get_question(callback.message, user_id)
    else:
        await callback.message.answer(f"🎉 Квиз завершён!\nВаш результат: {new_score} из {len(quiz_data)}")