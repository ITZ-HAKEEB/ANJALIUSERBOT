from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URL, MONGO_DB

class Database:
    def __init__(self):
        self.client = None
        self.db = None

    async def connect(self):
        if MONGO_URL:
            self.client = AsyncIOMotorClient(
                MONGO_URL, serverSelectionTimeoutMS=10000,
                connectTimeoutMS=10000, socketTimeoutMS=20000
            )
            await self.client.admin.command("ping")
            self.db = self.client[MONGO_DB]

    async def close(self):
        if self.client:
            self.client.close()

    async def get_history(self, chat_id, user_id, limit=12):
        if self.db is None:
            return []
        cursor = self.db.messages.find(
            {"chat_id": chat_id, "user_id": user_id}
        ).sort("_id", -1).limit(limit)
        rows = await cursor.to_list(length=limit)
        return list(reversed(rows))

    async def add_message(self, chat_id, user_id, role, content):
        if self.db is not None:
            await self.db.messages.insert_one({
                "chat_id": chat_id, "user_id": user_id,
                "role": role, "content": content
            })

    async def is_enabled(self, chat_id):
        if self.db is None:
            return True
        global_row = await self.db.settings.find_one({"chat_id": 0})
        chat_row = await self.db.settings.find_one({"chat_id": chat_id})
        if global_row and not global_row.get("ai_enabled", True):
            return False
        return chat_row.get("ai_enabled", True) if chat_row else True

    async def set_enabled(self, chat_id, enabled):
        if self.db is not None:
            await self.db.settings.update_one(
                {"chat_id": chat_id}, {"$set": {"ai_enabled": enabled}}, upsert=True
            )

    async def set_alias(self, alias):
        if self.db is not None:
            await self.db.settings.update_one(
                {"key": "identity"}, {"$set": {"alias": alias}}, upsert=True
            )

    async def get_alias(self):
        if self.db is None:
            return None
        row = await self.db.settings.find_one({"key": "identity"})
        return row.get("alias") if row else None

    async def opt_in(self, chat_id, user_id, name, username):
        if self.db is not None:
            await self.db.tag_members.update_one(
                {"chat_id": chat_id, "user_id": user_id},
                {"$set": {"name": name, "username": username, "opt_in": True}},
                upsert=True
            )

    async def opt_out(self, chat_id, user_id):
        if self.db is not None:
            await self.db.tag_members.update_one(
                {"chat_id": chat_id, "user_id": user_id},
                {"$set": {"opt_in": False}}, upsert=True
            )

    async def opted_members(self, chat_id, exclude_id):
        if self.db is None:
            return []
        cursor = self.db.tag_members.find({
            "chat_id": chat_id, "user_id": {"$ne": exclude_id}, "opt_in": True
        })
        return await cursor.to_list(length=200)

    async def clear_history(self, chat_id, user_id):
        if self.db is not None:
            await self.db.messages.delete_many({"chat_id": chat_id, "user_id": user_id})
