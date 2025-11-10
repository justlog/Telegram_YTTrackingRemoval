# YouTube URL Telegram Bot

A Telegram bot that removes tracking parameters (specifically the `si` parameter) from YouTube and YouTube Music links. Available in both **Go** and **Python** implementations.

## Features

- Detects YouTube URLs in messages (supports youtube.com, youtu.be, shorts, embed formats, and YouTube Music)
- Removes the `si` tracking parameter from URLs
- Replies with cleaned URLs
- Cross-platform support
- Token can be provided via environment variable or `token.txt` file

## Setup

### Prerequisites

Choose one implementation:

**Go Version:**
- Go 1.21 or later

**Python Version:**
- Python 3.8 or later
- pip

**Both versions require:**
- A Telegram bot token from [@BotFather](https://t.me/botfather)

### Getting a Telegram Bot Token

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` and follow the instructions
3. Copy the bot token provided

### Configuration

You can provide your bot token in two ways:

**Option 1: Environment Variable**

**Linux/Mac:**
```bash
export TELEGRAM_BOT_TOKEN="your-bot-token-here"
```

**Windows (PowerShell):**
```powershell
$env:TELEGRAM_BOT_TOKEN="your-bot-token-here"
```

**Windows (CMD):**
```cmd
set TELEGRAM_BOT_TOKEN=your-bot-token-here
```

**Option 2: token.txt File**

Create a file named `token.txt` in the same directory as the bot and paste your token:
```
your-bot-token-here
```

---

## Go Version

### Installation

```bash
go mod download
```

### Running Locally

```bash
go run main.go
```

### Building for Linux

To build a Linux binary from Windows or any other platform:

```bash
set GOOS=linux
set GOARCH=amd64
set CGO_ENABLED=0
go build -ldflags "-s -w" -o youtube-bot-linux
```

For Linux ARM64 (e.g., Raspberry Pi):
```bash
set GOOS=linux
set GOARCH=arm64
set CGO_ENABLED=0
go build -ldflags "-s -w" -o youtube-bot-linux-arm64
```

### Building for Windows

```bash
go build -o youtube-bot.exe
```

### Deploying on Linux

1. Copy the binary to your Linux server:
```bash
scp youtube-bot-linux user@server:/path/to/destination/
```

2. SSH into your server and make the binary executable:
```bash
chmod +x youtube-bot-linux
```

3. Run the bot (with token.txt or environment variable):
```bash
./youtube-bot-linux
```

---

## Python Version

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

Or install directly:
```bash
pip install python-telegram-bot==21.7
```

### Running Locally

```bash
python bot.py
```

Or on Linux/Mac:
```bash
python3 bot.py
```

### Making it Executable (Linux/Mac)

```bash
chmod +x bot.py
./bot.py
```

---

## Running as a Service (Linux)

### Go Version with systemd

Create a service file at `/etc/systemd/system/youtube-bot.service`:

```ini
[Unit]
Description=YouTube URL Telegram Bot (Go)
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/bot
Environment="TELEGRAM_BOT_TOKEN=your-bot-token-here"
ExecStart=/path/to/bot/youtube-bot-linux
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Python Version with systemd

Create a service file at `/etc/systemd/system/youtube-bot-python.service`:

```ini
[Unit]
Description=YouTube URL Telegram Bot (Python)
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/bot
Environment="TELEGRAM_BOT_TOKEN=your-bot-token-here"
ExecStart=/usr/bin/python3 /path/to/bot/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable youtube-bot  # or youtube-bot-python
sudo systemctl start youtube-bot   # or youtube-bot-python
sudo systemctl status youtube-bot  # or youtube-bot-python
```

## Usage

1. Start a chat with your bot on Telegram
2. Send `/start` to get a welcome message
3. Send any message containing YouTube URLs
4. The bot will reply with the cleaned URLs (without the `si` parameter)

### Example

**Input:**
```
https://youtu.be/wo84LFzx5nI?si=fUb4UryvZamKWmhL
```

**Output:**
```
https://youtu.be/wo84LFzx5nI
```

## Supported YouTube URL Formats

- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/shorts/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`
- `https://m.youtube.com/watch?v=VIDEO_ID`
- `https://music.youtube.com/watch?v=VIDEO_ID`
- `https://music.youtube.com/playlist?list=PLAYLIST_ID`

## Project Structure

```
.
├── main.go              # Go implementation
├── go.mod               # Go dependencies
├── bot.py               # Python implementation
├── requirements.txt     # Python dependencies
├── token.txt            # Bot token (optional, gitignored)
├── run.sh               # Helper script for running
└── README.md            # This file
```

## License

MIT
