import os
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler, MessageHandler, ConversationHandler, filters
from supabase import create_client

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"Bot is running")
        def log_message(self, a): pass
    HTTPServer(("0.0.0.0", port), H).serve_forever()
Thread(target=keep_alive, daemon=True).start()

TOKEN = os.getenv("BOT_TOKEN")
URL = os.getenv("SUPABASE_URL")
KEY = os.getenv("SUPABASE_KEY")
supabase = create_client(URL, KEY)
WEBAPP_URL = "https://trendyverse24-max.github.io/POMPOM-BD/"

TITLE, CATEGORY, VIDEO_URL, THUMB = range(4)

async def is_admin(user_id):
    r = supabase.table("settings").select("admin_id").eq("id", 1).execute()
    if r.data and r.data[0].get("admin_id"):
        return r.data[0]["admin_id"] == user_id
    return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🎬 OPEN / WATCH NOW", web_app=WebAppInfo(url=WEBAPP_URL))]]
    await update.message.reply_text("Welcome to POMPOM!\nVideo dekhte OPEN chap dao.", reply_markup=InlineKeyboardMarkup(kb))

async def setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 1 or context.args[0] != "admin#69":
        await update.message.reply_text("Password vul. /setup admin#69 dao")
        return
    supabase.table("settings").update({"admin_id": update.effective_user.id}).eq("id", 1).execute()
    await update.message.reply_text("✅ Tumi ekhon Admin! /admin dao")

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update.effective_user.id):
        await update.message.reply_text("Tumi Admin na. /setup admin#69 dao")
        return
    kb = [
        [InlineKeyboardButton("➕ Video Add", callback_data="add")],
        [InlineKeyboardButton("🗑️ Video Delete", callback_data="del_list")],
        [InlineKeyboardButton("🎨 Theme Change", callback_data="theme")],
        [InlineKeyboardButton("📊 Stats", callback_data="stats")],
        [InlineKeyboardButton("🎬 Site Khulo", web_app=WebAppInfo(url=WEBAPP_URL))]
    ]
    await update.message.reply_text("👑 ADMIN PANEL\nKi korba?", reply_markup=InlineKeyboardMarkup(kb))
    async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "add":
        await q.message.reply_text("Video er Title dao:")
        return TITLE
    if q.data == "theme":
        kb = [[InlineKeyboardButton(t, callback_data=f"set_theme_{t}")] for t in ["dark","light","pink","blue","green"]]
        await q.message.reply_text("Theme select koro:", reply_markup=InlineKeyboardMarkup(kb))
    if q.data.startswith("set_theme_"):
        theme = q.data.replace("set_theme_","")
        supabase.table("settings").update({"theme": theme}).eq("id", 1).execute()
        await q.message.reply_text(f"✅ Theme change hoise: {theme}")
    if q.data == "stats":
        v = supabase.table("videos").select("id", count="exact").execute()
        await q.message.reply_text(f"📊 Total Video: {len(v.data) if v.data else 0}")
    if q.data == "del_list":
        v = supabase.table("videos").select("*").execute()
        if not v.data:
            await q.message.reply_text("Kono video nai. Khali ase.")
            return
        txt = "Delete korte /delete ID dao:\n\n"
        for x in v.data:
            txt += f"{x['id']} - {x['title']}\n"
        await q.message.reply_text(txt)

async def add_title(update, context):
    context.user_data["title"] = update.message.text
    await update.message.reply_text("Category dao (jemon: Bangladesh / India / All):")
    return CATEGORY
async def add_cat(update, context):
    context.user_data["category"] = update.message.text
    await update.message.reply_text("Video URL dao (mp4 / youtube link):")
    return VIDEO_URL
async def add_url(update, context):
    context.user_data["video_url"] = update.message.text
    await update.message.reply_text("Thumbnail Image URL dao:")
    return THUMB
async def add_thumb(update, context):
    d = context.user_data
    supabase.table("videos").insert({
        "title": d["title"], "category": d["category"],
        "video_url": d["video_url"], "thumbnail": update.message.text
    }).execute()
    await update.message.reply_text(f"✅ Add hoise: {d['title']}\nEkhon site e dekhabe.")
    return ConversationHandler.END

async def delete_cmd(update, context):
    if not await is_admin(update.effective_user.id): return
    if not context.args:
        await update.message.reply_text("Use: /delete 3")
        return
    supabase.table("videos").delete().eq("id", int(context.args[0])).execute()
    await update.message.reply_text("✅ Delete hoise")

async def cancel(update, context):
    await update.message.reply_text("Cancel hoise")
    return ConversationHandler.END

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^add$")],
        states={TITLE:[MessageHandler(filters.TEXT & ~filters.COMMAND, add_title)], CATEGORY:[MessageHandler(filters.TEXT & ~filters.COMMAND, add_cat)], VIDEO_URL:[MessageHandler(filters.TEXT & ~filters.COMMAND, add_url)], THUMB:[MessageHandler(filters.TEXT & ~filters.COMMAND, add_thumb)]},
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
