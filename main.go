package main

import (
	"log"
	"net/url"
	"os"
	"regexp"
	"strings"

	tgbotapi "github.com/go-telegram-bot-api/telegram-bot-api/v5"
)

// YouTube URL patterns to match various formats (including YouTube Music)
var youtubePatterns = []*regexp.Regexp{
	regexp.MustCompile(`https?://(?:www\.)?youtube\.com/watch\?[^\s]+`),
	regexp.MustCompile(`https?://(?:www\.)?youtube\.com/shorts/[^\s]+`),
	regexp.MustCompile(`https?://youtu\.be/[^\s]+`),
	regexp.MustCompile(`https?://(?:www\.)?youtube\.com/embed/[^\s]+`),
	regexp.MustCompile(`https?://m\.youtube\.com/watch\?[^\s]+`),
	regexp.MustCompile(`https?://music\.youtube\.com/watch\?[^\s]+`),
	regexp.MustCompile(`https?://music\.youtube\.com/playlist\?[^\s]+`),
}

func main() {
	// Get the bot token from environment variable or token.txt file
	botToken := os.Getenv("TELEGRAM_BOT_TOKEN")

	// If environment variable is not set, try reading from token.txt
	if botToken == "" {
		tokenBytes, err := os.ReadFile("token.txt")
		if err == nil {
			botToken = strings.TrimSpace(string(tokenBytes))
		}
	}

	if botToken == "" {
		log.Fatal("TELEGRAM_BOT_TOKEN environment variable is not set and token.txt file not found")
	}

	// Create bot
	bot, err := tgbotapi.NewBotAPI(botToken)
	if err != nil {
		log.Fatalf("Failed to create bot: %v", err)
	}

	log.Printf("Authorized on account %s", bot.Self.UserName)

	// Configure update settings
	u := tgbotapi.NewUpdate(0)
	u.Timeout = 60

	// Get updates channel
	updates := bot.GetUpdatesChan(u)

	// Handle updates
	for update := range updates {
		if update.Message == nil {
			continue
		}

		// Check if message contains text
		if update.Message.Text == "" {
			continue
		}

		messageText := update.Message.Text

		// Handle /start command
		if messageText == "/start" {
			msg := tgbotapi.NewMessage(update.Message.Chat.ID,
				"Welcome! Send me YouTube or YouTube Music links and I'll remove the tracking parameters (si, pp) from them.")
			bot.Send(msg)
			continue
		}

		// Check if message contains YouTube links
		cleanedText, modified := removeYouTubeTracking(messageText)

		if modified {
			// Send the cleaned URL(s)
			msg := tgbotapi.NewMessage(update.Message.Chat.ID, cleanedText)
			msg.ReplyToMessageID = update.Message.MessageID
			bot.Send(msg)
		}
	}
}

// removeYouTubeTracking finds YouTube URLs in text and removes tracking parameters
func removeYouTubeTracking(text string) (string, bool) {
	modified := false
	result := text

	// Check each YouTube URL pattern
	for _, pattern := range youtubePatterns {
		matches := pattern.FindAllString(result, -1)

		for _, match := range matches {
			cleaned := cleanYouTubeURL(match)
			if cleaned != match {
				result = strings.Replace(result, match, cleaned, 1)
				modified = true
			}
		}
	}

	return result, modified
}

// cleanYouTubeURL removes tracking parameters ('si', 'pp') from a YouTube URL
func cleanYouTubeURL(urlStr string) string {
	parsedURL, err := url.Parse(urlStr)
	if err != nil {
		return urlStr
	}

	// Get query parameters
	query := parsedURL.Query()

	// Track if any parameter was removed
	modified := false

	// Remove the 'si' parameter
	if query.Has("si") {
		query.Del("si")
		modified = true
	}

	// Remove the 'pp' parameter
	if query.Has("pp") {
		query.Del("pp")
		modified = true
	}

	// Only update the URL if we modified it
	if modified {
		parsedURL.RawQuery = query.Encode()

		// Clean up the URL if there are no query parameters left
		cleanedURL := parsedURL.String()

		// Remove trailing '?' if no query parameters remain
		if strings.HasSuffix(cleanedURL, "?") {
			cleanedURL = strings.TrimSuffix(cleanedURL, "?")
		}

		return cleanedURL
	}

	return urlStr
}
