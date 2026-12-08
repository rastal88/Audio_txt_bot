import logging
import os
import tempfile
from pathlib import Path

import speech_recognition
import telebot
from dotenv import load_dotenv
from pydub import AudioSegment

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

token = os.getenv("BOT_TOKEN")
if not token:
    raise RuntimeError("BOT_TOKEN is not set. Copy .env.example to .env and put your token there.")

bot = telebot.TeleBot(token)


def oga2wav(oga_path):
    wav_path = oga_path.with_suffix(".wav")
    audio = AudioSegment.from_file(oga_path)
    audio.export(wav_path, format="wav")
    return wav_path


def recognize_speech(oga_path):
    wav_path = oga2wav(oga_path)
    recognizer = speech_recognition.Recognizer()

    with speech_recognition.WavFile(wav_path) as source:
        wav_audio = recognizer.record(source)

    return recognizer.recognize_google(wav_audio, language="ru-RU")


def download_file(bot, file_id):
    file_info = bot.get_file(file_id)
    downloaded_file = bot.download_file(file_info.file_path)

    suffix = Path(file_info.file_path).suffix or ".oga"
    fd, path = tempfile.mkstemp(suffix=suffix)
    with os.fdopen(fd, "wb") as f:
        f.write(downloaded_file)

    return Path(path)


def remove_temp_files(path):
    if path is None:
        return

    for file_path in (path, path.with_suffix(".wav")):
        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            logger.warning("could not delete temporary file %s", file_path)


@bot.message_handler(commands=["start"])
def say_hi(message):
    bot.send_message(
        message.chat.id,
        "Привет, " + message.chat.first_name + "! Запиши аудио-сообщение и я переведу его в текст.",
    )


@bot.message_handler(commands=["help"])
def say_help(message):
    bot.send_message(message.chat.id, "May the force be with you!")


@bot.message_handler(content_types=["voice"])
def transcript(message):
    path = None
    try:
        bot.send_chat_action(message.chat.id, "typing")
        path = download_file(bot, message.voice.file_id)
        text = recognize_speech(path)
        bot.send_message(message.chat.id, text)
    except speech_recognition.UnknownValueError:
        bot.send_message(
            message.chat.id,
            "Не удалось распознать речь. Попробуй записать сообщение ещё раз, ближе к микрофону.",
        )
    except speech_recognition.RequestError:
        logger.exception("speech recognition service is unavailable")
        bot.send_message(message.chat.id, "Сервис распознавания сейчас недоступен. Попробуй позже.")
    except Exception:
        logger.exception("failed to process voice message")
        bot.send_message(message.chat.id, "Что-то пошло не так. Попробуй ещё раз.")
    finally:
        remove_temp_files(path)


if __name__ == "__main__":
    bot.polling()
