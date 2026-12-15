import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from supabase import create_client

BOT_TOKEN = "9189070262:AAG8nFeJu85zW1bbHEU9P7GN1tNahtU2A2s"
SUPABASE_URL = "https://sbqxxhqxrfrrvckeplrj.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNicXh4aHF4cmZycnZja2VwbHJqIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTczMTQ2NjYsImV4cCI6MjExMjg5MDY2Nn0.dO0QT4PU0ziJS-3sYB5D3QaZdvkQhn_MvRslfhCsJMI"
ADMIN_ID = 6602852862

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

async def is_admin(user_id: int):
    if user_id == ADMIN_ID:
        return True
    try:
        res = supabase.table("admins").select("user_id").eq("user_id", user_id).execute()
        return len(res.data) > 0
    except:
        return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    try:
        supabase.table("users").upsert({"user_id": user.id, "username": user.username or "", "first_name": user.first_name or ""}).execute()
    except Exception as e:
        print("user save error:", e)
    await update.message.reply_text("👋 স্বাগতম POMPOM-BD তে!\n\nভিডিও দেখতে Mini App খোলো 👇")

async def setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text.strip() == "/setup admin#69":
        try:
            supabase.table("admins").upsert({"user_id": update.effective_user.id}).execute()
            await update.message.reply_text("✅ তুমি এখন Admin! /admin দাও")
        except Exception as e:
            await update.message.reply_text(f"Error: {e}")
    else:
        await update.message.reply_text("❌ ভুল কোড")

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update.effective_user.id):
        await update.message.reply_text("❌ তুমি Admin না")
        return
    try:
        v = supabase.table("videos").select("id", count="exact").execute()
        u = supabase.table("users").select("user_id", count="exact").execute()
        v_count = len(v.data) if v.data else 0
        u_count = len(u.data) if u.data else 0
    except:
        v_count = 0
        u_count = 0
    await update.message.reply_text(f"👑 Admin Panel\n\n📹 Total Videos: {v_count}\n👥 Total Users: {u_count}\n\nভিডিও পাঠালে সরাসরি Add হবে।\nCaption এ Title লিখে পাঠাও।")

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update.effective_user.id):
        await update.message.reply_text("❌ শুধু Admin ভিডিও দিতে পারবে")
        return
    video = update.message.video
    if not video:
        return
    title = update.message.caption or "Untitled Video"
    file = await context.bot.get_file(video.file_id)
    video_url = file.file_path
    try:
        supabase.table("videos").insert({"title": title, "video_url": video_url, "thumbnail_url": ""}).execute()
        await update.message.reply_text(f"✅ Video Add হইছে!\nTitle: {title}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("setup", setup))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(MessageHandler(filters.VIDEO, handle_video))
    print("Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
