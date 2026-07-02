from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import os

# =========================
# GRADE SYSTEM
# =========================
GRADE_POINTS = {
    "A+": 4.0,
    "A": 3.7,
    "B+": 3.3,
    "B": 3.0,
    "C+": 2.7,
    "C": 2.3,
    "D": 2.0,
    "F": 0.0
}

user_state = {}

# =========================
# KEYBOARDS
# =========================
main_markup = ReplyKeyboardMarkup(
    [["🚀 ابدأ", "🔄 إعادة"],
     ["ℹ️ طريقة الاستخدام", "👨‍💻 عن البوت"]],
    resize_keyboard=True
)

hours_markup = ReplyKeyboardMarkup(
    [
        ["1", "1.5", "2"],
        ["2.5", "3", "3.5"],
        ["4", "4.5", "5"],
        ["5.5", "6"],
        ["❌ إلغاء", "⬅️ رجوع"]
    ],
    resize_keyboard=True
)

next_markup = ReplyKeyboardMarkup(
    [["➕ إضافة مادة", "🧮 النتيجة", "🔗 مشاركة"],
     ["❌ إلغاء", "⬅️ رجوع"]],
    resize_keyboard=True
)

VALID_HOURS = ["1", "1.5", "2", "2.5", "3", "3.5", "4", "4.5", "5", "5.5", "6"]

# =========================
# START
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user_state[uid] = None

    await update.message.reply_text(
        "🎓 أهلاً بيك في SCI HUB GPA Bot",
        reply_markup=main_markup
    )

# =========================
# ABOUT BOT
# =========================
def about_bot():
    return (
        "👨‍💻 ABOUT THE BOT\n\n"
        "🎓 SCI HUB GPA Bot\n"
        "📊 GPA Calculator\n"
        "📚 Transcript System\n\n"
        "👨‍💻 Developed by:\n"
        "@IbrahemMostafa22"
    )

# =========================
# GPA CALC
# =========================
def calc_gpa(total_points, total_hours):
    return round(total_points / total_hours, 2) if total_hours else 0

# =========================
# GRADE LETTER
# =========================
def get_letter(percent):
    if percent >= 90:
        return "A+"
    elif percent >= 85:
        return "A"
    elif percent >= 80:
        return "B+"
    elif percent >= 75:
        return "B"
    elif percent >= 70:
        return "C+"
    elif percent >= 65:
        return "C"
    elif percent >= 60:
        return "D"
    else:
        return "F"

# =========================
# TRANSCRIPT
# =========================
def format_transcript(courses):
    text = ""

    total_score = 0
    total_max = 0
    total_points = 0
    total_hours = 0

    for i, c in enumerate(courses, start=1):

        max_score = c["hours"] * 100
        percent = (c["score"] / max_score) * 100
        letter = get_letter(percent)
        points = GRADE_POINTS[letter] * c["hours"]

        total_score += c["score"]
        total_max += max_score
        total_points += points
        total_hours += c["hours"]

        text += (
            f"{i}) {c['name']}\n"
            f"   الدرجة: {c['score']} / {max_score}\n"
            f"   التقدير: {letter}\n"
            f"   الساعات: {c['hours']}\n"
            f"   النسبة: {round(percent,2)}%\n"
            f"   النقاط: {round(points,2)}\n\n"
        )

    overall_percent = round((total_score / total_max) * 100, 2)
    gpa = calc_gpa(total_points, total_hours)
    final_letter = get_letter(overall_percent)

    if overall_percent < 70:
        msg = "👉 حاول ما تقلقش لسه الفرصة موجودة"
    elif overall_percent < 80:
        msg = "👉 استمر قربت للامتياز"
    elif overall_percent < 85:
        msg = "👉 برافو عليك كمل قربت للامتياز"
    elif overall_percent < 90:
        msg = "👉 عاااش يا بطل قربت للامتياز المرتفع"
    else:
        msg = "👉 برافو عليك أيها العالم الصغير"

    text += "──────────────\n"
    text += f"📊 الدرجة الكلية: {total_score} / {total_max}\n"
    text += f"📈 النسبة الكلية: {overall_percent}%\n"
    text += f"🎓 التقدير الكلي: {final_letter}\n"
    text += f"⏱️ الساعات الكلية: {total_hours}\n"
    text += f"🎯 GPA: {gpa} / 4.00\n\n"
    text += msg

    return text

# =========================
# HANDLER
# =========================
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    uid = update.effective_user.id

    state = user_state.get(uid)

    if text in ["🚀 ابدأ", "🔄 إعادة"]:
        user_state[uid] = {"courses": [], "step": "NAME"}
        await update.message.reply_text("✍️ اكتب اسم المادة:")
        return

    if text == "❌ إلغاء":
        user_state[uid] = None
        await update.message.reply_text("تم الإلغاء ❌", reply_markup=main_markup)
        return

    if text == "ℹ️ طريقة الاستخدام":
        await update.message.reply_text("ابدأ → اسم المادة → الدرجة → الساعات → النتيجة")
        return

    if text == "👨‍💻 عن البوت":
        await update.message.reply_text(about_bot())
        return

    if not state:
        return

    if state["step"] == "NAME":
        state["name"] = text
        state["step"] = "SCORE"
        await update.message.reply_text("✍️ اكتب الدرجة من 100:")
        return

    if state["step"] == "SCORE":
        state["score"] = float(text)
        state["step"] = "HOURS"
        await update.message.reply_text("⏱️ اختر الساعات:", reply_markup=hours_markup)
        return

    if state["step"] == "HOURS":
        if text in VALID_HOURS:
            state["courses"].append({
                "name": state["name"],
                "score": state["score"],
                "hours": float(text)
            })

            state["step"] = "NEXT"
            await update.message.reply_text("➕ إضافة أو 🧮 النتيجة أو 🔗 مشاركة", reply_markup=next_markup)
        return

    if state["step"] == "NEXT":

        if text == "➕ إضافة مادة":
            state["step"] = "NAME"
            await update.message.reply_text("✍️ اكتب اسم المادة:")

        elif text == "🧮 النتيجة":
            result = format_transcript(state["courses"])
            await update.message.reply_text(result, reply_markup=main_markup)
            user_state[uid] = None

        elif text == "🔗 مشاركة":
            result = format_transcript(state["courses"])
            await update.message.reply_text("📤 انسخ النتيجة:\n\n" + result)

        elif text == "⬅️ رجوع":
            state["step"] = "HOURS"
            await update.message.reply_text("⏱️ اختر الساعات:", reply_markup=hours_markup)

# =========================
# RUN (RENDER READY)
# =========================
def main():
    token = os.environ.get("BOT_TOKEN")

    if not token:
        print("BOT_TOKEN missing!")
        return

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
