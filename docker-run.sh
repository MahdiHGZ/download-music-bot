#!/bin/bash

# Docker Compose Runner for Music Download Bot

set -e

echo "🎵 Music Download Bot - Docker Runner 🎵"
echo "========================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "📝 Please create a .env file with your bot configuration:"
    echo "   cp config.env.example .env"
    echo "   Then edit .env with your bot token and settings."
    exit 1
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p music logs

# Function to show usage
show_usage() {
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  start     - Start the bot (default)"
    echo "  stop      - Stop the bot"
    echo "  restart   - Restart the bot"
    echo "  logs      - Show bot logs"
    echo "  status    - Show bot status"
    echo "  build     - Rebuild the Docker image"
    echo "  clean     - Clean up containers and images"
    echo "  prod      - Run in production mode"
    echo ""
}

# Function to start bot
start_bot() {
    echo "🚀 Starting Music Download Bot with Docker Compose..."
    docker-compose up -d
    echo "✅ Bot started successfully!"
    echo "📊 Check status with: $0 status"
    echo "📝 View logs with: $0 logs"
}

# Function to stop bot
stop_bot() {
    echo "🛑 Stopping Music Download Bot..."
    docker-compose down
    echo "✅ Bot stopped successfully!"
}

# Function to show logs
show_logs() {
    echo "📝 Showing bot logs (Ctrl+C to exit)..."
    docker-compose logs -f
}

# Function to show status
show_status() {
    echo "📊 Bot Status:"
    docker-compose ps
    echo ""
    echo "📁 Music folder: $(pwd)/music"
    echo "📝 Logs folder: $(pwd)/logs"
}

# Function to build image
build_image() {
    echo "🔨 Building Docker image..."
    docker-compose build --no-cache
    echo "✅ Image built successfully!"
}

# Function to clean up
clean_up() {
    echo "🧹 Cleaning up Docker resources..."
    docker-compose down --rmi all --volumes --remove-orphans
    echo "✅ Cleanup completed!"
}

# Function to run in production mode
run_prod() {
    echo "🚀 Running in production mode..."
    docker-compose -f docker-compose.prod.yml up -d
    echo "✅ Production bot started!"
}

# Main script logic
case "${1:-start}" in
    start)
        start_bot
        ;;
    stop)
        stop_bot
        ;;
    restart)
        stop_bot
        sleep 2
        start_bot
        ;;
    logs)
        show_logs
        ;;
    status)
        show_status
        ;;
    build)
        build_image
        ;;
    clean)
        clean_up
        ;;
    prod)
        run_prod
        ;;
    help|--help|-h)
        show_usage
        ;;
    *)
        echo "❌ Unknown command: $1"
        show_usage
        exit 1
        ;;
esac
