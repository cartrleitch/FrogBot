import discord
import os
import atexit
import asyncio
from discord import app_commands
from dotenv import load_dotenv
import random
from rand_date import random_datetime
import requests
import logging
from logging.handlers import RotatingFileHandler


def main():
    # Variables and setup
    # sets up logging to both file and console with rotation
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - [%(levelname)s] - %(message)s',
                        handlers=[RotatingFileHandler('bot.log', maxBytes=5*1024*1024, backupCount=2)])
    log = logging.getLogger('discord')
    log.setLevel(logging.INFO)

    # defines intents
    intents = discord.Intents.default()

    # allows message content to be accessed and manipulated
    intents.message_content = True
    intents.voice_states = True

    # global check variables
    global val
    val = False
    global check
    check = False

    # allows token to be stored in ENV file securely
    load_dotenv()
    TOKEN = os.getenv('DISCORD_TOKEN')
    ESV_API_TOKEN = os.getenv('ENV_API_TOKEN')

    # defines client intents and commands
    client = discord.Client(intents=intents, command_prefix='!')

    # makes tree for commands
    tree = app_commands.CommandTree(client, fallback_to_global=True)

    # Functions for commands and events
    def begin():
        """sets val true, starting frog reactions"""
        global val
        val = True
        log.info('Start')

    def fin():
        """sets val false, starting frog reactions"""
        global val
        val = False
        log.info('Stop')

    def exit_handler():
        """saves archive when program exits"""
        try:
            log.info('Exiting . . .')
            if check:
                log.info('Saving file')
                global outfile
                outfile.close()
        except Exception as err:
            log.error(f'Error during exit: {err}')

    def adaptor(verse):
        books = {'Genesis': 'Ge', 'Exodus': 'Exo', 'Leviticus': 'Lev', 'Numbers': 'Num', 'Deuteronomy': 'Deu', 'Joshua': 'Josh',
                 'Judges': 'Jdgs', 'Ruth': 'Ruth', '1 Samuel': '1Sm', '2 Samuel': '2Sm', '1 Kings': '1Ki', '2 Kings': '2Ki',
                 '1 Chronicles': '1Chr', '2 Chronicles': '2Chr', 'Ezra': 'Ezra', 'Nehemiah': 'Neh', 'Esther': 'Est', 'Job': 'Job',
                 'Psalms': 'Psa', 'Proverbs': 'Prv', 'Ecclesiastes': 'Eccl', 'Song of Solomon': 'SSo', 'Isaiah': 'Isa', 'Jeremiah': 'Jer',
                 'Lamentations': 'Lam', 'Ezekial': 'Eze', 'Daniel': 'Dan', 'Hosea': 'Hos', 'Joel': 'Joel', 'Amos': 'Amos', 'Obadiah': 'Obad',
                 'Jonah': 'Jonah', 'Micah': 'Mic', 'Nahum': 'Nahum', 'Habakkuk': 'Hab', 'Zephaniah': 'Zep', 'Haggai': 'Hag', 'Zechariah': 'Zec',
                 'Malachi': 'Mal', 'Matthew': 'Mat', 'Mark': 'Mar', 'Luke': 'Luke', 'John': 'John', 'Acts': 'Acts', 'Romans': 'Rom',
                 '1 Corinthians': '1Cor', '2 Corinthians': '2Cor', 'Galatians': 'Gal', 'Ephesians': 'Eph', 'Philippians': 'Phi', 'Colossians': 'Col',
                 '1 Thessalonians': '1Th', '2 Thessalonians': '2Th', '1 Timothy': '1Tim', '2 Timothy': '2Tim', 'Titus': 'Titus', 'Philemon': 'Phmn',
                 'Hebrews': 'Heb', 'James': 'Jas', '1 Peter': '1Pet', '2 Peter': '2Pet', '1 John': '1Jn', '2 John': '2Jn', '3 John': '3Jn', 'Jude': 'Jude',
                 'Revelation': 'Rev'}
        try:
            verse = verse.lower().replace(" ", "")

            if not verse[0].isdigit():
                verse = verse[0].upper() + verse[1:]
            elif verse[0].isdigit():
                verse = verse[0] + verse[1].upper() + verse[2:]

            for char in range(len(verse)):
                if verse[char].isdigit():
                    if char == 0:
                        verse = verse[char] + ' ' + verse[char+1:]
                    elif char > 0 and not verse[char-1].isdigit() and not verse[char-1] == ':' and not verse[char-1] == '-':
                        verse = verse[:char] + ' ' + verse[char:]
            verse_split = verse.split()

            if len(verse_split) > 1:
                if verse_split[0].isdigit():
                    book = f'{verse_split[0]} {verse_split[1]}'
                    ch_vr = verse_split[2]
                else:
                    book = verse_split[0]
                    ch_vr = verse_split[1]

                for key in books:
                    if key == book:
                        verse = books[key]
                        verse += ch_vr
                    else:
                        pass
            else:
                pass

            return verse
        except Exception as err:
            log.error(f'Error adapting verse: {err}')
            return verse

    def play_record(voice_client):
        """plays record output"""
        log.info("Attempting to play record")
        try:
            if voice_client.is_playing():
                voice_client.stop()

            def after_play(error):
                if error:
                    log.error(f"Playback error: {error}")

            audio = discord.FFmpegPCMAudio(
                source="hw:2,0",
                before_options="-f alsa -thread_queue_size 1024",
                options="-af aresample=async=1",
            )
            voice_client.play(audio, after=after_play)
            log.info('Playing record output')
        except Exception as err:
            log.error(f"Error playing record: {err}")

    def stop_record():
        """stops record output"""
        log.info('Stopped record output')

    async def get_randommsg(para, channel_name):
        """sends random message"""
        await para.response.defer()
        try:
            channel_id = discord.utils.get(
                para.guild.channels, name=channel_name).id
            selected_channel = client.get_channel(channel_id)
        except:
            selected_channel = para.channel

        async for message in selected_channel.history(limit=1, oldest_first=True):
            start_date = message.created_at
            break
        async for message in selected_channel.history(limit=1, oldest_first=False):
            end_date = message.created_at
            break
        rand_datetime = random_datetime(start_date, end_date)

        async for message in selected_channel.history(limit=25, oldest_first=True, around=rand_datetime):
            mes = "Error!"
            if message.author.bot:
                log.info(message.author)
            if not message.author.bot:
                try:
                    mes = f'{str(message.attachments)}:{str(message.created_at)}:{str(message.channel)}\n{str(message.author)}\n{str(message.content)}'
                except:
                    log.error('Error')

                log.info(f'{str(message.attachments)}:{str(message.created_at)}:{str(message.channel)}:'
                         f'{str(message.author)}:{str(message.content)}')
                break

        await para.edit_original_response(content=mes)

        log.info('Random message sent!')

    async def random_message_game(para, channel_name):
        """sends random message"""
        # choose from a few options of users (maybe buttons?)
        await para.response.defer()
        try:
            channel_id = discord.utils.get(
                para.guild.channels, name=channel_name).id
            selected_channel = client.get_channel(channel_id)
        except:
            selected_channel = para.channel

        async for message in selected_channel.history(limit=1, oldest_first=True):
            start_date = message.created_at
            break
        async for message in selected_channel.history(limit=1, oldest_first=False):
            end_date = message.created_at
            break
        rand_datetime = random_datetime(start_date, end_date)

        async for message in selected_channel.history(limit=25, oldest_first=True, around=rand_datetime):
            mes = "Error!"
            if message.author.bot:
                log.info(message.author)
            if not message.author.bot:
                try:
                    mes = f'Guess the author! Type their full discord name (not server nickname)!\n{str(message.attachments)}\n\"{str(message.content)}\"'
                    msg_author = message.author
                except:
                    log.error('Error')

                log.info(f'{str(message.attachments)}:{str(message.created_at)}:{str(message.channel)}:'
                         f'{str(message.author)}:{str(message.content)}')
                log.info('Random message sent!')
                break

        await para.edit_original_response(content=mes)

        def check(mess):
            return mess.author == para.user and mess.channel == para.channel

        guess = await para.client.wait_for('message', check=check)
        user_guess = str(guess.content).split("#")[0].lower()
        answer = str(msg_author).split("#")[0].lower()

        if user_guess == answer:
            log.info('Correct')
            await para.edit_original_response(content=f'{mes}\nYou guessed correctly! It was {str(msg_author).split("#")[0]}')
        else:
            log.info('Wrong')
            await para.edit_original_response(content=f'{mes}\nYou guessed wrong! It was {str(msg_author).split("#")[0]}')

    async def archive_all(para, file):
        """archives each message in a channel"""
        try:
            await para.response.send_message("Archiving all messages in channel . . .")

            async for message in para.channel.history(limit=None, oldest_first=True):
                try:
                    log.info(f'{str(message.attachments)}:{str(message.created_at)}:{str(message.channel)}:'
                             f'{str(message.author)}:{str(message.content)}')

                    file.write(f'|{str(message.attachments)}:{str(message.created_at)}:{str(message.channel)}:'
                               f'{str(message.author)}:{str(message.content)}|\n')

                except UnicodeEncodeError:
                    log.error('Unicode encoding error')
                except ValueError:
                    log.error('Error converting message to string')
                except:
                    log.error('Error')

            await para.edit_original_response(content='Done!')

            file.close()
            log.info('All messages archived and saved')
        except Exception as err:
            await para.edit_original_response(content='Error: Could not archive all messages.')
            log.error(err)

    # Events
    @client.event
    async def on_ready():
        """prints message when login and connection is successful (bot is up and running)"""
        await tree.sync(guild=None)
        log.info("Reddy")
        log.info("-------------")
    @client.event
    async def on_disconnect():
        """prints message when bot disconnects from Discord"""
        log.info("Disconnected")
    @client.event
    async def on_resumed():
        """prints message when bot resumes connection to Discord after a disconnect"""
        log.info("Resumed")
    @client.event
    async def on_error(event, *args, **kwargs):
        """logs error and event that caused it"""
        log.error(f"Error in event {event}: {args} {kwargs}")

    # Commands
    @tree.command(name="playrecord", guild=None)
    async def playrecord(interaction):
        """Plays record output"""
        if interaction.user.voice is None:
            await interaction.response.send_message("You are not connected to a voice channel.")
            return

        await interaction.response.defer(thinking=True)

        target_channel = interaction.user.voice.channel
        vc = interaction.guild.voice_client

        try:
            if vc and vc.is_connected():
                if vc.channel != target_channel:
                    await vc.move_to(target_channel)
            else:
                vc = await target_channel.connect(timeout=30.0, reconnect=False)
        except asyncio.TimeoutError:
            await interaction.edit_original_response(content="Voice connection timed out.")
            return
        except Exception as err:
            code = getattr(err, 'code', None)
            if code is not None:
                await interaction.edit_original_response(
                    content=f"Voice connect failed (close code {code}). This is usually a Discord voice session issue; restart the bot and retry."
                )
            else:
                await interaction.edit_original_response(content=f"Voice connect failed: {err}")
            return

        try:
            play_record(vc)
            await interaction.edit_original_response(content="Playing record output")
        except Exception as err:
            await interaction.edit_original_response(content=f"Connected, but audio failed: {err}")

    @tree.command(name="stoprecord", guild=None)
    async def stoprecord(interaction):
        """Stops record output"""
        vc = interaction.guild.voice_client

        try:
            if vc:
                vc.stop()
                await vc.disconnect()
                vc.cleanup()
            if not vc:
                await interaction.response.send_message("Not connected to a voice channel, you silly little guy.")
                return
        except Exception as err:
            await interaction.response.send_message(f"Error stopping record output: {err}")
        else:
            await interaction.response.send_message("Stopped record output")

    @tree.command(name="henlo", guild=None)
    async def henlo(interaction):
        """Responds with fren to command /henlo"""
        try:
            await interaction.response.send_message("fren")
        except Exception as err:
            await interaction.response.send_message('Error: Could not respond with fren.')
            log.error(err)

    @tree.command(name="fren", guild=None)
    async def fren(interaction):
        """Responds with henlo to command /fren"""
        try:
            await interaction.response.send_message("henlo")
        except Exception as err:
            await interaction.response.send_message('Error: Could not respond with henlo.')
            log.error(err)

    @tree.command(name="repost", guild=None)
    async def repost(interaction: discord.Interaction, mess: str):
        """Reposts posted message after /repost"""
        try:
            await interaction.response.send_message(mess)
        except Exception as err:
            await interaction.response.send_message('Error: Could not repost message.')
            log.error(err)

    @tree.command(name="frog", guild=None)
    async def frog(interaction):
        """Responds with :frog: to command /frog"""
        try:
            await interaction.response.send_message("🐸")
        except Exception as err:
            await interaction.response.send_message('Error: Could not respond with :frog:.')
            log.error(err)

    @tree.command(name="startfrog", guild=None)
    async def start(interaction):
        """Begins reacting to every message with :frog:"""
        try:
            await interaction.response.send_message("Going froggie mode 🐸")
            begin()
        except Exception as err:
            await interaction.response.send_message('Error: Could not start reacting to messages.')
            log.error(err)

    @tree.command(name="stopfrog", guild=None)
    async def stop(interaction):
        """Stops reacting to every message with :frog:"""
        try:
            await interaction.response.send_message("Going sleepy mode 😴")
            fin()
        except Exception as err:
            await interaction.response.send_message('Error: Could not stop reacting to messages.')
            log.error(err)

    @tree.command(name="archivefrog", guild=None)
    async def readwrite(interaction):
        """Reads and write every message in channel to archive.txt"""
        try:
            await interaction.response.send_message("Archiving 🐸")
            global check
            check = True

            global outfile
            outfile = open('archive.txt', 'a', encoding='utf-8')
        except Exception as err:
            await interaction.response.send_message('Error: Could not start archiving.')
            log.error(err)

    @tree.command(name="noarchivefrog", guild=None)
    async def end(interaction):
        """Stops archiving messages"""
        try:
            await interaction.response.send_message("Not archiving 😔")
            global check
            check = False

            global outfile
            outfile.close()
        except Exception as err:
            await interaction.response.send_message('Error: Could not stop archiving.')
            log.error(err)

    @tree.command(name="allarchivefrog", guild=None)
    async def arc(interaction):
        """Archives all messages"""
        global outfile
        try:
            outfile = open('archive.txt', 'a', encoding='utf-8')

            await archive_all(interaction, outfile)
            outfile.close()
        except Exception as err:
            await interaction.response.send_message('Error: Could not archive all messages.')
            log.error(err)

    @tree.command(name="showarchive", guild=None)
    async def show_arc(interaction):
        """Sends message with archive file"""
        try:
            await interaction.response.defer()
            await interaction.edit_original_response(content=None, attachments=[discord.File('archive.txt')])
        except Exception as err:
            await interaction.response.send_message('Error: Could not show archive.')
            log.error(err)

    @tree.command(name="erasearchive", guild=None)
    async def erase_archive(interaction):
        """Erases contents of archive"""
        try:
            archive = open('archive.txt', 'w')
            archive.write('')
            archive.close()
            await interaction.response.send_message('Archive erased')
        except Exception as err:
            await interaction.response.send_message('Error: Could not erase archive.')
            log.error(err)

    @tree.command(name="help", guild=None)
    async def list_commands(interaction):
        """Displays list of commands"""
        await interaction.response.send_message("/henlo - responds 'fren'\n/fren - responds 'henlo'\n"
                                                "/frog - sends :frog:\n/startfrog - bots reacts to each messages with"
                                                " :frog:\n/stopfrog - bot stops reacting to each message\n"
                                                "/repost - sends the message you input\n/archivefrog - archives"
                                                " every message sent after this command\n/noarchivefrog - stops"
                                                " archiving every message sent\n/allarchivefrog - archives all"
                                                " messages in the channel\n/showarchive - sends archive text file\n"
                                                "/erasearchive - erases archive contents\n"
                                                "/verse - responds with inputted Bible verse or verses\n/randomverse - "
                                                "responds with a random Bible verse\n/randommessage - responds with random message from chat history")

    @tree.command(name="randommsg", guild=None)
    async def show_randommsg(interaction: discord.Interaction, channel_name: str):
        """Responds with random message from chat history"""
        await get_randommsg(interaction, channel_name)

    @tree.command(name="fungame", guild=None)
    async def randomsg_game(interaction: discord.Interaction, channel_name: str):
        """Random message game wow!"""
        await random_message_game(interaction, channel_name)

    @tree.command(name="verse", guild=None)
    async def verse(interaction: discord.Interaction, verse: str, version: str = "KJV"):
        """Responds with entered verse"""

        url = "https://api.esv.org/v3/passage/text/"

        params = {
            'q': verse,
            'indent-poetry': False,
            'include-headings': False,
            'include-footnotes': False,
            'include-verse-numbers': True,
            'include-short-copyright': False,
            'include-passage-references': True
        }

        headers = {
            'Authorization': f'Token {ESV_API_TOKEN}'
        }

        try:
            await interaction.response.send_message('Searching. . .')
            version = version.upper()

            if version == "ESV":
                response = requests.get(url, params=params, headers=headers)
                response = response.json()
                output = response['passages']

                if output != [] and len(output[0]) < 2000:
                    await interaction.edit_original_response(content=output[0])

                elif output != [] and len(output[0]) > 2000:
                    await interaction.edit_original_response(content='Cannot send message, too long')
                else:
                    await interaction.edit_original_response(content='Verse not found (maybe you typed it wrong)')

            elif version == "KJV":
                bible = open('holybible.txt', 'r')

                found = False
                verse = adaptor(verse)
                verse = verse.replace(" ", "")
                verse = verse.lower()
                verses_split = verse.split('-')
                output = f''

                if '-' in verse:

                    for line in bible:
                        line_list = line.split()
                        location = line_list[0]
                        location_split = location.split(':')
                        verse = int(verses_split[1])
                        current_verse = int(location_split[1])
                        search_verse = verses_split[0].split(':')

                        if search_verse[0].lower() == location_split[0].lower() and int(search_verse[1]) <= current_verse \
                                <= verse:

                            if output == '':
                                output += line

                            elif output != '' and verse == current_verse:
                                output += location_split[1] + \
                                    line.lstrip(location)
                                break

                            else:
                                output += location_split[1] + \
                                    line.lstrip(location)

                            found = True

                    if found and len(output) < 2000:
                        await interaction.edit_original_response(content=output)

                    elif len(output) > 2000:
                        await interaction.edit_original_response(content='Cannot send message, too long')
                    else:
                        await interaction.edit_original_response(content='Verse not found (maybe you typed it wrong)')

                else:

                    for line in bible:
                        line_list = line.split()
                        location = line_list[0].lower()
                        if location == verse:
                            await interaction.edit_original_response(content=line)
                            found = True
                            break

                    if not found:
                        await interaction.edit_original_response(content='Verse not found (maybe you typed it wrong)')

                bible.close()

        except TypeError as err:
            await interaction.edit_original_response(content='Error: Maybe you typed something wrong.')
            log.error(err)

        except IndexError as err:
            await interaction.edit_original_response(content='Error: Maybe you typed something wrong.')
            log.error(err)

        except:
            await interaction.edit_original_response(content='Error: Maybe you typed something wrong.')

    @tree.command(name="randomverse", guild=None)
    async def random_verse(interaction):
        """Responds with a random verse"""
        try:
            bible = open('holybible.txt', 'r')
            ran_verse = random.randint(0, 31103)
            bible_list = bible.readlines()

            await interaction.response.send_message(bible_list[ran_verse])
        except Exception as err:
            await interaction.edit_original_response(content='Error: Maybe you typed something wrong.')
            log.error(err)

        bible.close()

    @client.event
    async def on_message(message):
        """for each message, if val add reaction frog if check, archive message"""
        if val:
            await message.add_reaction('🐸')

        if check:
            try:
                log.info('archiving...')

                log.info(f'{str(message.attachments)}:{str(message.created_at)}:{str(message.channel)}:'
                         f'{str(message.author)}:{str(message.content)}')

                outfile.write(f'|{str(message.attachments)}:{str(message.created_at)}:{str(message.channel)}:'
                              f'{str(message.author)}:{str(message.content)}|\n')

                await message.add_reaction('📚')

            except UnicodeEncodeError as err:
                log.error(err)
                log.error('Error writing emoji')
            except ValueError:
                log.error('Error converting message to string')
            except:
                log.error('Error')

    # run at program exit
    atexit.register(exit_handler)

    try:
        client.run(TOKEN)
    except Exception as err:
        log.error(f'Error running client: {err}')
        raise


if __name__ == '__main__':
    main()
