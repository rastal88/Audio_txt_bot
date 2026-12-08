# Audio_txt_bot

Telegram bot that turns voice messages into text.

Send the bot a voice message and it replies with the recognized text.

## How it works

1. The bot downloads the voice message to a temporary file.
2. `ffmpeg` (through `pydub`) converts it from OGA to WAV.
3. `SpeechRecognition` sends the audio to Google's speech recognition service (Russian language).
4. The bot replies with the text and deletes the temporary files.

## Stack

- Python 3.12
- pyTelegramBotAPI
- SpeechRecognition
- pydub + ffmpeg
- python-dotenv

## Setup

You need Python 3.12 and `ffmpeg` installed. Python 3.13+ is not supported yet: `pydub` 0.25.1 relies on the `audioop` module, which was removed from the standard library in Python 3.13.

```bash
git clone git@github.com:rastal88/Audio_txt_bot.git
cd Audio_txt_bot

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file from the example and put your bot token there:

```bash
cp .env.example .env
```

`.env`:

```txt
BOT_TOKEN=123456789:your_token_from_BotFather
```

Run the bot:

```bash
python bot.py
```

## Docker

```bash
docker build -t audio-txt-bot .
docker run --rm --env-file .env audio-txt-bot
```

The image already contains `ffmpeg`, so nothing else is needed on the host.

## Usage

- `/start` — short greeting and instructions.
- `/help` — help message.
- Send a voice message — the bot replies with the recognized text.

## Screenshots

![screen](screenshots/Scr_1.png)

![screen](screenshots/Scr_2.png)

![screen](screenshots/Scr_3.png)

## Limitations

- Google's free recognition service requires an internet connection and works best with short voice messages.
- Only Russian is configured (`language="ru-RU"` in `bot.py`).
- The token is read from the `BOT_TOKEN` environment variable and is never stored in the repository.
