import asyncio
from pyrogram import filters
from pyrogram.handlers import MessageHandler
from config import OWNER_ID, TAG_COOLDOWN
from core.rate_limit import allowed

def register_tagging(app):
    async def optin(client, message):
        if not message.from_user:
            return
        await app.db.opt_in(message.chat.id, message.from_user.id,
                            message.from_user.first_name or "Member",
                            message.from_user.username)
        await message.reply_text("ठीक है! तुमने इस ग्रुप में occasional friendly tags की सहमति दी है।")

    async def optout(client, message):
        if message.from_user:
            await app.db.opt_out(message.chat.id, message.from_user.id)
            await message.reply_text("ठीक है, अब तुम्हें tag नहीं किया जाएगा।")

    async def tag(client, message):
        if not message.from_user or message.from_user.id != OWNER_ID:
            return
        if message.chat.type not in ("group", "supergroup"):
            return await message.reply_text("`/tag` किसी Group में चलाओ।")
        if not allowed(("tag", message.chat.id), TAG_COOLDOWN):
            return await message.reply_text("Tag cooldown चल रहा है। थोड़ी देर बाद कोशिश करो।")
        members = await app.db.opted_members(message.chat.id, OWNER_ID)
        if not members:
            return await message.reply_text("अभी किसी ने /tagme से opt-in नहीं किया है।")
        await message.reply_text(f"🌸 Friendly roll-call शुरू! {len(members)} opted-in members.")
        for member in members[:20]:
            name = (member.get("name") or "friend").replace("@", "")
            username = member.get("username")
            mention = f"@{username}" if username else f"[{name}](tg://user?id={member['user_id']})"
            await message.reply_text(f"{mention} कहाँ हो दोस्त? आज ग्रुप में नहीं दिखे 😊 जब मन हो आ जाओ!")
            await asyncio.sleep(2)

    app.add_handler(MessageHandler(optin, filters.command("tagme") & filters.group))
    app.add_handler(MessageHandler(optout, filters.command("untagme") & filters.group))
    app.add_handler(MessageHandler(tag, filters.command("tag") & filters.group))
