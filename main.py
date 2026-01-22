import csv
import os
from dotenv import load_dotenv

from bot import TelegramBot

csv.field_size_limit(10 * 1024 * 1024)
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GIGACHAT_TOKEN = os.getenv("GIGACHAT_TOKEN")


def load_documents_from_csv(filepath: str) -> tuple[list[str], list[str]]:
    documents = []
    ids = []
    with open(filepath, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            documents.append(row["text"])
            ids.append(f"doc_{row['index']}")
    return documents, ids


if __name__ == "__main__":
    bot = TelegramBot(TELEGRAM_TOKEN, GIGACHAT_TOKEN)

    csv_path = os.path.join(os.path.dirname(__file__), "documents.csv")
    documents, ids = load_documents_from_csv(csv_path)
    bot.rag.add_documents(documents, ids)

    bot.run()
