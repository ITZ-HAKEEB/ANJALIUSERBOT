import logging

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING

from config import MONGO_URL, MONGO_DB


log = logging.getLogger("roshni.database")


class Database:
    def __init__(self):
        self.client = None
        self.db = None

    async def connect(self):
        if not MONGO_URL:
            raise RuntimeError("MONGO_URL is missing from Heroku Config Vars.")

        self.client = AsyncIOMotorClient(
            MONGO_URL,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000,
            socketTimeoutMS=20000,
            retryWrites=True,
        )

        await self.client.admin.command("ping")
        self.db = self.client[MONGO_DB]

        await self.db.messages.create_index(
            [
                ("chat_id", ASCENDING),
                ("user_id", ASCENDING),
                ("_id", ASCENDING),
            ]
        )

        await self.db.settings.create_index(
            [("chat_id", ASCENDING)],
            unique=False,
        )

        await self.db.tag_members.create_index(
            [
                ("chat_id", ASCENDING),
                ("user_id", ASCENDING),
            ],
            unique=True,
        )

        log.info("MongoDB connected and indexes checked.")

    async def close(self):
        if self.client is not None:
            self.client.close()
            self.client = None
            self.db = None
            log.info("MongoDB connection closed.")

    def _check_db(self):
        if self.db is None:
            raise RuntimeError("Database is not connected.")

    async def get_history(self, chat_id, user_id, limit=12):
        self._check_db()

        limit = max(1, min(int(limit), 50))

        cursor = (
            self.db.messages.find(
                {
                    "chat_id": int(chat_id),
                    "user_id": int(user_id),
                },
                {
                    "_id": 0,
                    "role": 1,
                    "content": 1,
                },
            )
            .sort("_id", -1)
            .limit(limit)
        )

        rows = await cursor.to_list(length=limit)
        return list(reversed(rows))

    async def add_message(self, chat_id, user_id, role, content):
        self._check_db()

        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role.")

        await self.db.messages.insert_one(
            {
                "chat_id": int(chat_id),
                "user_id": int(user_id),
                "role": role,
                "content": str(content)[:10000],
            }
        )

    async def is_enabled(self, chat_id):
        self._check_db()

        row = await self.db.settings.find_one(
            {"chat_id": int(chat_id)}
        )

        # AI is disabled by default until the owner enables it.
        return bool(row and row.get("ai_enabled", False))

    async def set_enabled(self, chat_id, enabled):
        self._check_db()

        await self.db.settings.update_one(
            {"chat_id": int(chat_id)},
            {
                "$set": {
                    "ai_enabled": bool(enabled),
                }
            },
            upsert=True,
        )

        return await self.is_enabled(chat_id)

    async def set_alias(self, alias):
        self._check_db()

        await self.db.settings.update_one(
            {"key": "identity"},
            {
                "$set": {
                    "alias": str(alias).strip()[:40],
                }
            },
            upsert=True,
        )

    async def get_alias(self):
        self._check_db()

        row = await self.db.settings.find_one(
            {"key": "identity"}
        )

        return row.get("alias") if row else None

    async def opt_in(self, chat_id, user_id, name, username):
        self._check_db()

        await self.db.tag_members.update_one(
            {
                "chat_id": int(chat_id),
                "user_id": int(user_id),
            },
            {
                "$set": {
                    "name": str(name)[:100],
                    "username": username,
                    "opt_in": True,
                }
            },
            upsert=True,
        )

    async def opt_out(self, chat_id, user_id):
        self._check_db()

        await self.db.tag_members.update_one(
            {
                "chat_id": int(chat_id),
                "user_id": int(user_id),
            },
            {
                "$set": {
                    "opt_in": False,
                }
            },
            upsert=True,
        )

    async def opted_members(self, chat_id, exclude_id=None):
        self._check_db()

        query = {
            "chat_id": int(chat_id),
            "opt_in": True,
        }

        if exclude_id is not None:
            query["user_id"] = {"$ne": int(exclude_id)}

        cursor = self.db.tag_members.find(
            query,
            {
                "_id": 0,
                "user_id": 1,
                "name": 1,
                "username": 1,
            },
        )

        return await cursor.to_list(length=200)

    async def clear_history(self, chat_id, user_id):
        self._check_db()

        result = await self.db.messages.delete_many(
            {
                "chat_id": int(chat_id),
                "user_id": int(user_id),
            }
        )

        return result.deleted_count
