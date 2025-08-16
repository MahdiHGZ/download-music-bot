# 🎵 Music Download Telegram Bot

A Python-based Telegram bot that automatically downloads music files sent to it and saves them to a specified folder.

## ✨ Features

- **Automatic Downloads**: Downloads music files sent as audio, voice messages, or documents
- **Multiple Formats**: Supports MP3, M4A, WAV, FLAC, OGG, AAC, WMA, and OPUS formats
- **Original Filenames**: Preserves the original filename sent by users with automatic overwriting
- **User Tracking**: Each downloaded file includes the sender's Telegram User ID for easy identification
- **Access Control**: Restrict downloads to specific authorized users only
- **File Size Limits**: Configurable maximum file size (default: 50MB)
- **Status Tracking**: Commands to check download folder status
- **User-Friendly**: Clear feedback messages and error handling

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

#### Prerequisites
- Docker and Docker Compose installed
- A Telegram account
- A Telegram bot token (get from [@BotFather](https://t.me/botfather))

#### Quick Setup
```bash
# Clone or download this repository
cd download-music-bot

# Create configuration file
cp config.env.example .env

# Edit .env with your bot token and settings
# Then run with Docker Compose:
./docker-run.sh start
```

### Option 2: Local Python Installation

#### Prerequisites
- Python 3.8 or higher
- A Telegram account
- A Telegram bot token (get from [@BotFather](https://t.me/botfather))

#### Installation
```bash
# Clone or download this repository
cd download-music-bot

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

1. **Create a `.env` file** in the project root:
```bash
cp config.env.example .env
```

2. **Edit the `.env` file** with your settings:
```env
# Your Telegram bot token from @BotFather
TELEGRAM_BOT_TOKEN=your_actual_bot_token_here

# Where to save downloaded music files
DOWNLOAD_FOLDER=./downloads

# Maximum file size in bytes (50MB = 52428800 bytes)
MAX_FILE_SIZE=52428800
```

### 4. Get Your Bot Token

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the token provided by BotFather
5. Paste it in your `.env` file

### 5. Run the Bot

```bash
python music_download_bot.py
```

The bot will start and show:
```
🚀 Starting Music Download Bot...
📁 Download folder: /path/to/your/downloads
```

## 📱 How to Use

### Bot Commands

- `/start` - Welcome message and bot information
- `/help` - Show help and usage instructions
- `/status` - Display download folder statistics

### Downloading Music

1. **Send Audio Files**: Send any music file directly to the bot
2. **Voice Messages**: Send voice messages (will be converted to audio)
3. **Documents**: Send music files as documents (supports more formats)

The bot will:
- ✅ Check file format and size
- ⏳ Download the file to your specified folder
- 📁 Generate a unique filename with timestamp
- 💬 Send confirmation with file details

## 🎯 Supported File Formats

- **MP3** - Most common audio format
- **M4A** - Apple's audio format
- **WAV** - Uncompressed audio
- **FLAC** - Lossless audio compression
- **OGG** - Open source audio format
- **AAC** - Advanced Audio Coding
- **WMA** - Windows Media Audio
- **OPUS** - Modern audio codec

## ⚙️ Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `TELEGRAM_BOT_TOKEN` | Required | Your bot token from @BotFather |
| `DOWNLOAD_FOLDER` | `./music` | Where to save music files |
| `MAX_FILE_SIZE` | `52428800` | Maximum file size in bytes (50MB) |
| `AUTHORIZED_USER_ID` | Empty | Only this user can download files (leave empty for all users) |

## 📁 File Naming Convention

Downloaded files preserve the original filename and overwrite existing files:
```
{original_filename}.ext
```

Examples: 
- `my-favorite-song.mp3`
- `artist-track-title.flac`
- `voice-message.ogg`

**Benefits:**
- **Original Names**: Preserves the exact filename sent by users
- **Simple Organization**: Clean, readable filenames without extra prefixes
- **Overwrite Support**: New files replace old ones with the same name
- **Easy Finding**: Files keep their meaningful names for quick access
- **Clean Format**: Special characters are cleaned for file system compatibility
- **No Duplicates**: Same filename always refers to the latest version

## 🔐 Access Control

The bot can be configured to only allow specific users to download music files:

### Restrict to Specific User
```env
# Only user with ID 123456789 can download files
AUTHORIZED_USER_ID=123456789
```

### Allow All Users
```env
# Leave empty to allow everyone
AUTHORIZED_USER_ID=
```

### How to Find Your User ID
1. Start the bot with `/start`
2. The bot will show your User ID in the welcome message
3. Copy that ID and set it in your `.env` file

**Benefits:**
- 🔒 **Security**: Only authorized users can download files
- 📊 **Tracking**: Know exactly who has access
- 🚫 **Prevention**: Block unauthorized users from using the bot
- 📝 **Logging**: All access attempts are logged

## 🔧 Customization

### Change Download Folder
```env
DOWNLOAD_FOLDER=/path/to/your/music/folder
```

### Adjust File Size Limit
```env
# 100MB limit
MAX_FILE_SIZE=104857600

# 25MB limit
MAX_FILE_SIZE=26214400
```

### Add More Audio Formats
Edit the `SUPPORTED_FORMATS` set in `music_download_bot.py`:
```python
SUPPORTED_FORMATS = {
    '.mp3', '.m4a', '.wav', '.flac', '.ogg', '.aac', '.wma', '.opus',
    '.m4b', '.amr'  # Add your preferred formats
}
```

### Customize Filename Format
The bot automatically cleans filenames for file system compatibility:
- Removes special characters (except letters, numbers, spaces, hyphens)
- Limits filename length to 50 characters
- Replaces multiple spaces/hyphens with single ones
- **Overwrites existing files** with the same name automatically

**Overwrite Behavior:**
- If a file with the same name already exists, it will be replaced
- This ensures you always have the latest version of a song
- No duplicate files with different timestamps
- Clean, organized music library

To modify this behavior, edit the `get_safe_filename` and `check_file_exists` methods in `music_download_bot.py`.

## 🛠️ Troubleshooting

### Common Issues

1. **"TELEGRAM_BOT_TOKEN not found"**
   - Make sure you have a `.env` file
   - Check that the token is correctly copied from @BotFather

2. **"File too large"**
   - Increase `MAX_FILE_SIZE` in your `.env` file
   - Or compress your audio files before sending

3. **Bot not responding**
   - Check if the bot is running
   - Verify your bot token is correct
   - Make sure you've started a conversation with `/start`

4. **Permission errors**
   - Ensure the download folder is writable
   - Check file permissions on your system

5. **"Access Denied" messages**
   - Check if `AUTHORIZED_USER_ID` is set in your `.env` file
   - Verify your Telegram User ID matches the authorized ID
   - Use `/start` command to see your User ID

### Logs

The bot logs all activities. Check the console output for:
- Download confirmations
- Error messages
- File processing status

## 🔒 Security Notes

- **Never share your bot token** - it gives full control over your bot
- **Use private chats** - the bot can see all messages sent to it
- **Monitor downloads** - check your download folder regularly
- **File validation** - the bot only accepts supported audio formats

## 🐳 Docker Deployment

### Docker Compose Commands

```bash
# Start the bot
./docker-run.sh start
# or: docker-compose up -d

# Stop the bot
./docker-run.sh stop
# or: docker-compose down

# View logs
./docker-run.sh logs
# or: docker-compose logs -f

# Check status
./docker-run.sh status
# or: docker-compose ps

# Rebuild image
./docker-run.sh build
# or: docker-compose build --no-cache

# Production mode
./docker-run.sh prod

# Clean up everything
./docker-run.sh clean
```

### Docker Features

- **🔄 Auto-restart**: Bot automatically restarts if it crashes
- **📁 Persistent Storage**: Downloads and logs persist across restarts
- **🔒 Security**: Non-root user, resource limits, health checks
- **📊 Monitoring**: Built-in health checks and logging
- **⚡ Performance**: Optimized Python image with minimal dependencies

### Production Deployment

```bash
# Use production configuration
./docker-run.sh prod

# Or manually:
docker-compose -f docker-compose.prod.yml up -d
```

### Environment Variables

The following environment variables are automatically loaded:

| Variable | Docker Default | Description |
|----------|---------------|-------------|
| `TELEGRAM_BOT_TOKEN` | From `.env` | Your bot token |
| `DOWNLOAD_FOLDER` | `/app/music` | Container music path |
| `MAX_FILE_SIZE` | From `.env` | Max file size in bytes |
| `AUTHORIZED_USER_ID` | From `.env` | Authorized user ID |

## 📚 Dependencies

- `python-telegram-bot` - Official Telegram Bot API wrapper
- `requests` - HTTP library for file downloads
- `python-dotenv` - Environment variable management

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve this bot!

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review the console logs for error messages
3. Ensure all dependencies are installed
4. Verify your bot token and configuration

---

**Happy Music Downloading! 🎵🎶**
