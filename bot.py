#!/usr/bin/env python3
"""
YouTube URL Telegram Bot - Python Version
Removes tracking parameters (si, pp) from YouTube and YouTube Music links
"""

import os
import re
import logging
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from telegram import Update, InlineQueryResultArticle, InputTextMessageContent
from telegram.ext import Application, CommandHandler, MessageHandler, InlineQueryHandler, filters, ContextTypes

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# YouTube URL patterns to match various formats (including YouTube Music)
YOUTUBE_PATTERNS = [
    re.compile(r'https?://(?:www\.)?youtube\.com/watch\?[^\s]+'),
    re.compile(r'https?://(?:www\.)?youtube\.com/shorts/[^\s]+'),
    re.compile(r'https?://youtu\.be/[^\s]+'),
    re.compile(r'https?://(?:www\.)?youtube\.com/embed/[^\s]+'),
    re.compile(r'https?://m\.youtube\.com/watch\?[^\s]+'),
    re.compile(r'https?://music\.youtube\.com/watch\?[^\s]+'),
    re.compile(r'https?://music\.youtube\.com/playlist\?[^\s]+'),
]


def clean_youtube_url(url_str: str) -> str:
    """
    Remove tracking parameters ('si', 'pp') from a YouTube URL.

    Args:
        url_str: The YouTube URL to clean

    Returns:
        The cleaned URL without tracking parameters
    """
    try:
        parsed_url = urlparse(url_str)
        query_params = parse_qs(parsed_url.query)

        # Track if any parameter was removed
        modified = False

        # Remove the 'si' parameter if it exists
        if 'si' in query_params:
            del query_params['si']
            modified = True

        # Remove the 'pp' parameter if it exists
        if 'pp' in query_params:
            del query_params['pp']
            modified = True

        # Only rebuild the URL if we modified it
        if modified:
            # Rebuild the query string
            new_query = urlencode(query_params, doseq=True)

            # Reconstruct the URL
            cleaned_url = urlunparse((
                parsed_url.scheme,
                parsed_url.netloc,
                parsed_url.path,
                parsed_url.params,
                new_query,
                parsed_url.fragment
            ))

            return cleaned_url

        return url_str
    except Exception as e:
        logger.error(f"Error cleaning URL {url_str}: {e}")
        return url_str


def remove_youtube_tracking(text: str) -> tuple[str, bool]:
    """
    Find YouTube URLs in text and remove tracking parameters.

    Args:
        text: The message text to process

    Returns:
        A tuple of (cleaned_text, was_modified)
    """
    modified = False
    result = text

    # Check each YouTube URL pattern
    for pattern in YOUTUBE_PATTERNS:
        matches = pattern.findall(result)

        for match in matches:
            cleaned = clean_youtube_url(match)
            if cleaned != match:
                result = result.replace(match, cleaned, 1)
                modified = True

    return result, modified


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /start command."""
    await update.message.reply_text(
        "Welcome! Send me YouTube or YouTube Music links and I'll remove the "
        "tracking parameters (si, pp) from them."
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming messages and process YouTube URLs."""
    if not update.message or not update.message.text:
        return

    message_text = update.message.text

    # Check if message contains YouTube links
    cleaned_text, modified = remove_youtube_tracking(message_text)

    if modified:
        # Send the cleaned URL(s)
        await update.message.reply_text(cleaned_text)


async def handle_inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline queries - clean YouTube URLs shared via inline mode."""
    if not update.inline_query:
        return

    query = update.inline_query.query.strip()

    # If no query provided, show help message
    if not query:
        results = [
            InlineQueryResultArticle(
                id="help",
                title="Paste a YouTube URL",
                description="Send me a YouTube or YouTube Music link to remove tracking parameters",
                input_message_content=InputTextMessageContent(
                    message_text="Paste a YouTube URL to clean it"
                )
            )
        ]
        await update.inline_query.answer(results, cache_time=300)
        return

    # Check if query contains YouTube links
    cleaned_text, modified = remove_youtube_tracking(query)

    results = []

    if modified:
        # Show the cleaned URL as a result
        results.append(
            InlineQueryResultArticle(
                id="cleaned",
                title="✓ Cleaned URL",
                description=cleaned_text,
                input_message_content=InputTextMessageContent(
                    message_text=cleaned_text
                )
            )
        )
        # Also show original for comparison
        results.append(
            InlineQueryResultArticle(
                id="original",
                title="Original URL",
                description=query,
                input_message_content=InputTextMessageContent(
                    message_text=query
                )
            )
        )
    else:
        # No tracking parameters found
        results.append(
            InlineQueryResultArticle(
                id="no_tracking",
                title="No tracking parameters found",
                description="This URL is already clean or doesn't contain YouTube links",
                input_message_content=InputTextMessageContent(
                    message_text=query
                )
            )
        )

    await update.inline_query.answer(results, cache_time=300)


def get_bot_token() -> str:
    """
    Get the bot token from environment variable or token.txt file.

    Returns:
        The bot token

    Raises:
        SystemExit: If token is not found
    """
    # Try environment variable first
    token = os.getenv('TELEGRAM_BOT_TOKEN')

    # If not set, try reading from token.txt
    if not token:
        try:
            with open('token.txt', 'r') as f:
                token = f.read().strip()
        except FileNotFoundError:
            pass

    if not token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable is not set and token.txt file not found")
        raise SystemExit(1)

    return token


def main() -> None:
    """Start the bot."""
    # Get the bot token
    token = get_bot_token()

    # Create the Application
    application = Application.builder().token(token).build()

    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(InlineQueryHandler(handle_inline_query))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Start the bot
    logger.info("Bot started successfully")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
