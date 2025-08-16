# Makefile for Music Download Bot

.PHONY: help build start stop restart logs status clean dev prod shell

# Default target
help:
	@echo "🎵 Music Download Bot - Available Commands 🎵"
	@echo "=============================================="
	@echo ""
	@echo "Docker Commands:"
	@echo "  make build     - Build Docker image"
	@echo "  make start     - Start the bot"
	@echo "  make stop      - Stop the bot"
	@echo "  make restart   - Restart the bot"
	@echo "  make logs      - Show bot logs"
	@echo "  make status    - Show bot status"
	@echo "  make clean     - Clean up containers and images"
	@echo "  make prod      - Run in production mode"
	@echo "  make shell     - Open shell in running container"
	@echo ""
	@echo "Development Commands:"
	@echo "  make install   - Install Python dependencies"
	@echo "  make test      - Run basic syntax check"
	@echo "  make format    - Format Python code"
	@echo ""

# Docker commands
build:
	@echo "🔨 Building Docker image..."
	docker-compose build --no-cache

start:
	@echo "🚀 Starting Music Download Bot..."
	docker-compose up -d
	@echo "✅ Bot started! Check status with: make status"

stop:
	@echo "🛑 Stopping Music Download Bot..."
	docker-compose down
	@echo "✅ Bot stopped!"

restart: stop
	@sleep 2
	@make start

logs:
	@echo "📝 Showing bot logs (Ctrl+C to exit)..."
	docker-compose logs -f

status:
	@echo "📊 Bot Status:"
	docker-compose ps
	@echo ""
	@echo "📁 Music folder: $(PWD)/music"
	@echo "📝 Logs folder: $(PWD)/logs"

clean:
	@echo "🧹 Cleaning up Docker resources..."
	docker-compose down --rmi all --volumes --remove-orphans
	@echo "✅ Cleanup completed!"



prod:
	@echo "🚀 Running in production mode..."
	docker-compose -f docker-compose.prod.yml up -d
	@echo "✅ Production bot started!"

shell:
	@echo "🐚 Opening shell in running container..."
	docker-compose exec telegram-bot /bin/bash

# Development commands
install:
	@echo "📦 Installing Python dependencies..."
	pip install -r requirements.txt

test:
	@echo "🧪 Running syntax check..."
	python -m py_compile music_download_bot.py
	@echo "✅ Syntax check passed!"

format:
	@echo "🎨 Formatting Python code..."
	@if command -v black >/dev/null 2>&1; then \
		black music_download_bot.py; \
	else \
		echo "⚠️  Black formatter not installed. Install with: pip install black"; \
	fi

# Setup commands
setup:
	@echo "🔧 Setting up the project..."
	@if [ ! -f .env ]; then \
		echo "📝 Creating .env file from template..."; \
		cp config.env.example .env; \
		echo "⚠️  Please edit .env with your bot token and settings"; \
	else \
		echo "✅ .env file already exists"; \
	fi
	@echo "📁 Creating necessary directories..."
	mkdir -p music logs
	@echo "✅ Setup completed!"
	@echo "📝 Next steps:"
	@echo "   1. Edit .env with your bot token"
	@echo "   2. Run: make start"

# Quick start
quick: setup start
	@echo "🎉 Bot is ready! Check status with: make status"
