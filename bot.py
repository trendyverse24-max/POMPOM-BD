import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ConversationHandler, ContextTypes, filters
from supabase import create_client

TOKEN = os.environ.get("9189070262:AAG8nFeJu85zW1bbHEU9P7GN1tNahtU2A2s")
SUPABASE_URL = os.environ.get("https://sbqxxhqxrfrrvckeplrj.supabase.co/rest/v1/")
SUPABASE_KEY = os.environ.get("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNicXh4aHF4cmZycnZja2VwbHJqIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTczMTQ2NjYsImV4cCI6MjExMjg5MDY2Nn0.dO0QT4PU0ziJS-3sYB5D3QaZdvkQhn_MvRslfhCsJMI
")
ADMIN_PASSWORD = "admin#69"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

TITLE, CATEGORY, VIDEO_URL, THUMB = range(4)

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
    def log_message(self, *a):
        pass

def keep():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), H).serve_forever()

async def is_admin(uid):
    r = supabase.table("admins").select("*").eq("user_id", uid).execute()
    return len(r.data) > 0

async def start(update, context):
    kb = [[InlineKeyboardButton("🎬 All Videos", callback_data="all")]]
    await update.message.reply_text("Welcome! Video dekhte niche chap dao:", reply_markup=InlineKeyboardMarkup(kb))

async def setup(update, context):
    if not context.args or context.args[0] != ADMIN_PASSWORD:
        await update.message.reply_text("Password dao: /setup admin#69")
        return
    uid = update.effective_user.id
    try:
        supabase.table("admins").insert({"user_id": uid}).execute()
    except:
        pass
    await update.message.reply_text("✅ Tumi ekhon Admin! /admin dao")

async def admin(update, context):
    if not await is_admin(update.effective_user.id):
        await update.message.reply_text("Tumi admin na")
        return
    kb = [
        [InlineKeyboardButton("➕ Add Video", callback_data="add")],
        [InlineKeyboardButton("🎨 Theme", callback_data="theme")],
        [InlineKeyboardButton("📊 Stats", callback_data="stats")],
        [InlineKeyboardButton("🗑 Delete", callback_data="del_list")]
    ]
    await update.message.reply_text("Admin Panel:", reply_markup=InlineKeyboardMarkup(kb))

async def button_handler(update, context):
    q = update.callback_query
    await q.answer()
    if q.data == "add":
        await q.message.reply_text("Video er Title dao:")
        return TITLE
    if q.data == "theme":
        kb = [[InlineKeyboardButton(t, callback_data="set_theme_"+t)] for t in ["dark", "light", "pink", "blue", "green"]]
        await q.message.reply_text("Theme select koro:", reply_markup=InlineKeyboardMarkup(kb))
    if q.data.startswith("set_theme_"):
        theme = q.data.replace("set_theme_", "")
        supabase.table("settings").update({"theme": theme}).eq("id", 1).execute()
        await q.message.reply_text("Theme change hoise: " + theme)
    if q.data == "stats":
        v = supabase.table("videos").select("id", count="exact").execute()
        total = len(v.data) if v.data else 0
        await q.message.reply_text("Total Video: " + str(total))
    if q.data == "del_list":
        v = supabase.table("videos").select("*").execute()
        if not v.data:
            await q.message.reply_text("Kono video nai.")
            return
        txt = "Delete korte /delete ID dao:\n\n"
        for x in v.data:
            txt += str(x["id"]) + " - " + x["title"] + "\n"
        await q.message.reply_text(txt)

async def add_title(update, context):
    context.user_data["title"] = update.message.text
    await update.message.reply_text("Category dao:")
    return CATEGORY

async def add_cat(update, context):
    context.user_data["category"] = update.message.text
    await update.message.reply_text("Video URL dao:")
    return VIDEO_URL

async def add_url(update, context):
    context.user_data["video_url"] = update.message.text
    await update.message.reply_text("Thumbnail URL dao:")
    return THUMB

async def add_thumb(update, context):
    d = context.user_data
    supabase.table("videos").insert({"title": d["title"], "category": d["category"], "video_url": d["video_url"], "thumbnail": update.message.text}).execute()
    await update.message.reply_text("Add hoise: " + d["title"])
    return ConversationHandler.END

async def delete_cmd(update, context):
    if not await is_admin(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text("Use: /delete 3")
        return
    supabase.table("videos").delete().eq("id", int(context.args[0])).execute()
    await update.message.reply_text("Delete hoise")

async def cancel(update, context):
    await update.message.reply_text("Cancel hoise")
    return ConversationHandler.END

if __name__ == "__main__":
    threading.Thread(target=keep, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^add$")],
        states={
            TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_title)],
            CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_cat)],
            VIDEO_URL: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_url)],
            THUMB: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_thumb)]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("setup", setup))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("delete", delete_cmd))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()
    
