#!/usr/bin/env python3
"""Создание администратора веб-панели. Из корня проекта:
   python3 -m admin_panel.scripts.create_admin --username admin --password secret
"""
import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from admin_panel.core.security import hash_password
from data.config import db


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--role", default="owner", choices=("admin", "owner"))
    args = parser.parse_args()

    if len(args.password) < 8:
        print("Пароль не короче 8 символов")
        sys.exit(1)

    await db.setup()
    try:
        if await db.admin_username_exists(args.username):
            print("Администратор уже существует")
            return

        await db.admin_create(args.username, hash_password(args.password), args.role)
        print(f"Администратор '{args.username}' создан")
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
