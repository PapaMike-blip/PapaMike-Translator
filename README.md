\# Discord Translation Bot



A Discord bot that automatically translates messages to users' preferred languages.



\## Features

\- Admin-configured channel-specific translation

\- 12 supported languages

\- Auto-translation in threads

\- Right-click context menu translation

\- User language preferences saved



\## Setup Instructions



\### 1. Create Discord Bot

1\. Go to https://discord.com/developers/applications

2\. Create New Application

3\. Go to "Bot" tab → Reset Token (save it!)

4\. Enable these Privileged Gateway Intents:

&nbsp;  - ✅ Message Content Intent

&nbsp;  - ✅ Server Members Intent



\### 2. Deploy to Render

1\. Upload files to GitHub

2\. Sign up at https://render.com

3\. Create New Web Service

4\. Connect your GitHub repo

5\. Settings:

&nbsp;  - Build Command: `pip install -r requirements.txt`

&nbsp;  - Start Command: `python main.py`

6\. Add Environment Variable:

&nbsp;  - Key: `DISCORD\_BOT\_TOKEN`

&nbsp;  - Value: (your bot token)

7\. Add Persistent Disk:

&nbsp;  - Mount Path: `/opt/render/project/src`



\### 3. Invite Bot to Server

1\. Go to Discord Developer Portal → OAuth2 → URL Generator

2\. Select: `bot` and `applications.commands`

3\. Bot Permissions:

&nbsp;  - Send Messages

&nbsp;  - Create Public Threads

&nbsp;  - Send Messages in Threads

&nbsp;  - Use Slash Commands

&nbsp;  - Read Message History

&nbsp;  - Manage Messages

4\. Copy URL and invite to your server



\### 4. Configure in Discord

\- Admin: `/setup #channel-name` - Set up bot in specific channel

\- Users: `/setlanguage` - Choose their language

\- Anyone: `/status` - Check bot configuration



\## Commands

\- `/setup` - \[Admin] Configure bot in a channel

\- `/disable` - \[Admin] Disable bot in server

\- `/status` - Check bot configuration

\- `/setlanguage` - Set your language preference

\- Right-click message → "Translate to My Language"



\## Supported Languages

English, Spanish, French, German, Chinese, Japanese, Korean, Portuguese, Russian, Arabic, Hindi, Italian

