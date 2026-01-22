from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

from rag import SimpleRAG


class TelegramBot:
    def __init__(self, telegram_token: str, gigachat_token: str):
        self.rag = SimpleRAG(gigachat_token)
        self.app = Application.builder().token(telegram_token).build()
        self._setup_handlers()

    def _setup_handlers(self):
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("add", self.add_command))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Hello! I'm a RAG chatbot.\n\n"
            "Just send a message to ask a question!"
        )

    async def add_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text.replace("/add", "", 1).strip()
        if not text:
            await update.message.reply_text("Please provide text after /add command")
            return

        doc_id = f"doc_{update.message.message_id}"
        self.rag.add_documents([text], [doc_id])
        await update.message.reply_text("Document added to knowledge base!")

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        question = update.message.text
        await update.message.chat.send_action("typing")

        try:
            answer = self.rag.query(question)
            await update.message.reply_text(answer)
        except Exception as e:
            await update.message.reply_text(f"Error: {str(e)}")

    def run(self):
        print("Bot is running...")
        self.app.run_polling()
