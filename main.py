import discord
from discord import app_commands
import json
import os
from deep_translator import GoogleTranslator

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

PREFERENCES_FILE = "user_preferences.json"
SERVER_CONFIG_FILE = "server_config.json"

SUPPORTED_LANGUAGES = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "zh": "Chinese",
    "ja": "Japanese",
    "ko": "Korean",
    "pt": "Portuguese",
    "ru": "Russian",
    "ar": "Arabic",
    "hi": "Hindi",
    "it": "Italian"
}

def load_preferences():
    if os.path.exists(PREFERENCES_FILE):
        with open(PREFERENCES_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_preferences(preferences):
    with open(PREFERENCES_FILE, 'w') as f:
        json.dump(preferences, f, indent=2)

def load_server_config():
    if os.path.exists(SERVER_CONFIG_FILE):
        with open(SERVER_CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_server_config(config):
    with open(SERVER_CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

user_preferences = load_preferences()
server_config = load_server_config()

def translate_text(text, target_language):
    try:
        translated = GoogleTranslator(source='auto', target=target_language).translate(text)
        return translated
    except Exception as e:
        print(f"Translation error: {e}")
        return None

def is_bot_enabled_in_server(guild_id):
    return str(guild_id) in server_config

@client.event
async def on_ready():
    await tree.sync()
    print(f'Bot is ready! Logged in as {client.user}')
    print(f'Connected to {len(client.guilds)} servers')

@tree.command(name="setup", description="[ADMIN] Set up the translation bot in a specific channel")
@app_commands.describe(channel="The channel where the bot will be active")
@app_commands.default_permissions(administrator=True)
async def setup(interaction: discord.Interaction, channel: discord.TextChannel):
    guild_id = str(interaction.guild.id)
    
    server_config[guild_id] = {
        "channel_id": channel.id,
        "enabled": True
    }
    save_server_config(server_config)
    
    embed = discord.Embed(
        title="✅ Translation Bot Configured!",
        description=f"The bot is now active in {channel.mention}",
        color=discord.Color.green()
    )
    embed.add_field(
        name="How it works",
        value="• Users can set their language with `/setlanguage`\n"
              "• Messages in the configured channel will be auto-translated\n"
              "• Right-click any message → Apps → 'Translate to My Language'",
        inline=False
    )
    embed.add_field(
        name="To disable",
        value="Use `/disable` command",
        inline=False
    )
    
    await interaction.response.send_message(embed=embed)

@tree.command(name="disable", description="[ADMIN] Disable the translation bot in this server")
@app_commands.default_permissions(administrator=True)
async def disable(interaction: discord.Interaction):
    guild_id = str(interaction.guild.id)
    
    if guild_id in server_config:
        del server_config[guild_id]
        save_server_config(server_config)
        await interaction.response.send_message("✅ Translation bot has been disabled in this server.", ephemeral=True)
    else:
        await interaction.response.send_message("⚠️ The bot was not configured in this server.", ephemeral=True)

@tree.command(name="status", description="Check if the translation bot is configured")
async def status(interaction: discord.Interaction):
    guild_id = str(interaction.guild.id)
    
    if guild_id in server_config:
        channel_id = server_config[guild_id]["channel_id"]
        channel = interaction.guild.get_channel(channel_id)
        if channel:
            await interaction.response.send_message(
                f"✅ Translation bot is active in {channel.mention}",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                "⚠️ Bot is configured but the channel no longer exists. Please run `/setup` again.",
                ephemeral=True
            )
    else:
        await interaction.response.send_message(
            "❌ Translation bot is not configured. An admin needs to run `/setup` first.",
            ephemeral=True
        )

@client.event
async def on_member_join(member):
    guild_id = str(member.guild.id)
    
    if not is_bot_enabled_in_server(guild_id):
        return
    
    try:
        channel_id = server_config[guild_id]["channel_id"]
        channel = member.guild.get_channel(channel_id)
        
        embed = discord.Embed(
            title="Welcome! 🌍",
            description=f"Hello {member.mention}! Our server has translation support enabled in {channel.mention if channel else 'a channel'}.",
            color=discord.Color.blue()
        )
        
        languages_list = "\n".join([f"• `{code}` - {name}" for code, name in SUPPORTED_LANGUAGES.items()])
        embed.add_field(name="Available Languages", value=languages_list, inline=False)
        embed.add_field(name="How to set", value="Type `/setlanguage` and choose your language", inline=False)
        
        await member.send(embed=embed)
    except discord.Forbidden:
        print(f"Could not send DM to {member.name}")
    except Exception as e:
        print(f"Error sending welcome message: {e}")

@tree.command(name="setlanguage", description="Set your preferred language for message translations")
@app_commands.describe(language="Choose your preferred language")
@app_commands.choices(language=[
    app_commands.Choice(name="English", value="en"),
    app_commands.Choice(name="Spanish", value="es"),
    app_commands.Choice(name="French", value="fr"),
    app_commands.Choice(name="German", value="de"),
    app_commands.Choice(name="Chinese", value="zh"),
    app_commands.Choice(name="Japanese", value="ja"),
    app_commands.Choice(name="Korean", value="ko"),
    app_commands.Choice(name="Portuguese", value="pt"),
    app_commands.Choice(name="Russian", value="ru"),
    app_commands.Choice(name="Arabic", value="ar"),
    app_commands.Choice(name="Hindi", value="hi"),
    app_commands.Choice(name="Italian", value="it"),
])
async def setlanguage(interaction: discord.Interaction, language: app_commands.Choice[str]):
    user_id = str(interaction.user.id)
    user_preferences[user_id] = language.value
    save_preferences(user_preferences)
    
    language_name = SUPPORTED_LANGUAGES.get(language.value, language.value)
    await interaction.response.send_message(
        f"✅ Your language preference has been set to **{language_name}**! You will now see translations of messages in {language_name}.",
        ephemeral=True
    )

@tree.context_menu(name="Translate to My Language")
async def translate_message(interaction: discord.Interaction, message: discord.Message):
    user_id = str(interaction.user.id)
    user_language = user_preferences.get(user_id)
    
    if not user_language:
        await interaction.response.send_message(
            "⚠️ Please set your language preference first using `/setlanguage`",
            ephemeral=True
        )
        return
    
    if not message.content:
        await interaction.response.send_message(
            "⚠️ This message has no text content to translate.",
            ephemeral=True
        )
        return
    
    await interaction.response.defer(ephemeral=True)
    
    translated = translate_text(message.content, user_language)
    
    if translated:
        language_name = SUPPORTED_LANGUAGES.get(user_language, user_language)
        embed = discord.Embed(
            title=f"Translation to {language_name}",
            description=translated,
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"Original message by {message.author.display_name}")
        await interaction.followup.send(embed=embed, ephemeral=True)
    else:
        await interaction.followup.send(
            "❌ Sorry, I couldn't translate this message. Please try again.",
            ephemeral=True
        )

@client.event
async def on_message(message):
    if message.author.bot:
        return
    
    if not message.guild:
        return
    
    guild_id = str(message.guild.id)
    
    # Check if bot is enabled in this server
    if not is_bot_enabled_in_server(guild_id):
        return
    
    # Check if message is in the configured channel
    configured_channel_id = server_config[guild_id]["channel_id"]
    if message.channel.id != configured_channel_id:
        # Allow if it's a translation thread from the configured channel
        if isinstance(message.channel, discord.Thread):
            if message.channel.parent_id != configured_channel_id:
                return
        else:
            return
    
    if isinstance(message.channel, discord.Thread) and message.channel.name.startswith("Translations -"):
        return
    
    if not message.content:
        return
    
    languages_to_translate = set()
    for user_id, lang in user_preferences.items():
        if user_id != str(message.author.id):
            languages_to_translate.add(lang)
    
    if not languages_to_translate:
        return
    
    translations = {}
    for target_lang in languages_to_translate:
        translated = translate_text(message.content, target_lang)
        if translated and translated.lower() != message.content.lower():
            translations[target_lang] = translated
    
    if translations:
        try:
            if isinstance(message.channel, discord.Thread):
                target_channel = message.channel
            else:
                thread_name = f"Translations - {message.author.display_name}"
                target_channel = await message.create_thread(name=thread_name, auto_archive_duration=60)
            
            for lang, translated_text in translations.items():
                language_name = SUPPORTED_LANGUAGES.get(lang, lang)
                embed = discord.Embed(
                    description=translated_text,
                    color=discord.Color.green()
                )
                embed.set_author(name=f"{language_name} Translation", icon_url=message.author.avatar.url if message.author.avatar else None)
                await target_channel.send(embed=embed)
        except Exception as e:
            print(f"Error posting translation: {e}")

def main():
    discord_token = os.environ.get("DISCORD_BOT_TOKEN")
    if not discord_token:
        print("Error: DISCORD_BOT_TOKEN not found in environment variables")
        return
    
    client.run(discord_token)

if __name__ == "__main__":
    main()