from aiogram.types import *



def kbMainAdmin():

    key = [
            [
                KeyboardButton(text="Клиент панель"),
            ],
            [
                KeyboardButton(text="RemnaWave панель"),
            ],
            [
                KeyboardButton(text="Маркетинг"),
                KeyboardButton(text="Статистика"),
            ],
            [
                KeyboardButton(text="Пользователи"),
                KeyboardButton(text="Настройки"),      
            ]
        ]

    keyReplayAdmin = ReplyKeyboardMarkup(
        keyboard=key,
        resize_keyboard=True,
        input_field_placeholder="Действуйте!"
    )

    return keyReplayAdmin


#exmo garantex

kbSetting= [
    [
        KeyboardButton(text="↩️ Back")
    ],
    [
        KeyboardButton(text="✍🏻 Приветствие"),
        KeyboardButton(text="✍🏻 FAQ"),
    ],
    [
        KeyboardButton(text="🔧 Работа бота"),
        KeyboardButton(text="💭 Чат")
    ]
]

keySettingsAdmin = ReplyKeyboardMarkup(
    keyboard=kbSetting,
    resize_keyboard=True,
    input_field_placeholder="Действуйте!"
)