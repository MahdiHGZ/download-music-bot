#!/usr/bin/env python3
"""
Telegram Bot for Downloading Music Files
This bot downloads music files sent to it and saves them to a specified folder.
"""

import os
import logging
import asyncio
from pathlib import Path
from typing import Optional
from datetime import datetime

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
DOWNLOAD_FOLDER = os.getenv('DOWNLOAD_FOLDER', './downloads')
MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', '52428800'))  # 50MB default
AUTHORIZED_USER_ID = os.getenv('AUTHORIZED_USER_ID')  # Only this user can download files

# Supported audio formats
SUPPORTED_FORMATS = {
    '.mp3', '.m4a', '.wav', '.flac', '.ogg', '.aac', '.wma', '.opus'
}

class MusicDownloadBot:
    def __init__(self):
        self.download_folder = Path(DOWNLOAD_FOLDER)
        self.setup_download_folder()
    
    def setup_download_folder(self):
        """Create download folder if it doesn't exist"""
        self.download_folder.mkdir(parents=True, exist_ok=True)
        logger.info(f"Download folder: {self.download_folder.absolute()}")
    
    def is_user_authorized(self, user_id: int) -> bool:
        """Check if user is authorized to download files"""
        if not AUTHORIZED_USER_ID:
            return True  # If no authorized user set, allow everyone
        try:
            authorized_id = int(AUTHORIZED_USER_ID)
            return user_id == authorized_id
        except ValueError:
            logger.error(f"Invalid AUTHORIZED_USER_ID format: {AUTHORIZED_USER_ID}")
            return False
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        is_authorized = self.is_user_authorized(user.id)
        
        # Authorization status message
        if is_authorized:
            auth_status = "✅ **AUTHORIZED** - You can download music files!"
        else:
            auth_status = "❌ **NOT AUTHORIZED** - You cannot download music files."
        
        welcome_message = (
            "🎵 Welcome to Music Download Bot! 🎵\n\n"
            "👤 Your User ID: {}\n"
            "📝 Username: {}\n"
            "🔐 Status: {}\n\n"
            "I can download music files you send to me.\n\n"
            "📁 Files will be saved to: {}\n\n"
            "📋 Supported formats: {}\n"
            "📏 Max file size: {} MB\n\n"
            "Simply send me any music file and I'll download it for you!"
        ).format(
            user.id,
            user.username or "Not set",
            auth_status,
            self.download_folder.absolute(),
            ', '.join(SUPPORTED_FORMATS),
            MAX_FILE_SIZE // (1024 * 1024)
        )
        
        await update.message.reply_text(welcome_message, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_message = (
            "🎵 Music Download Bot Help 🎵\n\n"
            "Commands:\n"
            "/start - Start the bot\n"
            "/help - Show this help message\n"
            "/status - Show download folder status\n\n"
            "How to use:\n"
            "1. Send me any music file (audio, voice, or document)\n"
            "2. I'll download it to the specified folder\n"
            "3. You'll get a confirmation message\n\n"
            "Supported formats: {}\n"
            "Max file size: {} MB"
        ).format(
            ', '.join(SUPPORTED_FORMATS),
            MAX_FILE_SIZE // (1024 * 1024)
        )
        
        await update.message.reply_text(help_message)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        try:
            # Count files in download folder
            file_count = len([f for f in self.download_folder.iterdir() if f.is_file()])
            
            # Calculate folder size
            total_size = sum(f.stat().st_size for f in self.download_folder.iterdir() if f.is_file())
            total_size_mb = total_size / (1024 * 1024)
            
            status_message = (
                "📊 Download Folder Status 📊\n\n"
                "📁 Folder: {}\n"
                "📄 Files: {}\n"
                "💾 Total size: {:.2f} MB\n"
                "📏 Max file size: {} MB"
            ).format(
                self.download_folder.absolute(),
                file_count,
                total_size_mb,
                MAX_FILE_SIZE // (1024 * 1024)
            )
            
            await update.message.reply_text(status_message)
            
        except Exception as e:
            logger.error(f"Error getting status: {e}")
            await update.message.reply_text("❌ Error getting folder status")
    
    def get_safe_filename(self, original_filename: str, file_id: str, user_id: int) -> str:
        """Generate a filename for the downloaded file using original name with overwrite capability"""
        # Get file extension
        file_ext = Path(original_filename).suffix.lower()
        if not file_ext or file_ext not in SUPPORTED_FORMATS:
            file_ext = '.mp3'  # Default to mp3 if no valid extension
        
        # Get the base filename without extension
        base_name = Path(original_filename).stem
        
        # Clean the filename (remove special characters, limit length)
        # import re
        # clean_name = re.sub(r'[^\w\s-]', '', base_name)  # Remove special chars except spaces and hyphens
        # clean_name = re.sub(r'[-\s]+', '-', clean_name)  # Replace multiple spaces/hyphens with single hyphen
        # clean_name = clean_name.strip('-')  # Remove leading/trailing hyphens
        # clean_name = clean_name[:50]  # Limit length to 50 characters
        clean_name = base_name

        # If clean name is empty, use a default
        if not clean_name:
            clean_name = "music"
        
        # Use original filename format: original_name.ext
        # This allows overwriting of files with the same name
        safe_filename = f"{clean_name}{file_ext}"
        
        return safe_filename
    
    def check_file_exists(self, filename: str) -> tuple[bool, Path]:
        """Check if a file already exists and return info about it"""
        file_path = self.download_folder / filename
        exists = file_path.exists()
        return exists, file_path
    
    async def download_audio(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Download audio files (voice messages, audio files)"""
        try:
            user = update.effective_user
            
            # Check if user is authorized
            if not self.is_user_authorized(user.id):
                await update.message.reply_text(
                    "❌ **Access Denied!**\n\n"
                    "You are not authorized to download music files.\n"
                    "Contact the bot administrator for access."
                )
                logger.warning(f"Unauthorized download attempt by user {user.id} ({user.username})")
                return
            
            if update.message.audio:
                file = update.message.audio
                original_filename = file.file_name or f"audio_{file.file_id}"
            elif update.message.voice:
                file = update.message.voice
                original_filename = f"voice_{file.file_id}"
            else:
                return
            
            # Check file size
            if file.file_size and file.file_size > MAX_FILE_SIZE:
                await update.message.reply_text(
                    f"❌ File too large! Max size: {MAX_FILE_SIZE // (1024 * 1024)} MB"
                )
                return
            
            # Generate safe filename
            user_id = user.id
            safe_filename = self.get_safe_filename(original_filename, file.file_id, user_id)
            
            # Check if file already exists
            file_exists, file_path = self.check_file_exists(safe_filename)
            
            # Download file
            if file_exists:
                await update.message.reply_text("⏳ File already exists, overwriting...")
                logger.info(f"Overwriting existing file: {file_path}")
            else:
                await update.message.reply_text("⏳ Downloading audio file...")
            
            downloaded_file = await context.bot.get_file(file.file_id)
            await downloaded_file.download_to_drive(file_path)
            
            # Get file info
            file_size_mb = file_path.stat().st_size / (1024 * 1024)
            
            # Create success message based on whether file was overwritten
            if file_exists:
                success_message = (
                    f"✅ Audio file overwritten successfully!\n\n"
                    f"👤 User ID: {user_id}\n"
                    f"📁 Filename: {safe_filename}\n"
                    f"💾 Size: {file_size_mb:.2f} MB\n"
                    f"📂 Saved to: {file_path.absolute()}\n"
                    f"🔄 Previous file was replaced"
                )
            else:
                success_message = (
                    f"✅ Audio downloaded successfully!\n\n"
                    f"👤 User ID: {user_id}\n"
                    f"📁 Filename: {safe_filename}\n"
                    f"💾 Size: {file_size_mb:.2f} MB\n"
                    f"📂 Saved to: {file_path.absolute()}"
                )
            
            await update.message.reply_text(success_message)
            logger.info(f"Audio downloaded by user {user_id}: {file_path}")
            
        except Exception as e:
            logger.error(f"Error downloading audio: {e}")
            await update.message.reply_text("❌ Error downloading audio file")
    
    async def download_document(self, update: Update, context:ContextTypes.DEFAULT_TYPE):
        """Download document files (music files sent as documents)"""
        try:
            user = update.effective_user
            
            # Check if user is authorized
            if not self.is_user_authorized(user.id):
                await update.message.reply_text(
                    "❌ **Access Denied!**\n\n"
                    "You are not authorized to download music files.\n"
                    "Contact the bot administrator for access."
                )
                logger.warning(f"Unauthorized download attempt by user {user.id} ({user.username})")
                return
            
            document = update.message.document
            
            # Check if it's a supported audio format
            file_ext = Path(document.file_name).suffix.lower()
            if file_ext not in SUPPORTED_FORMATS:
                return  # Not a supported audio format
            
            # Check file size
            if document.file_size and document.file_size > MAX_FILE_SIZE:
                await update.message.reply_text(
                    f"❌ File too large! Max size: {MAX_FILE_SIZE // (1024 * 1024)} MB"
                )
                return
            
            # Generate safe filename
            user_id = user.id
            safe_filename = self.get_safe_filename(document.file_name, document.file_id, user_id)
            
            # Check if file already exists
            file_exists, file_path = self.check_file_exists(safe_filename)
            
            # Download file
            if file_exists:
                await update.message.reply_text("⏳ File already exists, overwriting...")
                logger.info(f"Overwriting existing file: {file_path}")
            else:
                await update.message.reply_text("⏳ Downloading music document...")
            
            downloaded_file = await context.bot.get_file(document.file_id)
            await downloaded_file.download_to_drive(file_path)
            
            # Get file info
            file_size_mb = file_path.stat().st_size / (1024 * 1024)
            
            # Create success message based on whether file was overwritten
            if file_exists:
                success_message = (
                    f"✅ Music document overwritten successfully!\n\n"
                    f"👤 User ID: {user_id}\n"
                    f"📁 Filename: {safe_filename}\n"
                    f"💾 Size: {file_size_mb:.2f} MB\n"
                    f"📂 Saved to: {file_path.absolute()}\n"
                    f"🔄 Previous file was replaced"
                )
            else:
                success_message = (
                    f"✅ Music document downloaded successfully!\n\n"
                    f"👤 User ID: {user_id}\n"
                    f"📁 Filename: {safe_filename}\n"
                    f"💾 Size: {file_size_mb:.2f} MB\n"
                    f"📂 Saved to: {file_path.absolute()}"
                )
            
            await update.message.reply_text(success_message)
            logger.info(f"Document downloaded by user {user_id}: {file_path}")
            
        except Exception as e:
            logger.error(f"Error downloading document: {e}")
            await update.message.reply_text("❌ Error downloading music document")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle incoming messages"""
        user = update.effective_user
        
        # Check if message contains audio, voice, or document
        if update.message.audio or update.message.voice:
            await self.download_audio(update, context)
        elif update.message.document:
            await self.download_document(update, context)
        else:
            # Send help for non-file messages
            if self.is_user_authorized(user.id):
                await update.message.reply_text(
                    "🎵 Send me a music file to download!\n"
                    "Use /help for more information."
                )
            else:
                await update.message.reply_text(
                    "❌ **Access Denied!**\n\n"
                    "You are not authorized to use this bot.\n"
                    "Contact the bot administrator for access."
                )
                logger.warning(f"Unauthorized message from user {user.id} ({user.username})")
    
    def run(self):
        """Run the bot"""
        if not TELEGRAM_BOT_TOKEN:
            logger.error("TELEGRAM_BOT_TOKEN not found in environment variables!")
            print("❌ Please set TELEGRAM_BOT_TOKEN in your .env file")
            return
        
        # Create application
        application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
        
        # Add command handlers
        application.add_handler(CommandHandler("start", self.start_command))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("status", self.status_command))
        
        # Add message handler for files
        application.add_handler(MessageHandler(
            filters.AUDIO | filters.VOICE | filters.Document.ALL, 
            self.handle_message
        ))
        
        # Add general message handler
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Start the bot
        logger.info("Starting Music Download Bot...")
        print("🚀 Starting Music Download Bot...")
        print(f"📁 Download folder: {self.download_folder.absolute()}")
        
        # Show authorization status
        if AUTHORIZED_USER_ID:
            print(f"🔐 **RESTRICTED ACCESS** - Only user ID {AUTHORIZED_USER_ID} can download files")
        else:
            print("🔓 **OPEN ACCESS** - All users can download files")
        
        application.run_polling(allowed_updates=Update.ALL_TYPES)

def main():
    """Main function"""
    bot = MusicDownloadBot()
    bot.run()

if __name__ == "__main__":
    main()
