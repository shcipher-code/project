import asyncpg, asyncio
from typing import List
from datetime import datetime
from asyncpg import Pool, Record
from loguru import logger
import json


class DictRecord(Record):
    def __getitem__(self, key):
        value = super().__getitem__(key)
        if isinstance(value, Record):
            return DictRecord(value)
        return value

    def to_dict(self):
        return self._convert_records_to_dicts(dict(super().items()))

    def _convert_records_to_dicts(self, obj):
        if isinstance(obj, dict):
            return {k: self._convert_records_to_dicts(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_records_to_dicts(item) for item in obj]
        elif isinstance(obj, Record):
            return dict(obj)
        else:
            return obj

    def __repr__(self):
        return str(self.to_dict())


class DB:
    db: Pool

    def __init__(self, host: str, port: int, user: str, password: str, db_name: str) -> None:
        self._host = host
        self._port = port
        self._user = user
        self._password = password
        self._db_name = db_name

    async def close(self) -> None:
        await self.db.close()
        logger.warning("Соединение с базой данных завершено!")

    async def setup(self) -> None:
        self.db = await asyncpg.create_pool(
            host=self._host, port=self._port, user=self._user,
            password=self._password, database=self._db_name,
            record_class=DictRecord, init=self._init_database
        )
        logger.success("Соединение с базой данных успешно установлено!")

    @staticmethod
    async def _init_database(db: asyncpg.Connection) -> None:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"users\"(
                _id BIGINT NOT NULL PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                role TEXT DEFAULT 'user',
                referrer_id BIGINT DEFAULT NULL,
                balance BIGINT DEFAULT 0,
                referal_precent BIGINT DEFAULT 25,
                documents_accepted BOOLEAN DEFAULT False,
                created_at TIMESTAMP DEFAULT now(),
                updated_at TIMESTAMP DEFAULT now()
        )""")

        
        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"servers\"(
                _id BIGINT PRIMARY KEY,
                ip TEXT,
                login TEXT,
                password TEXT,
                port TEXT,
                country TEXT,
                created_at TIMESTAMP DEFAULT now(),
                updated_at TIMESTAMP DEFAULT now()
        )""")

        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"subs\"(
                _id BIGSERIAL PRIMARY KEY,
                user_id BIGINT,
                uuid TEXT,
                short_uuid TEXT,
                sub_link TEXT,
                device_count BIGINT,
                expire_at TIMESTAMPTZ,
                updated_sub TIMESTAMP DEFAULT now(),
                created_at TIMESTAMP DEFAULT now(),
                updated_at TIMESTAMP DEFAULT now()
        )""")
        

        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"payment_orders\"(
                _id BIGSERIAL PRIMARY KEY,
                user_id BIGINT,
                order_id TEXT,
                product_data JSONB NOT NULL,
                payment_type TEXT,
                payment_method TEXT,
                amount REAL NOT NULL,
                status TEXT DEFAULT 'created',
                created_at TIMESTAMP DEFAULT now(),
                updated_at TIMESTAMP DEFAULT now()
        )""")


        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"settings\"(
                _id BIGINT PRIMARY KEY,
                autobuyer BOOLEAN DEFAULT False,
                tech_work BOOLEAN DEFAULT False
        )""")

        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"admin_users\"(
                id SERIAL PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                totp_secret TEXT,
                totp_enabled BOOLEAN DEFAULT False,
                backup_codes JSONB DEFAULT '[]'::jsonb,
                role TEXT DEFAULT 'admin',
                is_active BOOLEAN DEFAULT True,
                created_at TIMESTAMPTZ DEFAULT now(),
                updated_at TIMESTAMPTZ DEFAULT now()
        )""")

        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"admin_sessions\"(
                id UUID PRIMARY KEY,
                admin_id INTEGER REFERENCES admin_users(id) ON DELETE CASCADE,
                ip_address TEXT,
                user_agent TEXT,
                created_at TIMESTAMPTZ DEFAULT now(),
                expires_at TIMESTAMPTZ NOT NULL,
                revoked_at TIMESTAMPTZ
        )""")

        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"admin_audit_log\"(
                id BIGSERIAL PRIMARY KEY,
                admin_id INTEGER,
                action TEXT NOT NULL,
                details JSONB DEFAULT '{}',
                ip_address TEXT,
                created_at TIMESTAMPTZ DEFAULT now()
        )""")

        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"promocodes\"(
                id SERIAL PRIMARY KEY,
                code TEXT UNIQUE NOT NULL,
                discount_percent INTEGER DEFAULT 0,
                discount_amount INTEGER DEFAULT 0,
                max_uses INTEGER,
                used_count INTEGER DEFAULT 0,
                is_active BOOLEAN DEFAULT True,
                expires_at TIMESTAMPTZ,
                created_at TIMESTAMPTZ DEFAULT now()
        )""")

        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"promocode_uses\"(
                id BIGSERIAL PRIMARY KEY,
                promocode_id INTEGER REFERENCES promocodes(id) ON DELETE CASCADE,
                user_id BIGINT NOT NULL UNIQUE,
                used_at TIMESTAMPTZ DEFAULT now()
        )""")

        await db.execute("""
            ALTER TABLE \"promocodes\" ADD COLUMN IF NOT EXISTS promo_type TEXT DEFAULT 'balance'
        """)
        await db.execute("""
            ALTER TABLE \"promocodes\" ADD COLUMN IF NOT EXISTS balance_amount INTEGER DEFAULT 0
        """)
        await db.execute("""
            ALTER TABLE \"promocodes\" ADD COLUMN IF NOT EXISTS max_activations INTEGER
        """)
        await db.execute("""
            ALTER TABLE \"promocodes\" ADD COLUMN IF NOT EXISTS valid_from TIMESTAMPTZ
        """)
        await db.execute("""
            ALTER TABLE \"users\" ADD COLUMN IF NOT EXISTS banned BOOLEAN DEFAULT False
        """)
        await db.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS promocode_uses_one_per_user
            ON promocode_uses(user_id)
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"broadcast_jobs\"(
                id SERIAL PRIMARY KEY,
                admin_id INTEGER,
                message_text TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                total_users INTEGER DEFAULT 0,
                sent_count INTEGER DEFAULT 0,
                failed_count INTEGER DEFAULT 0,
                created_at TIMESTAMPTZ DEFAULT now(),
                finished_at TIMESTAMPTZ
        )""")

        await db.execute("""
            CREATE TABLE IF NOT EXISTS \"bot_prices\"(
                key TEXT PRIMARY KEY,
                value JSONB NOT NULL,
                updated_at TIMESTAMPTZ DEFAULT now()
        )""")

        await db.execute("SET TIME ZONE 'Europe/Moscow'")


    async def get_all_referral_payments(self, user_id: int):
        response = await self.db.fetch(
            """
            SELECT *
            FROM payment_orders
            WHERE user_id = $1 AND payment_type = $2
            """,
            user_id, 'referral'
        )

        return [row.to_dict() for row in response]


    async def get_all_referrers(self, user_id: int):
        response = await self.db.fetch(
            """
            SELECT *
            FROM users
            WHERE referrer_id = $1
            """,
            user_id
        )

        return [row.to_dict() for row in response]


    async def update_user_balace(self, user_id: int, new_balance: int):
        await self.db.execute('UPDATE users SET balance = $1 WHERE _id = $2', new_balance, user_id)



    async def update_user_documents_accepted(self, user_id: int):
        await self.db.execute('UPDATE users SET documents_accepted = $1 WHERE _id = $2', True, user_id)


    # =========================================================
    # Получить все платежные заказы
    # =========================================================
    async def get_all_payment_orders(self) -> list:
        response = await self.db.fetch(
            """
            SELECT *
            FROM payment_orders
            ORDER BY created_at DESC
            """
        )

        return [row.to_dict() for row in response]


    # =========================================================
    # Получить все платежные заказы пользователя
    # =========================================================
    async def get_all_payment_orders_user(self, user_id: int) -> list:
        response = await self.db.fetch(
            """
            SELECT *
            FROM payment_orders
            WHERE user_id = $1
            ORDER BY created_at DESC
            """,
            user_id
        )

        return [row.to_dict() for row in response]


    # =========================================================
    # Получить платежный заказ по _id
    # =========================================================
    async def get_payment_order_by_id(self, payment_order_id: int) -> dict | None:
        response = await self.db.fetchrow(
            """
            SELECT *
            FROM payment_orders
            WHERE _id = $1
            """,
            payment_order_id
        )

        return response.to_dict() if response else None


    # =========================================================
    # Получить платежный заказ по order_id
    # =========================================================
    async def get_payment_order_by_order_id(self, order_id: str) -> dict | None:
        response = await self.db.fetchrow(
            """
            SELECT *
            FROM payment_orders
            WHERE order_id = $1
            """,
            order_id
        )

        return response.to_dict() if response else None


    # =========================================================
    # Получить платежный заказ пользователя по order_id
    # =========================================================
    async def get_payment_order_user(
        self,
        user_id: int,
        order_id: str
    ) -> dict | None:
        response = await self.db.fetchrow(
            """
            SELECT *
            FROM payment_orders
            WHERE user_id = $1
            AND order_id = $2
            """,
            user_id,
            order_id
        )

        return response.to_dict() if response else None


    # =========================================================
    # Проверка существует ли платежный заказ по order_id
    # =========================================================
    async def payment_order_existence(self, order_id: str) -> bool:
        response = await self.db.fetchval(
            """
            SELECT EXISTS(
                SELECT 1
                FROM payment_orders
                WHERE order_id = $1
            )
            """,
            order_id
        )

        return response


    # =========================================================
    # Проверка существует ли платежный заказ пользователя
    # =========================================================
    async def payment_order_user_existence(
        self,
        user_id: int,
        order_id: str
    ) -> bool:
        response = await self.db.fetchval(
            """
            SELECT EXISTS(
                SELECT 1
                FROM payment_orders
                WHERE user_id = $1
                AND order_id = $2
            )
            """,
            user_id,
            order_id
        )

        return response


    # =========================================================
    # Создание платежного заказа
    # =========================================================
    async def create_payment_order(
        self,
        user_id: int,
        order_id: str,
        product_data: dict,
        payment_type: str,
        payment_method: str,
        amount: float
    ) -> dict:
        response = (
            await self.db.fetchrow(
                """
                INSERT INTO payment_orders(
                    user_id,
                    order_id,
                    product_data,
                    payment_type,
                    payment_method,
                    amount
                )
                VALUES($1, $2, $3::jsonb, $4, $5, $6)
                RETURNING *
                """,
                user_id,
                order_id,
                json.dumps(product_data),
                payment_type,
                payment_method,
                amount
            )
        ).to_dict()

        return response


    # =========================================================
    # Обновление product_data
    # =========================================================
    async def update_payment_order_product_data(
        self,
        order_id: str,
        product_data: dict
    ) -> dict | None:
        await self.db.execute(
            """
            UPDATE payment_orders
            SET
                product_data = $1::jsonb,
                updated_at = now()
            WHERE order_id = $2
            """,
            json.dumps(product_data),
            order_id
        )

        return await self.get_payment_order_by_order_id(order_id)


    # =========================================================
    # Обновление типа платежа
    # =========================================================
    async def update_payment_type(
        self,
        order_id: str,
        payment_type: str
    ) -> dict | None:
        await self.db.execute(
            """
            UPDATE payment_orders
            SET
                payment_type = $1,
                updated_at = now()
            WHERE order_id = $2
            """,
            payment_type,
            order_id
        )

        return await self.get_payment_order_by_order_id(order_id)


    # =========================================================
    # Обновление метода платежа
    # =========================================================
    async def update_payment_method(
        self,
        order_id: str,
        payment_method: str
    ) -> dict | None:
        await self.db.execute(
            """
            UPDATE payment_orders
            SET
                payment_method = $1,
                updated_at = now()
            WHERE order_id = $2
            """,
            payment_method,
            order_id
        )

        return await self.get_payment_order_by_order_id(order_id)


    # =========================================================
    # Обновление суммы платежа
    # =========================================================
    async def update_payment_amount(
        self,
        order_id: str,
        amount: float
    ) -> dict | None:
        await self.db.execute(
            """
            UPDATE payment_orders
            SET
                amount = $1,
                updated_at = now()
            WHERE order_id = $2
            """,
            amount,
            order_id
        )

        return await self.get_payment_order_by_order_id(order_id)


    # =========================================================
    # Обновление всех данных платежного заказа
    # =========================================================
    async def update_payment_order(
        self,
        order_id: str,
        product_data: dict,
        payment_type: str,
        payment_method: str,
        amount: float
    ) -> dict | None:
        await self.db.execute(
            """
            UPDATE payment_orders
            SET
                product_data = $1::jsonb,
                payment_type = $2,
                payment_method = $3,
                amount = $4,
                updated_at = now()
            WHERE order_id = $5
            """,
            json.dumps(product_data),
            payment_type,
            payment_method,
            amount,
            order_id
        )

        return await self.get_payment_order_by_order_id(order_id)


    # =========================================================
    # Удаление платежного заказа по order_id
    # =========================================================
    async def delete_payment_order(self, order_id: str):
        await self.db.execute(
            """
            DELETE FROM payment_orders
            WHERE order_id = $1
            """,
            order_id
        )


    # =========================================================
    # Удаление всех платежных заказов пользователя
    # =========================================================
    async def delete_payment_orders_user(self, user_id: int):
        await self.db.execute(
            """
            DELETE FROM payment_orders
            WHERE user_id = $1
            """,
            user_id
        )



    # =========================================================
    # Получить все подписки
    # =========================================================
    async def get_all_subs(self) -> list:

        response = await self.db.fetch(
            "SELECT * FROM subs"
        )

        return [row.to_dict() for row in response]
    
    async def get_all_subs_user(self, user_id: int) -> list:

        response = await self.db.fetch(
            "SELECT * FROM subs WHERE user_id::bigint = $1",
            int(user_id),
        )

        return [row.to_dict() for row in response]
    

    async def get_sub_info_user(self, user_id: int, short_uuid: str):

        response = await self.db.fetchrow(
            "SELECT * FROM subs WHERE user_id::bigint = $1 AND short_uuid = $2",
            int(user_id),
            str(short_uuid),
        )
        return response.to_dict() if response else None


    # =========================================================
    # Получить подписку по user_id
    # =========================================================
    async def get_sub_info(self, user_id: int) -> dict | None:

        response = await self.db.fetchrow(
            """
            SELECT * FROM subs
            WHERE user_id = $1
            """,
            user_id
        )

        return response.to_dict() if response else None


    # =========================================================
    # Проверка существует ли подписка
    # =========================================================
    async def sub_existence(self, user_id: int) -> bool:

        response = await self.db.fetchval(
            """
            SELECT EXISTS(
                SELECT 1
                FROM subs
                WHERE user_id=$1
            )
            """,
            user_id
        )

        return response


    # =========================================================
    # Создание подписки
    # =========================================================
    async def create_sub(
        self,
        user_id: int,
        uuid: str,
        short_uuid: str,
        sub_link: str,
        device_count: int,
        expire_at: datetime
    ) -> dict:

        response = (
            await self.db.fetchrow(
                """
                INSERT INTO subs(
                    user_id,
                    uuid,
                    short_uuid,
                    sub_link,
                    device_count,
                    expire_at
                )
                VALUES($1, $2, $3, $4, $5, $6)
                RETURNING *
                """,
                user_id,
                uuid,
                short_uuid,
                sub_link,
                device_count,
                expire_at
            )
        ).to_dict()

        return response


    # =========================================================
    # Обновление ссылки подписки
    # =========================================================
    async def update_sub_link(
        self,
        user_id: int,
        sub_link: str
    ) -> dict:

        await self.db.execute(
            """
            UPDATE subs
            SET
                sub_link=$1,
                updated_at=now()
            WHERE user_id=$2
            """,
            sub_link,
            user_id
        )

        return await self.get_sub_info(user_id)


    # =========================================================
    # Обновление даты окончания подписки
    # =========================================================
    async def update_sub_expire(
        self,
        user_id: int,
        expire_at: datetime
    ) -> dict:

        await self.db.execute(
            """
            UPDATE subs
            SET
                expire_at=$1,
                updated_at=now()
            WHERE user_id=$2
            """,
            expire_at,
            user_id
        )

        return await self.get_sub_info(user_id)


    # =========================================================
    # Обновление количества устройств
    # =========================================================
    async def update_device_count(
        self,
        user_id: int,
        device_count: int,
        uuid: str
    ) -> dict:

        await self.db.execute(
            """
            UPDATE subs
            SET
                device_count=$1,
                updated_at=now()
            WHERE user_id=$2 AND uuid=$3
            """,
            device_count,
            user_id,
            uuid
        )

        return await self.get_sub_info(user_id)


    # =========================================================
    # Обновление времени обновления подписки
    # =========================================================
    async def update_sub_activity(self, user_id: int):

        await self.db.execute(
            """
            UPDATE subs
            SET updated_sub=now()
            WHERE user_id=$1
            """,
            user_id
        )


    # =========================================================
    # Проверка активна ли подписка
    # =========================================================
    async def is_sub_active(self, user_id: int) -> bool:

        response = await self.db.fetchval(
            """
            SELECT EXISTS(
                SELECT 1
                FROM subs
                WHERE user_id=$1
                AND expire_at > now()
            )
            """,
            user_id
        )

        return response


    # =========================================================
    # Удаление подписки
    # =========================================================
    async def delete_sub(self, user_id: int):

        await self.db.execute(
            """
            DELETE FROM subs
            WHERE user_id=$1
            """,
            user_id
    )
   



    async def update_autobuyer(self, status: int) -> dict:
        await self.db.execute("UPDATE settings SET autobuyer = $1 WHERE _id = 1", status)
        return await self.get_settings()


    async def get_settings(self) -> dict:
        response = await self.db.fetchrow("SELECT * FROM settings WHERE _id = 1")
        return response.to_dict()


    async def add_settings(self):
        try:
            await self.db.execute("INSERT INTO settings (_id) VALUES ($1)", 1)
        except Exception as e:
            logger.error(e)



    async def get_admins_role(self) -> List[dict]:
        response = await self.db.fetch("SELECT * FROM users WHERE role = 'admin'")
        return response.to_dict()





    async def get_user_info(self, user_id: int) -> dict:
        response = await self.db.fetchrow("SELECT * FROM users WHERE _id = $1", user_id)
        return response.to_dict()

    async def add_user(
        self,
        user_id: int,
        username: str,
        full_name: str,
        referrer_id: int = None
    ) -> dict:

        if not await self.user_existence(user_id):

            # защита от self-referral
            if referrer_id == user_id:
                referrer_id = None

            response = (
                await self.db.fetchrow(
                    """
                    INSERT INTO users(
                        _id,
                        username,
                        full_name,
                        referrer_id
                    )
                    VALUES($1, $2, $3, $4)
                    RETURNING *
                    """,
                    user_id,
                    username,
                    full_name,
                    referrer_id
                )
            ).to_dict()

        else:
            await self.update_user_activity(user_id)

            response = await self.get_user_info(user_id)

        return response

    async def update_user_role(self, user_id: int, role: str) -> dict:
        await self.db.execute("UPDATE users SET role=$1 WHERE _id=$2", role, user_id)
        response = await self.get_user_info(user_id)

        return response

    async def update_user_procent(self, user_id: int, referal_precent: int) -> dict:
        await self.db.execute("UPDATE users SET referal_precent=$1 WHERE _id=$2", referal_precent, user_id)
        response = await self.get_user_info(user_id)

        return response
    
    async def update_user_activity(self, user_id: int):
        if await self.user_existence(user_id):
            await self.db.execute("UPDATE users SET updated_at=$1", datetime.now())

    async def user_existence(self, user_id: int) -> bool:
        response = await self.db.fetchval("SELECT EXISTS(SELECT 1 FROM users WHERE _id=$1)", int(user_id))
        return response

    async def get_all_users(self) -> List[dict]:
        response = await self.db.fetch("SELECT * FROM users")
        return [row.to_dict() for row in response]


    # =========================================================
    # Веб-панель: администраторы
    # =========================================================
    async def admin_get_by_username(self, username: str) -> dict | None:
        response = await self.db.fetchrow(
            "SELECT * FROM admin_users WHERE username = $1 AND is_active = True",
            username.strip().lower(),
        )
        return response.to_dict() if response else None

    async def admin_username_exists(self, username: str) -> bool:
        response = await self.db.fetchval(
            "SELECT EXISTS(SELECT 1 FROM admin_users WHERE username = $1)",
            username.strip().lower(),
        )
        return response

    async def admin_create(self, username: str, password_hash: str, role: str = 'admin') -> dict:
        response = (
            await self.db.fetchrow(
                """
                INSERT INTO admin_users (username, password_hash, role)
                VALUES ($1, $2, $3)
                RETURNING *
                """,
                username.strip().lower(),
                password_hash,
                role,
            )
        ).to_dict()
        return response

    async def admin_get_by_id(self, admin_id: int) -> dict | None:
        response = await self.db.fetchrow(
            "SELECT * FROM admin_users WHERE id = $1",
            admin_id,
        )
        return response.to_dict() if response else None

    async def admin_update_password(self, admin_id: int, password_hash: str) -> None:
        await self.db.execute(
            "UPDATE admin_users SET password_hash = $1, updated_at = now() WHERE id = $2",
            password_hash,
            admin_id,
        )

    async def admin_update_totp_secret(self, admin_id: int, totp_secret: str) -> None:
        await self.db.execute(
            "UPDATE admin_users SET totp_secret = $1, updated_at = now() WHERE id = $2",
            totp_secret,
            admin_id,
        )

    async def admin_enable_totp(self, admin_id: int) -> None:
        await self.db.execute(
            "UPDATE admin_users SET totp_enabled = True, updated_at = now() WHERE id = $1",
            admin_id,
        )

    async def admin_disable_totp(self, admin_id: int) -> None:
        await self.db.execute(
            """
            UPDATE admin_users
            SET totp_enabled = False, totp_secret = NULL, updated_at = now()
            WHERE id = $1
            """,
            admin_id,
        )

    async def admin_update_backup_codes(self, admin_id: int, codes: list) -> None:
        await self.db.execute(
            "UPDATE admin_users SET backup_codes = $1::jsonb, updated_at = now() WHERE id = $2",
            json.dumps(codes),
            admin_id,
        )


    # =========================================================
    # Веб-панель: сессии
    # =========================================================
    async def admin_session_create(
        self,
        session_id,
        admin_id: int,
        ip_address: str,
        user_agent: str,
        expires_at: datetime,
    ) -> None:
        await self.db.execute(
            """
            INSERT INTO admin_sessions (id, admin_id, ip_address, user_agent, expires_at)
            VALUES ($1, $2, $3, $4, $5)
            """,
            session_id,
            admin_id,
            ip_address,
            user_agent,
            expires_at,
        )

    async def admin_session_get_valid(self, admin_id: int, session_id) -> dict | None:
        response = await self.db.fetchrow(
            """
            SELECT u.*, s.id AS session_id
            FROM admin_users u
            JOIN admin_sessions s ON s.admin_id = u.id
            WHERE u.id = $1 AND s.id = $2 AND s.revoked_at IS NULL
              AND s.expires_at > now() AND u.is_active = True
            """,
            admin_id,
            session_id,
        )
        return response.to_dict() if response else None

    async def admin_session_revoke(self, session_id) -> None:
        await self.db.execute(
            "UPDATE admin_sessions SET revoked_at = now() WHERE id = $1",
            session_id,
        )

    async def admin_sessions_revoke_all_except(self, admin_id: int, except_session_id) -> None:
        await self.db.execute(
            """
            UPDATE admin_sessions SET revoked_at = now()
            WHERE admin_id = $1 AND revoked_at IS NULL AND id != $2
            """,
            admin_id,
            except_session_id,
        )

    async def admin_sessions_list(self, admin_id: int, limit: int = 30) -> list:
        response = await self.db.fetch(
            """
            SELECT id, ip_address, user_agent, created_at, expires_at, revoked_at
            FROM admin_sessions
            WHERE admin_id = $1
            ORDER BY created_at DESC
            LIMIT $2
            """,
            admin_id,
            limit,
        )
        return [row.to_dict() for row in response]


    # =========================================================
    # Веб-панель: журнал
    # =========================================================
    async def admin_audit_add(
        self,
        admin_id: int | None,
        action: str,
        details: dict | None = None,
        ip_address: str | None = None,
    ) -> None:
        await self.db.execute(
            """
            INSERT INTO admin_audit_log (admin_id, action, details, ip_address)
            VALUES ($1, $2, $3::jsonb, $4)
            """,
            admin_id,
            action,
            json.dumps(details or {}),
            ip_address,
        )

    async def admin_audit_list(self, limit: int = 50) -> list:
        response = await self.db.fetch(
            """
            SELECT a.*, u.username
            FROM admin_audit_log a
            LEFT JOIN admin_users u ON u.id = a.admin_id
            ORDER BY a.created_at DESC
            LIMIT $1
            """,
            limit,
        )
        return [row.to_dict() for row in response]


    # =========================================================
    # Веб-панель: пользователи (поиск)
    # =========================================================
    async def search_users(self, query: str | None, limit: int, offset: int) -> tuple[list, int]:
        if query:
            pattern = f"%{query.strip().lower()}%"
            rows = await self.db.fetch(
                """
                SELECT * FROM users
                WHERE LOWER(COALESCE(full_name, '')) LIKE $1
                   OR LOWER(COALESCE(username, '')) LIKE $1
                   OR CAST(_id AS TEXT) LIKE $1
                ORDER BY created_at DESC
                LIMIT $2 OFFSET $3
                """,
                pattern,
                limit,
                offset,
            )
            total = await self.db.fetchval(
                """
                SELECT COUNT(*) FROM users
                WHERE LOWER(COALESCE(full_name, '')) LIKE $1
                   OR LOWER(COALESCE(username, '')) LIKE $1
                   OR CAST(_id AS TEXT) LIKE $1
                """,
                pattern,
            )
        else:
            rows = await self.db.fetch(
                "SELECT * FROM users ORDER BY created_at DESC LIMIT $1 OFFSET $2",
                limit,
                offset,
            )
            total = await self.db.fetchval("SELECT COUNT(*) FROM users")

        return [row.to_dict() for row in rows], total

    async def update_user_balance(self, user_id: int, balance: int) -> dict:
        await self.db.execute(
            "UPDATE users SET balance = $1, updated_at = now() WHERE _id = $2",
            balance,
            user_id,
        )
        return await self.get_user_info(user_id)

    async def update_user_full_name(self, user_id: int, full_name: str) -> dict:
        await self.db.execute(
            "UPDATE users SET full_name = $1, updated_at = now() WHERE _id = $2",
            full_name,
            user_id,
        )
        return await self.get_user_info(user_id)

    async def update_user_username(self, user_id: int, username: str) -> dict:
        await self.db.execute(
            "UPDATE users SET username = $1, updated_at = now() WHERE _id = $2",
            username.lstrip('@'),
            user_id,
        )
        return await self.get_user_info(user_id)

    async def update_settings(self, autobuyer: bool = None, tech_work: bool = None) -> dict:
        if not await self.db.fetchval("SELECT 1 FROM settings WHERE _id = 1"):
            await self.add_settings()

        if autobuyer is not None:
            await self.db.execute(
                "UPDATE settings SET autobuyer = $1 WHERE _id = 1",
                autobuyer,
            )
        if tech_work is not None:
            await self.db.execute(
                "UPDATE settings SET tech_work = $1 WHERE _id = 1",
                tech_work,
            )
        return await self.get_settings()


    # =========================================================
    # Веб-панель: промокоды
    # =========================================================
    async def get_all_promocodes(self) -> list:
        response = await self.db.fetch(
            """
            SELECT p.*,
                (SELECT COUNT(*) FROM promocode_uses u WHERE u.promocode_id = p.id) AS activations
            FROM promocodes p
            ORDER BY p.created_at DESC
            """
        )
        return [row.to_dict() for row in response]

    async def create_promocode(
        self,
        code: str,
        promo_type: str,
        balance_amount: int,
        discount_percent: int,
        discount_amount: int,
        max_activations: int | None,
        max_uses: int | None,
        valid_from: datetime | None,
        expires_at: datetime | None,
    ) -> dict:
        response = (
            await self.db.fetchrow(
                """
                INSERT INTO promocodes (
                    code, promo_type, balance_amount,
                    discount_percent, discount_amount,
                    max_activations, max_uses, valid_from, expires_at
                )
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                RETURNING *
                """,
                code.strip().upper(),
                promo_type,
                balance_amount,
                discount_percent,
                discount_amount,
                max_activations,
                max_uses,
                valid_from,
                expires_at,
            )
        ).to_dict()
        return response

    async def get_promocode(self, promo_id: int) -> dict | None:
        response = await self.db.fetchrow(
            "SELECT * FROM promocodes WHERE id = $1",
            promo_id,
        )
        return response.to_dict() if response else None

    async def user_used_any_promocode(self, user_id: int) -> bool:
        response = await self.db.fetchval(
            "SELECT EXISTS(SELECT 1 FROM promocode_uses WHERE user_id = $1)",
            user_id,
        )
        return response

    async def update_promocode(
        self,
        promo_id: int,
        is_active: bool = None,
        max_activations: int = None,
        max_uses: int = None,
        discount_percent: int = None,
        discount_amount: int = None,
        balance_amount: int = None,
        expires_at: datetime = None,
    ) -> dict | None:
        await self.db.execute(
            """
            UPDATE promocodes SET
                is_active = COALESCE($2, is_active),
                max_activations = COALESCE($3, max_activations),
                max_uses = COALESCE($4, max_uses),
                discount_percent = COALESCE($5, discount_percent),
                discount_amount = COALESCE($6, discount_amount),
                balance_amount = COALESCE($7, balance_amount),
                expires_at = COALESCE($8, expires_at)
            WHERE id = $1
            """,
            promo_id,
            is_active,
            max_activations,
            max_uses,
            discount_percent,
            discount_amount,
            balance_amount,
            expires_at,
        )
        return await self.get_promocode(promo_id)

    async def update_user_banned(self, user_id: int, banned: bool) -> dict:
        await self.db.execute(
            "UPDATE users SET banned = $1, updated_at = now() WHERE _id = $2",
            banned,
            user_id,
        )
        return await self.get_user_info(user_id)

    async def get_sub_by_id(self, sub_id: int) -> dict | None:
        response = await self.db.fetchrow(
            "SELECT * FROM subs WHERE _id = $1",
            sub_id,
        )
        return response.to_dict() if response else None

    async def admin_update_sub(
        self,
        sub_id: int,
        device_count: int = None,
        expire_at: datetime = None,
        sub_link: str = None,
    ) -> dict | None:
        sub = await self.get_sub_by_id(sub_id)
        if not sub:
            return None

        if device_count is not None:
            await self.db.execute(
                """
                UPDATE subs SET device_count = $1, updated_at = now()
                WHERE _id = $2
                """,
                device_count,
                sub_id,
            )
        if expire_at is not None:
            await self.db.execute(
                """
                UPDATE subs SET expire_at = $1, updated_at = now()
                WHERE _id = $2
                """,
                expire_at,
                sub_id,
            )
        if sub_link is not None:
            await self.db.execute(
                """
                UPDATE subs SET sub_link = $1, updated_at = now()
                WHERE _id = $2
                """,
                sub_link,
                sub_id,
            )
        return await self.get_sub_by_id(sub_id)

    async def admin_delete_sub(self, sub_id: int) -> None:
        await self.db.execute("DELETE FROM subs WHERE _id = $1", int(sub_id))

    async def get_subs_user_admin(self, user_id: int) -> list:
        return await self.get_all_subs_user(user_id)


    # =========================================================
    # Веб-панель: рассылки
    # =========================================================
    async def create_broadcast_job(
        self,
        admin_id: int,
        message_text: str,
        total_users: int,
    ) -> dict:
        response = (
            await self.db.fetchrow(
                """
                INSERT INTO broadcast_jobs (admin_id, message_text, status, total_users)
                VALUES ($1, $2, 'running', $3)
                RETURNING *
                """,
                admin_id,
                message_text,
                total_users,
            )
        ).to_dict()
        return response

    async def finish_broadcast_job(self, job_id: int, sent: int, failed: int) -> None:
        await self.db.execute(
            """
            UPDATE broadcast_jobs
            SET status = 'done', sent_count = $2, failed_count = $3, finished_at = now()
            WHERE id = $1
            """,
            job_id,
            sent,
            failed,
        )

    async def get_broadcast_jobs(self, limit: int = 50) -> list:
        response = await self.db.fetch(
            "SELECT * FROM broadcast_jobs ORDER BY created_at DESC LIMIT $1",
            limit,
        )
        return [row.to_dict() for row in response]

    async def get_all_user_ids(self) -> list[int]:
        response = await self.db.fetch("SELECT _id FROM users")
        return [row['_id'] for row in response]


    # =========================================================
    # Веб-панель: цены
    # =========================================================
    async def get_bot_prices(self) -> dict | None:
        response = await self.db.fetchrow(
            "SELECT value FROM bot_prices WHERE key = 'main'"
        )
        if not response:
            return None
        val = response['value']
        if isinstance(val, str):
            return json.loads(val)
        return dict(val)

    async def set_bot_prices(self, prices: dict) -> dict:
        await self.db.execute(
            """
            INSERT INTO bot_prices (key, value, updated_at)
            VALUES ('main', $1::jsonb, now())
            ON CONFLICT (key) DO UPDATE SET value = $1::jsonb, updated_at = now()
            """,
            json.dumps(prices),
        )
        return prices


    # =========================================================
    # Веб-панель: статистика
    # =========================================================
    async def get_dashboard_stats(self) -> dict:
        users_count = await self.db.fetchval("SELECT COUNT(*) FROM users")
        active_subs = await self.db.fetchval(
            "SELECT COUNT(*) FROM subs WHERE expire_at > now()"
        )
        expired_subs = await self.db.fetchval(
            "SELECT COUNT(*) FROM subs WHERE expire_at <= now()"
        )
        revenue_today = await self.db.fetchval(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM payment_orders
            WHERE status = 'paid' AND created_at::date = CURRENT_DATE
            """
        ) or 0
        revenue_month = await self.db.fetchval(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM payment_orders
            WHERE status = 'paid'
            AND created_at >= date_trunc('month', CURRENT_DATE)
            """
        ) or 0
        orders_today = await self.db.fetchval(
            """
            SELECT COUNT(*) FROM payment_orders
            WHERE created_at::date = CURRENT_DATE
            """
        )
        new_users_today = await self.db.fetchval(
            "SELECT COUNT(*) FROM users WHERE created_at::date = CURRENT_DATE"
        )
        new_users_week = await self.db.fetchval(
            "SELECT COUNT(*) FROM users WHERE created_at >= now() - interval '7 days'"
        )
        banned_users = await self.db.fetchval(
            "SELECT COUNT(*) FROM users WHERE banned = True"
        )
        active_promos = await self.db.fetchval(
            "SELECT COUNT(*) FROM promocodes WHERE is_active = True"
        )
        pending_broadcasts = await self.db.fetchval(
            "SELECT COUNT(*) FROM broadcast_jobs WHERE status = 'pending'"
        )
        total_balance = await self.db.fetchval(
            "SELECT COALESCE(SUM(balance), 0) FROM users"
        ) or 0
        return {
            'users_count': users_count,
            'active_subs': active_subs,
            'expired_subs': expired_subs,
            'revenue_today': float(revenue_today),
            'revenue_month': float(revenue_month),
            'orders_today': orders_today,
            'new_users_today': new_users_today,
            'new_users_week': new_users_week,
            'banned_users': banned_users,
            'active_promos': active_promos,
            'pending_broadcasts': pending_broadcasts,
            'total_balance': int(total_balance),
        }

    def _fill_daily_series(self, rows: list, value_key: str, days: int = 14) -> list:
        from datetime import date, timedelta

        by_day = {}
        for r in rows:
            day = r['day']
            if hasattr(day, 'isoformat'):
                day = day.isoformat()[:10]
            else:
                day = str(day)[:10]
            by_day[day] = int(r[value_key]) if value_key == 'cnt' else float(r[value_key])

        today = date.today()
        result = []
        for i in range(days - 1, -1, -1):
            d = (today - timedelta(days=i)).isoformat()
            val = by_day.get(d, 0)
            if value_key == 'cnt':
                val = int(round(val))
            result.append({'day': d, value_key: val})
        return result

    async def get_dashboard_charts(self) -> dict:
        from data.config import PAYMENT_TYPE

        reg_rows = await self.db.fetch(
            """
            SELECT created_at::date AS day, COUNT(*)::int AS cnt
            FROM users
            WHERE created_at >= (CURRENT_DATE - interval '13 days')
            GROUP BY day ORDER BY day
            """
        )
        rev_rows = await self.db.fetch(
            """
            SELECT created_at::date AS day, COALESCE(SUM(amount), 0)::float AS total
            FROM payment_orders
            WHERE status = 'paid'
              AND created_at >= (CURRENT_DATE - interval '13 days')
            GROUP BY day ORDER BY day
            """
        )
        type_rows = await self.db.fetch(
            """
            SELECT payment_type, COUNT(*)::int AS cnt
            FROM payment_orders
            WHERE created_at >= (CURRENT_DATE - interval '30 days')
            GROUP BY payment_type ORDER BY cnt DESC
            """
        )
        sub_rows = await self.db.fetch(
            """
            SELECT
                CASE WHEN expire_at > now() THEN 'active' ELSE 'expired' END AS st,
                COUNT(*)::int AS cnt
            FROM subs GROUP BY st
            """
        )

        registrations = self._fill_daily_series(
            [{'day': r['day'], 'cnt': r['cnt']} for r in reg_rows], 'cnt'
        )
        revenue_filled = self._fill_daily_series(
            [{'day': r['day'], 'total': float(r['total'])} for r in rev_rows], 'total'
        )
        revenue = [{'day': x['day'], 'amount': float(x['total'])} for x in revenue_filled]

        payment_types = []
        for r in type_rows:
            code = r['payment_type'] or 'unknown'
            label = PAYMENT_TYPE.get(code, {}).get('name', code)
            payment_types.append({
                'type': code,
                'label': label,
                'count': int(r['cnt']),
            })

        return {
            'registrations': [
                {'day': x['day'], 'count': int(x['cnt'])} for x in registrations
            ],
            'revenue': revenue,
            'payment_types': payment_types,
            'subscriptions': [
                {'status': r['st'], 'count': int(r['cnt'])} for r in sub_rows
            ],
        }

    async def get_referral_stats(self) -> dict:
        total_with_referrer = await self.db.fetchval(
            "SELECT COUNT(*) FROM users WHERE referrer_id IS NOT NULL"
        )
        top = await self.db.fetch(
            """
            SELECT referrer_id, COUNT(*) AS cnt
            FROM users
            WHERE referrer_id IS NOT NULL
            GROUP BY referrer_id
            ORDER BY cnt DESC
            LIMIT 10
            """
        )
        return {
            'users_with_referrer': total_with_referrer,
            'top_referrers': [row.to_dict() for row in top],
        }
