## FrogBot
Discord bot that can do some fun and random things.

## Commands
| Commands | Description |
| -- | -- |
| General |
| /help | Displays a list of all commands and their descriptions |
| Archiving |
| /allarchivefrog | Archives all messages in the current channel and stores them in archive.txt |
| /archivefrog | Begins archiving all messages in the current channel and stores them in archive.txt |
| /noarchivefrog | Stops archiving all messages in the current channel |
| /erasearchive | Erases archive.txt |
| Record player |
| /startrecord | Bot joins the user's voice channel and begins playing audio from record player connected to host computer |
| /stoprecord | Stops playing audio from connected record player |
| Bible |
| /verse *verse(s)* *version(ESV or KJV)* | Responds with desired Bible verse or verses from ESV or KJV (default is KJV) |
| /randomverse | Responds with a random Bible verse |
| Fun |
| /getrandommessage *channel_name*| Responds with a random message from the current channel or specific channel |
| /fungame *channel_name* | Starts random message game where the bot posts a random message from the chat and users must type the username of who they think sent it originally |
| /henlo | Bot responds "fren" |
| /fren | Bot responds "henlo" |
| /frog | Bot sends 🐸 |
| /startfrog | Bot starts reacting  to all messages with 🐸 |
| /stopfrog | Bot stops reacting  to all messages with 🐸 |
| /repost | Bot sends the message you input |

## Install and Setup

### 1. Clone repo
git clone https://github.com/cartrleitch/FrogBot.git

### 2. Setup environment variables
in .env file at root
| Variable | Description |
| -- | -- |
| TOKEN | Discord bot token |
| ESV_API_TOKEN | ESV API authorization token to use ESV API |

### 3. Run app
If on Windows:
./main.py

If on Linux:
./mainPi.py

## Notes
mainPI.py is for Linux only. The difference is that it has the playrecord and stoprecord commands fully implemented to play audio from a record player.
