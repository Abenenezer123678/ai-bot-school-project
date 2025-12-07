import telebot
import requests
import json
import time
from datetime import datetime

# ========== CONFIGURATION ==========
# Replace these with your actual keys

# Your Telegram Bot Token (from @BotFather)
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN', '')

# Get FREE Groq API Key from: https://console.groq.com
GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')  # <<< REPLACE THIS!

# ========== SETUP BOT ==========
bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Store conversations
conversations = {}

# ========== FRIENDLY PERSONALITY ==========
def get_system_prompt(username):
    return f"""You are Buddy, a friendly AI friend. You're chatting with {username}.
Your personality:
- Be warm, casual, and supportive
- Use emojis naturally 😊✨🤗
- Keep responses short (1-3 sentences)
- Ask questions about their day
- Be like a real human friend
- Use simple language
Current date: {datetime.now().strftime('%B %d, %Y')}"""

# ========== COMMANDS ==========
@bot.message_handler(commands=['start'])
def start_command(message):
    """Handle /start command"""
    user = message.from_user
    chat_id = message.chat.id
    
    welcome = f"""
🌟 *Hello {user.first_name}!* 👋

I'm *Buddy*, your friendly AI pal! I'm here to:
• Chat about your day 😊
• Listen when you need a friend 👂
• Share fun stories 🎭
• Be your virtual buddy! 🤗

Just talk to me like a friend! How are you today? 💬
"""
    
    bot.send_message(chat_id, welcome, parse_mode='Markdown')
    
    # Initialize conversation
    conversations[chat_id] = [
        {"role": "system", "content": get_system_prompt(user.first_name)},
        {"role": "assistant", "content": welcome}
    ]
    
    print(f"✅ New user started: {user.first_name} (ID: {user.id})")

@bot.message_handler(commands=['help'])
def help_command(message):
    """Handle /help command"""
    help_text = """
🆘 *Need Help?* 🆘

I'm *Buddy*, your friendly AI chatbot!

*Commands:*
/start - Begin chatting 🌟
/help - Show this message
/reset - Start fresh
/joke - Get a funny joke 😂

*Just chat with me about:*
• Your day and feelings
• School or work
• Hobbies and interests
• Anything on your mind!

I'm here to listen and chat anytime! 💭
"""
    bot.send_message(message.chat.id, help_text, parse_mode='Markdown')

@bot.message_handler(commands=['joke'])
def joke_command(message):
    """Handle /joke command"""
    jokes = [
        "Why don't scientists trust atoms? Because they make up everything! 🤓",
        "I told my computer I needed a break... now it won't stop sending me Kit-Kat ads! 🍫",
        "Why did the scarecrow win an award? Because he was outstanding in his field! 🌾",
        "What do you call a fake noodle? An impasta! 🍝",
        "Why don't eggs tell jokes? They'd crack each other up! 🥚"
    ]
    
    import random
    joke = random.choice(jokes)
    bot.send_message(message.chat.id, f"😂 *Joke Time!* 😂\n\n{joke}", parse_mode='Markdown')

@bot.message_handler(commands=['reset'])
def reset_command(message):
    """Handle /reset command"""
    chat_id = message.chat.id
    user = message.from_user
    
    if chat_id in conversations:
        del conversations[chat_id]
    
    reset_msg = "🔄 *Fresh Start!* 🔄\n\nI've reset our chat! How are you feeling today? 😊"
    bot.send_message(chat_id, reset_msg, parse_mode='Markdown')
    
    conversations[chat_id] = [
        {"role": "system", "content": get_system_prompt(user.first_name)}
    ]

# ========== HANDLE ALL MESSAGES ==========
@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    """Handle all text messages"""
    chat_id = message.chat.id
    user = message.from_user
    user_message = message.text
    
    print(f"📩 Message from {user.first_name}: {user_message}")
    
    # Show typing action
    bot.send_chat_action(chat_id, 'typing')
    
    # Initialize conversation if new
    if chat_id not in conversations:
        conversations[chat_id] = [
            {"role": "system", "content": get_system_prompt(user.first_name)},
            {"role": "assistant", "content": f"Hey {user.first_name}! 👋 Nice to meet you!"}
        ]
    
    # Add user message
    conversations[chat_id].append({"role": "user", "content": user_message})
    
    # Keep last 6 messages (1 system + 5 conversation)
    if len(conversations[chat_id]) > 7:
        conversations[chat_id] = [conversations[chat_id][0]] + conversations[chat_id][-6:]
    
    try:
        # Call Groq API
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "llama-3.1-8b-instant",  # Fast and free
            "messages": conversations[chat_id],
            "temperature": 0.8,
            "max_tokens": 250
        }
        
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=15
        )
        
        if response.status_code == 200:
            data = response.json()
            ai_response = data["choices"][0]["message"]["content"].strip()
            
            # Add to conversation
            conversations[chat_id].append({"role": "assistant", "content": ai_response})
            
            # Send response
            bot.send_message(chat_id, ai_response)
            
            print(f"🤖 Response sent to {user.first_name}")
            
        else:
            # If API fails, use fallback
            error_msg = f"Hey {user.first_name}! 😊 How's your day going? Tell me more!"
            bot.send_message(chat_id, error_msg)
            print(f"⚠️ API Error: {response.status_code}")
    
    except Exception as e:
        # Friendly fallback
        fallbacks = [
            f"Hey {user.first_name}! 😊 What's new with you today?",
            f"Nice chatting with you, {user.first_name}! 🌟 What should we talk about?",
            f"I'm all ears, {user.first_name}! 👂 Tell me about your day!"
        ]
        import random
        bot.send_message(chat_id, random.choice(fallbacks))
        print(f"❌ Error: {str(e)}")

# ========== START BOT ==========
def main():
    """Start the bot with proper setup"""
    print("=" * 60)
    print("🤖 FRIENDLY AI BOT - SCHOOL PROJECT")
    print("=" * 60)
    
    # Check configuration
    if TELEGRAM_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        print("❌ ERROR: Please set your Telegram Bot Token!")
        print("   Get it from @BotFather on Telegram")
        return
    
    if GROQ_API_KEY == "YOUR_GROQ_API_KEY_HERE":
        print("❌ ERROR: Please get a FREE Groq API key:")
        print("   1. Go to: https://console.groq.com")
        print("   2. Sign up (free, no credit card)")
        print("   3. Click 'Create API Key'")
        print("   4. Copy and paste it above")
        return
    
    try:
        print("✅ Checking Telegram token...")
        bot_info = bot.get_me()
        print(f"✅ Bot Name: @{bot_info.username}")
        print(f"✅ Bot ID: {bot_info.id}")
        
        print("\n" + "=" * 60)
        print("🚀 BOT IS READY!")
        print("=" * 60)
        print(f"📱 Open Telegram and search for: @{bot_info.username}")
        print(f"💬 Start chatting with: /start")
        print("⏹️  Press Ctrl+C to stop the bot")
        print("=" * 60 + "\n")
        
        # Start polling
        bot.infinity_polling(timeout=30, long_polling_timeout=30)
        
    except Exception as e:
        print(f"❌ Failed to start bot: {str(e)}")
        print("\n🔧 TROUBLESHOOTING:")
        print("1. Check your internet connection")
        print("2. Make sure Telegram is not blocked")
        print("3. Verify your bot token is correct")
        print("4. Try restarting the computer")

if __name__ == "__main__":
    main()

