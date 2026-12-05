import logging
import os
import random
import string
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a welcome message when /start is issued."""
    await update.message.reply_text(
        "Hello! I am an educational bot.\n"
        "Use /verify to get a verification code."
    )

async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Generate and send a random verification code."""
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    await update.message.reply_text(
        f"Your verification code is: `{code}`\n"
        "Keep it safe!",
        parse_mode="Markdown"
    )

def main() -> None:
    """Start the bot."""
    # Get the token from environment variables (set on Render)
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN environment variable not set.")

    # Create the Application
    application = Application.builder().token(token).build()

    # Register command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("verify", verify))

    # Run the bot (Polling mode – suitable for Background Worker)
    application.run_polling()

if __name__ == "__main__":
    main()
