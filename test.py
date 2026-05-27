from telethon import TelegramClient, events
import json

# ============================================
# API
# ============================================

api_id = 21151439
api_hash = "32d003f484a92cf1a5a015337e156e01"

client = TelegramClient(
    "nodehost_session",
    api_id,
    api_hash
)

# =========================================================
# РЕКУРСИВНОЕ ПРЕОБРАЗОВАНИЕ TLObject -> dict
# =========================================================

def tlobject_to_dict(obj):

    # primitive
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj

    # bytes
    if isinstance(obj, bytes):
        try:
            return obj.decode()
        except:
            return str(obj)

    # list
    if isinstance(obj, list):
        return [tlobject_to_dict(x) for x in obj]

    # telethon tl object
    if hasattr(obj, "to_dict"):
        data = obj.to_dict()

        return {
            key: tlobject_to_dict(value)
            for key, value in data.items()
        }

    # fallback
    return str(obj)


# =========================================================
# ПЕЧАТЬ ПОЛНОГО JSON КЛАВИАТУРЫ
# =========================================================

async def dump_message(event):

    message = event.message

    print("\n================================================")
    print("MESSAGE RECEIVED / EDITED")
    print("================================================\n")

    # Полный raw json сообщения
    raw_message = tlobject_to_dict(message)

    print("FULL MESSAGE JSON:\n")

    print(
        json.dumps(
            raw_message,
            indent=4,
            ensure_ascii=False
        )
    )

    print("\n================================================\n")

    # Дополнительно отдельно keyboard
    if message.reply_markup:

        print("KEYBOARD JSON:\n")

        keyboard_json = tlobject_to_dict(
            message.reply_markup
        )

        print(
            json.dumps(
                keyboard_json,
                indent=4,
                ensure_ascii=False
            )
        )

        print("\n================================================\n")


# =========================================================
# NEW MESSAGE
# =========================================================

@client.on(events.NewMessage(chats="@nodehost_bot"))
async def new_message_handler(event):

    await dump_message(event)


# =========================================================
# MESSAGE EDIT
# =========================================================

@client.on(events.MessageEdited(chats="@nodehost_bot"))
async def edited_message_handler(event):

    await dump_message(event)


# =========================================================
# START
# =========================================================

async def main():

    await client.start()

    me = await client.get_me()

    print(f"\nАвторизован как: {me.first_name}")
    print("Ожидание сообщений...\n")

    await client.run_until_disconnected()


with client:
    client.loop.run_until_complete(main())