import logging
import os
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

# --- Educational Data (Replace with your actual content) ---
QUIZ_QUESTIONS = [
    {"question": "What is the capital of France?", "options": ["Berlin", "Madrid", "Paris", "Rome"], "answer": 2},
    {"question": "Which planet is known as the Red Planet?", "options": ["Earth", "Mars", "Jupiter", "Venus"], "answer": 1},
    {"question": "What is 7 x 8?", "options": ["54", "56", "64", "48"], "answer": 1},
]

FLASHCARDS = [
    {"front": "Photosynthesis", "back": "The process by which green plants use sunlight to synthesize nutrients from carbon dioxide and water."},
    {"front": "Newton's First Law", "back": "An object at rest stays at rest, and an object in motion stays in motion with the same speed and direction unless acted upon by a force."},
]

# --- Command Handlers ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a welcome menu with available educational commands."""
    welcome_text = (
        "👋 Welcome to the Learning Bot!\n\n"
        "I can help you study with interactive quizzes and flashcards.\n\n"
        "Available commands:\n"
        "/quiz - Take a multiple-choice quiz\n"
        "/flashcard - Study with a random flashcard\n"
        "/help - Show this menu"
    )
    await update.message.reply_text(welcome_text)

async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send an interactive quiz question with inline buttons."""
    question_data = random.choice(QUIZ_QUESTIONS)
    keyboard = [
        [InlineKeyboardButton(opt, callback_data=f"quiz_{i}") for i, opt in enumerate(question_data["options"])]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"📝 **Quiz Time**\n\n{question_data['question']}",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def handle_quiz_answer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Check the user's quiz answer and give feedback."""
    query = update.callback_query
    await query.answer()
    
    # Extract the chosen option index from callback_data
    chosen_index = int(query.data.split("_")[1])
    # In a real bot, you'd track the current question per user.
    # For simplicity, we check against a fixed question here.
    correct_index = 2 # Correct answer for "Capital of France" in this example
    
    if chosen_index == correct_index:
        await query.edit_message_text(text="✅ Correct! Well done.")
    else:
        await query.edit_message_text(text="❌ Not quite. The correct answer is Paris.")

async def flashcard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a flashcard with the answer hidden, using an inline button to reveal."""
    card = random.choice(FLASHCARDS)
    keyboard = [[InlineKeyboardButton("Reveal Answer", callback_data=f"flash_{card['front']}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"🃏 **Flashcard**\n\n**Front:** {card['front']}",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def handle_flashcard_reveal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Reveal the back of the flashcard."""
    query = update.callback_query
    await query.answer()
    front_text = query.data.replace("flash_", "")
    # Find the matching flashcard
    for card in FLASHCARDS:
        if card["front"] == front_text:
            await query.edit_message_text(
                text=f"🃏 **Flashcard**\n\n**Front:** {card['front']}\n\n**Back:** {card['back']}",
                parse_mode="Markdown"
            )
            break

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the help menu."""
    await start(update, context)

# --- Main Application ---

def main() -> None:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN environment variable not set.")

    application = Application.builder().token(token).build()

    # Command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("quiz", quiz))
    application.add_handler(CommandHandler("flashcard", flashcard))
    
    # Callback handlers for inline buttons
    application.add_handler(CallbackQueryHandler(handle_quiz_answer, pattern="^quiz_"))
    application.add_handler(CallbackQueryHandler(handle_flashcard_reveal, pattern="^flash_"))

    application.run_polling()

if __name__ == "__main__":
    main()
