import time
from functools import wraps

# user_id: timestamp
cooldowns = {}


def callback_cooldown(seconds: int = 5):

    def decorator(handler):

        @wraps(handler)
        async def wrapper(callback, *args, **kwargs):

            user_id = callback.from_user.id

            current_time = time.time()

            last_click = cooldowns.get(user_id, 0)

            # проверка cooldown
            if current_time - last_click < seconds:

                remaining = round(
                    seconds - (current_time - last_click),
                    1
                )

                return await callback.answer(
                    f"⏳ Не так быстро. Подождите {remaining} сек.",
                    show_alert=False
                )

            # обновляем время
            cooldowns[user_id] = current_time

            return await handler(
                callback,
                *args,
                **kwargs
            )

        return wrapper

    return decorator