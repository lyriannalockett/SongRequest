import subprocess
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from time import sleep
import keyboard
from datetime import datetime
import random
from SearchSong import SearchSong, SearchSongByText
import Visuals
import utils
import threading

global options, defaultPlaylistLink, channelLink
options = {}

channelName = ''
channelLink = ''
pauseSongKey = ''
skipSongKey = ''
volumeUpKey = ''
volumeDownKey = ''
defaultPlaylistLink = ''
braveBrowserPath = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"

songTimeLimit = 0
defaultSongVolume = 0

songQueue = []

global chatDriver, youtubeDriver, ytHelperDriver
global currentSong, isSongPaused, currentSongTime, lastSkip, isSkipping, isSongBroken
global songHistory, lastDisallowedSong, lastScrollPosition
chatDriver = ''
youtubeDriver = ''
ytHelperDriver = '' #used for getting the info for the song requested (title, duration, etc.) and searching for songs.
currentSong = ''
isSongPaused = False
currentSongTime = 0
isSkipping = False # to not skip multiple times if the button is spammed
lastSkip = [] #saved as [nameOfSkipper, timeOfLastSkip]
isSongBroken = False
songHistory = []
lastDisallowedSong = '' #saves the last song that was not allowed, in case the mods will allow it.
lastScrollPosition = 0

global chatTextBox, chatEnterButton
chatTextBox = ''
chatEnterButton = ''

global defaultPlaylist

#badge ids to know if they can perform comands
badges = {
    'broadcaster': '5527c58c-fb7d-422d-b71b-f309dcb85cc1',
    'moderator': '3267646d-33f0-4b17-b3df-f923a41db1d0',
    'vip': 'b817aba4-fad8-49e2-b88a-7cc744dfa6ec'
}

class Song:
    url = ''
    title = ''
    username = ''
    duration = 0

    def __init__(self, url='', title='', username='', duration=0):
        '''url, title, username, duration'''
        self.url = url
        self.title = title
        self.username = username
        self.duration = duration

    def PrintInfo(self):
        print('url:', self.url)
        print('title:', self.title)
        print('username:', self.username)
        print('duration:', self.duration)

    def GetReadableDuration(self):
        return utils.ConvertTimeToPretty(self.duration, True)

    def GetVideoID(self):
        return self.url.split('?v=')[1]

class DefaultPlaylist:
    songs = []
    username = 'Default Playlist'
    currentIndex = 0 # the index of the song that played last/is currently playing from the default playlist.
    isPlaying=False

    def __init__(self, songs=''):
        '''url, title, duration'''
        self.songs = songs

    def GetCurrentSong(self):
        return self.songs[self.currentIndex]

    def GoToNextSong(self):
        self.currentIndex += 1

        #if playlist has ended, reshuffle and start again
        if self.currentIndex >= len(self.songs):
            self.currentIndex = 0
            random.shuffle(self.songs)

        return self.GetCurrentSong()

    def InspectNextSong(self, indexSkip=1):
        index = self.currentIndex + indexSkip
        if index >= len(self.songs):
            index = 0

        return self.songs[index]

    def InspectNextSongs(self, amount=5):
        '''Returns the URLs of the next songs'''
        nextSongList = []
        for i in range(self.currentIndex+1, self.currentIndex+amount+2):
            i = i % len(self.songs) #loops back to the beginning if it is near the end
            nextSongList.append(self.songs[i])
        return nextSongList

    def InspectNextSongsInfo(self, amount=5):
        '''Returns the titles AND the urls of the next songs'''
        urls = self.InspectNextSongs(amount)
        
        newSongList = []
        durations = []
        for song in urls:
            title, duration = SearchSong(song)
            newSongList.append(title)            
            durations.append(duration)
            # print(f'inspect:{title}\n{utils.ConvertTimeToPretty(duration)}')

        return newSongList, urls, durations

def StartDriver():
    global chatDriver, youtubeDriver, ytHelperDriver, chatTab
    #open a brave browser window
    args = [
        braveBrowserPath,
        r"--user-data-dir=C:\selenium\twitchChat-profile",
        r"--remote-debugging-port=9222",
        r"--disable-background-timer-throttling",
        r"--disable-backgrounding-occluded-windows",
        r"--disable-renderer-backgrounding"
    ]
    if not options['showChatWindow']:
        args.append("--headless=new")
    subprocess.Popen(args)

    subprocess.Popen([
        braveBrowserPath,
        r"--user-data-dir=C:\selenium\youtube-profile",
        r"--remote-debugging-port=9223"
    ])
    # subprocess.Popen([
    #     braveBrowserPath,
    #     r"--user-data-dir=C:\selenium\youtubeHelper-profile",
    #     r"--remote-debugging-port=9224"
    # ])
    sleep(1)

    #connect brave to selenium
    chatOptions = Options()
    chatOptions.binary_location = braveBrowserPath
    chatOptions.debugger_address = "127.0.0.1:9222"

    chatDriver = webdriver.Chrome(options=chatOptions)
    
    YtOptions = Options()
    YtOptions.binary_location = braveBrowserPath
    YtOptions.debugger_address = "127.0.0.1:9223"

    youtubeDriver = webdriver.Chrome(options=YtOptions)
    
    # YtHelperOptions = Options()
    # YtHelperOptions.binary_location = braveBrowserPath
    # YtHelperOptions.add_argument('--mute-audio')
    # YtHelperOptions.debugger_address = "127.0.0.1:9224"

    # ytHelperDriver = webdriver.Chrome(options=YtHelperOptions)

    #open chat tab
    chatDriver.get(channelLink)

    #open youtube tab    
    youtubeDriver.get(defaultPlaylistLink)
    GetDefaultPlaylistSongs()

    #open youtube helper tab
    # ytHelperDriver.get('https://www.youtube.com')
    
    # Play()
    # songTab = youtubeDriver.current_window_handle

def GetOptions():
    global defaultPlaylistLink, channelLink

    with open('options.txt', 'r') as optionsTxt:
        lines = optionsTxt.readlines()

        for line in lines:
            line = line.strip()
            line = line.replace(' ', '')
            if '=' in line:
                comm, key = line.split('=', 1)
                options[comm] = key
        
        defaultPlaylistLink = CleanPlaylistLink(options['defaultPlaylist'])
        channelLink = f'https://www.twitch.tv/popout/{options["channelName"]}/chat?popout='

        #bools
        for key, option in options.items():
            if option.strip().lower() == 'true':
                options[key] = True            
            if option.strip().lower() == 'false':
                options[key] = False            

        #song time limit        
        options['songTimeLimit'] = utils.TimeToSeconds(options['songTimeLimit'])

        options['skipCooldown'] = int(options['skipCooldown'])
        options['volumeIncrement'] = int(options['volumeIncrement'])
        options['songHistoryLimit'] = int(options['songHistoryLimit'])

        print('Got options')

def DebugPrint(txt):
    if options['debugPrints']:
        print(txt)

#region chat

def ClearChat():
    '''Clears the whole chat locally so the code doesnt read past messages. Used while initiating so it doesnt run previous commands.'''
    chats = chatDriver.find_elements(By.CLASS_NAME, "chat-line__message")
    if len(chats) > 0:
        for chat in chats:
            chatDriver.execute_script("arguments[0].remove();", chat)

    DebugPrint('cleared chats')

def OldGetDefaultPlaylistSongs():
    global defaultPlaylist
    # songs = youtubeDriver.find_elements(By.CSS_SELECTOR, '.yt-simple-endpoint.style-scope.ytd-playlist-panel-video-renderer')
    sleep(0.5)
    youtubeDriver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END) # scroll to the end of the page
    sleep(1)
    youtubeDriver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END) # scroll to the end of the page
    
    WebDriverWait(youtubeDriver, 10).until(EC.presence_of_element_located((By.CLASS_NAME, "ytLockupMetadataViewModelTitle")))
    songs = youtubeDriver.find_elements(By.CLASS_NAME, 'ytLockupMetadataViewModelTitle')
    links = []

    #get playlist size
    WebDriverWait(youtubeDriver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".ytContentMetadataViewModelMetadataRow span")))
    elements = youtubeDriver.find_elements(By.CSS_SELECTOR, ".ytContentMetadataViewModelMetadataRow span")
    for e in elements:
        if 'deos' in e.text and len(e.text.split())<=2:
            playlistSize = int(e.text.split()[0])
            break
    DebugPrint(f"playlist size: {playlistSize}")

    currentIndex = 0 #to stop the songs from being added past the limit of the playlist (it was adding random recommended songs at the end)
    for s in songs:
        links.append(CleanYoutubeLink(s.get_attribute('href')))
        currentIndex +=1

        if currentIndex >= playlistSize:
            break

    if options['randomOrderDefaultPlaylist']:
        random.shuffle(links)

    print(f'found {len(links)} songs in default playlist')
    DebugPrint(f'default playlist links:{links}')

    defaultPlaylist = DefaultPlaylist(links)

def OldGetDefaultPlaylistSongsV2():
    global defaultPlaylist

    sleep(2)
    youtubeDriver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END) # scroll to the end of the page
    sleep(1)
    youtubeDriver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END) # scroll to the end of the page    

    songsBox = youtubeDriver.find_element(By.CLASS_NAME, 'ytItemSectionRendererHost')

    songsTag = songsBox.find_elements(By.TAG_NAME, 'a')
    links = []
    for song in songsTag:
        link = song.get_attribute('href')
        if 'watch?v=' in link:
            clean = link.split('&', 1)[0]
            if clean not in links:
                links.append(clean)

    DebugPrint(f"playlist size: {len(links)}")

    if options['randomOrderDefaultPlaylist']:
        random.shuffle(links)

    print(f'Found {len(links)} songs in default playlist')
    DebugPrint(f'default playlist links:{links}')

    defaultPlaylist = DefaultPlaylist(links)

def SaveDefaultPlaylistToFile(links):
    '''saves all the songs gotten this time, in case the code to get them stops working'''
    with open('LastPlaylistLinks.txt', 'w') as txt:
        newTxt = []
        for link in links:
            newTxt.append(f'{link}\n')
        txt.writelines(newTxt)

    DebugPrint('Saved playlist to txt file.')

def GetDefaultPlaylistSongs():
    global defaultPlaylist, defaultPlaylistLink

    try:
        sleep(2)
        youtubeDriver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END) # scroll to the end of the page
        sleep(1)
        youtubeDriver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END) # scroll to the end of the page    

        #get every link on the page (Necessary to avoid problems with UI changes)
        allLinks = youtubeDriver.find_elements(By.TAG_NAME, 'a')

        defaultPlaylistId = defaultPlaylistLink.split('list=',1)[1]
        DebugPrint(f'defaultPlaylistId = {defaultPlaylistId}')

        # songsTag = songsBox.find_elements(By.TAG_NAME, 'a')
        songLinks = []
        for song in allLinks:
            link = song.get_attribute('href')
            if link is not None:
                if defaultPlaylistId in link and 'watch?v=' in link:
                    clean = link.split('&', 1)[0]
                    if clean not in songLinks:
                        songLinks.append(clean)

        DebugPrint(f"playlist size: {len(songLinks)}")

        if options['randomOrderDefaultPlaylist']:
            random.shuffle(songLinks)

        print(f'Found {len(songLinks)} songs in default playlist')
        DebugPrint(f'default playlist links:{songLinks}')

        defaultPlaylist = DefaultPlaylist(songLinks)
        
        SaveDefaultPlaylistToFile(songLinks)
    except Exception as e:
        print(f'Error getting default playlist. Using last playlist saved.\n{e}\n')
        with open('LastPlaylistLinks.txt', 'r') as txt:
            songs = txt.read().split('\n')
            songs.pop(-1) #gets rid of empty value
            print(f'Got {len(songs)} default songs from backup: {songs}\n')
            defaultPlaylist = DefaultPlaylist(songs)

def CleanPlaylistLink(url):
    url = url.split('list=')[1]
    url = url.split('&')[0]
    return f'https://www.youtube.com/playlist?list={url}'

def CleanYoutubeLink(url):
    if 'v=' in url:
        url = url.split('v=',1)[1] #get everything after the v=
    url = url.split('&', 1)[0].replace(' ͏', '') #remove everything after the & and clear invisible unicode character
    url = url.split(' ')[0]
    
    #get video id
    if 'youtu.be' in url:
        url = url.split('?', 1)[0]#remove everything after the ?
        url = url.split('youtu.be/')[1]

    url = f'https://www.youtube.com/watch?v={url}'
        
    url = url.encode("ascii", "ignore").decode("ascii")
    return url

def GetChats():
    try:
        chats = chatDriver.find_elements(By.CLASS_NAME, "chat-line__message")
        # print(f'first try: {len(chats)}')

        if len(chats) == 0:
            chats = chatDriver.find_elements(By.CSS_SELECTOR,".chat-line--inline.chat-line__message")
            # print(f'second try: {len(chats)}')

        if len(chats) > 0:
            # print(f'chats: {chats}')

            for chat in chats:
                message = chat.get_attribute('aria-label')
                # print(f'got message {message}')
                username = ''

                if message != None:

                    # try:
                    DebugPrint('\n')
                    #get username and content of message
                    message = message.strip()
                    username, fullMessage = message.split(': ', 1)
                    commandArguments = 0
                    if ' ' in fullMessage:
                        messageCommand, commandArguments = fullMessage.split(' ', 1)
                    else:
                        messageCommand = fullMessage.strip()

                    username = username.split(' ')[-1]
                    DebugPrint(f'user: {username}, command: {messageCommand}, message: {commandArguments}')

                    #skips processing if it is not a command
                    if not messageCommand.startswith('!'):
                        DebugPrint(f'{message} - Not a command, skipping')
                        chatDriver.execute_script("""var element = arguments[0]; 
                        element.parentNode.removeChild(element);""", chat)
                        DebugPrint('deleted chat')
                        return

                    userBadges = GetUserBadges(chat)
                    
                    #if found message, delete from view so the program doesnt read it again.
                    DebugPrint('deleting chat')
                    chatDriver.execute_script("""var element = arguments[0]; 
                    element.parentNode.removeChild(element);""", chat)
                    DebugPrint('deleted chat')

                    if messageCommand.startswith(options['requestSongCommand']):
                        # song = messageCommand.split(' ', 1)[1]
                        song = commandArguments
                        print('----requesting song', song)
                                
                        AddSong(song, username)
                        PrintQueue()

                    elif messageCommand == options['chatSkipSongCommand']:
                        DebugPrint('----skip song')
                        if options['allowSongSkippingWithChat'] and canUserDoHigherCommand(userBadges):
                                print('Skipping song.')
                                CheckAndSkipSong(username)
                            # else:
                            #     SendChats(f'@{username}, you do not have permission to skip songs.')

                    elif messageCommand == options['chatGoBackSongCommand']:
                        DebugPrint('----going back song')
                        
                        if options['allowGoingBackSongWithChat'] and canUserDoHigherCommand(userBadges):
                            print('Going back to previous song.')
                            GoBackSong()

                    elif messageCommand == options['chatPauseSongCommand']:
                        DebugPrint('----pause song')
                        if options['allowSongPausingWithChat'] and canUserDoHigherCommand(userBadges):
                            print('Pausing song.')
                            Pause()

                    elif messageCommand == options['chatPlaySongCommand']:
                        DebugPrint('----play song')
                        if options['allowSongPlayingWithChat'] and canUserDoHigherCommand(userBadges):
                            print('Playing song.')
                            Play('Chat play song command')

                    elif messageCommand.startswith(options['chatVolumeUpCommand']):
                        print('----volume up')
                        if commandArguments:
                            increment = commandArguments
                        else:
                            increment = options['volumeIncrement']
                        if options['allowVolumeChangingWithChat'] and canUserDoHigherCommand(userBadges):
                            VolumeUp(int(increment))

                    elif messageCommand.startswith(options['chatVolumeDownCommand']):
                        print('----volume down')
                        if commandArguments:
                            increment = commandArguments
                        else:
                            increment = options['volumeIncrement']
                        if options['allowVolumeChangingWithChat'] and canUserDoHigherCommand(userBadges):
                            VolumeDown(int(increment))

                    elif messageCommand.startswith(options['cancelSongCommand']):
                        print('----cancel song')
                        # # url = messageCommand.split(' ', 1)
                        # #if no song is specified
                        # if len(url) == 1:
                        #     url = ''
                        # else: #if song is specified
                        #     url = url[1]

                        # #if song is specified
                        # if not commandArguments:
                        #     commandArguments = ''
                        CancelSong(username, commandArguments)

                    elif messageCommand.startswith('!queue'):
                        print('----song queue')
                        if options['allowModsToPrintQueue'] and canUserDoHigherCommand(userBadges):
                            SendQueue()

                    elif messageCommand.startswith(options['getCurrentSongName']):
                        print('----song name')
                        SendChats(f'Currently playing: {currentSong.title}')

                    elif messageCommand.startswith(options['prioritizeSong']):
                        print('----prioritize song')
                        # song = messageCommand.split(' ', 1)[1]
                        if options['allowSongPrioritizingWithChat'] and canUserDoHigherCommand(userBadges):
                            PrioritizeSong(commandArguments, username)
                    elif options['modsCanAllowBlockedSongs'] and messageCommand.startswith(options['allowSong']):
                        if canUserDoHigherCommand(userBadges):
                            AllowSong(username)
                    else:
                        print('Not a command or command unidentified.')

                    # print('got to the end of the comment analysis.')

                    # except Exception as e:
                    #     print(e)
                    #     # SendChats(f'@{username}, there was an error with your command. Check for typos or if the song link was correct.')
                    #     print(f'@{username}, there was an error with your command. Check for typos or if the song link was correct.')
                    #     chatDriver.execute_script("arguments[0].remove();", chat)
                    #     print('did not get to the end of the analysis.')
                    break
    except Exception as e:
        print(e)

def GetUserBadges(chat):
    ''' takes the variable with chat-inline__message as input '''
    userBadges = chat.find_elements(By.CSS_SELECTOR, '[data-a-target="chat-badge"] img')
    DebugPrint(f'found {len(userBadges)} badges')

    currentUserBadges = {
        'broadcaster': False,
        'moderator': False,
        'vip': False
    }

    if len(userBadges) > 0:
        for b in userBadges:
            b = b.get_attribute('src')
            DebugPrint(b)
            if badges['broadcaster'] in b:
                DebugPrint('is broadcaster')
                currentUserBadges['broadcaster'] = True

            if badges['moderator'] in b:
                DebugPrint('is moderator')
                DebugPrint('can use command')
                currentUserBadges['moderator'] = True

            if badges['vip'] in b:
                DebugPrint('is vip')
                DebugPrint('can use command')
                currentUserBadges['vip'] = True

    return currentUserBadges

def canUserDoHigherCommand(currentUserBadges):
    ''' takes the variable with chat-inline__message as input '''
    # userBadges = chat.find_elements(By.CSS_SELECTOR, '[data-a-target="chat-badge"] img')
    # print(f'found {len(userBadges)} badges')

    if currentUserBadges['broadcaster']:
        return True

    if currentUserBadges['moderator']:
        if options['canModeratorsUseAdminCommands']:
            return True
        else:
            return False

    if currentUserBadges['vip']:
        if options['canVIPsUseAdminComands']:
            return True
        else:
            return False

    return False

    # if len(currentUserBadges) > 0:
    #     for key, hasBadge in currentUserBadges.items():
    #         if currentUserBadges[key]:
    #             print('is broadcaster')
    #             return True

    #         if badges['moderator'] in b:
    #             print('is moderator')
    #             if options['canModeratorsUseCommands']:
    #                 print('can use command')
    #                 return True
    #             else:
    #                 print('cannot use command')
    #                 return False

    #         if badges['vip'] in b:
    #             print('is vip')
    #             if options['canVIPsUseComands']:
    #                 print('can use command')
    #                 return True
    #             else:
    #                 print('cannot use command')
    #                 return False

    # return False

def SendChats(chatText):
    global chatTextBox, chatEnterButton
    if options['sendSongFeedbackInChat']:
        if chatTextBox == '':
            chatTextBox = chatDriver.find_element(By.CSS_SELECTOR, '[data-a-target="chat-input"]')

        DebugPrint(f'sent chat: {chatText}')
        chatTextBox.send_keys(chatText)
        sleep(0.2)
        chatTextBox.send_keys(Keys.ENTER)
        sleep(0.2)
        chatTextBox.send_keys(Keys.ENTER)

#endregion

#region music

def LogPlayedSong():
    '''logs all songs played for debugging purposes. Can be disabled in options.txt'''
    if options['logSongs']:
        with open('SongLogs.txt', 'a') as log:
            currentTime = datetime.today().strftime('%d/%m/%Y %H:%M:%S')
            log.write(f'{currentTime}, {currentSong.title}, {currentSong.username}\n')

def GetPlayingSongDuration(driver):
    dur = driver.find_element(By.CLASS_NAME, "ytp-time-duration").text
        
    durList = dur.split(':')
    DebugPrint(f'GetPlayingSongDuration durlist: {durList}')
    seconds = 0
    if len(durList) == 3: # hours
        seconds += int(durList[0]) * 120
        seconds += int(durList[1]) * 60
        seconds += int(durList[2])
    elif len(durList) == 2:
        seconds += int(durList[0]) * 60
        seconds += int(durList[1])
    else:
        return 0

    DebugPrint(f'GetPlayingSongDuration: {seconds}')
    return seconds

def HasMusicNotEnded():
    # try:
        global defaultPlaylistLink, currentSong, songQueue
        # currentOpenLink = youtubeDriver.current_url
        # print("comparing")
        # print(currentOpenLink.split("&")[0])
        # print(currentSong.split("&")[0])
        # print('false 1')
        #if current default playlist song changed
        # if currentOpenLink.split("&")[0] != currentSong.url.split("&")[0]:
        #     #if there is a song in queue, pause playlist playback and save where the playlist stopped
        #     if len(songQueue) > 0:
        #         Pause()
        #         defaultPlaylistLink = youtubeDriver.current_url
        #         return False
        #     else:
        #         title = youtubeDriver.title.removesuffix(' - YouTube')
        #         # duration = youtubeDriver.execute_script("""const video = document.querySelector('video');return video ? video.duration : null;""")
        #         duration = GetPlayingSongDuration(youtubeDriver)
        #         currentSong = Song(currentOpenLink, title, 'Default Playlist', duration)
        #         return True

        playing = youtubeDriver.execute_script("""const video = document.querySelector('video');

            return (
                window.location.pathname === '/watch' &&
                video &&
                !video.ended
            );
            """)

        # playing = youtubeDriver.execute_script("""const video = document.querySelector('video');

        #     return (
        #         window.location.pathname === '/watch' &&
        #         video &&
        #         !video.ended &&
        #         !video.paused                
        #     );
        #     """)

        DebugPrint(f'music ended: {not playing}')
        return playing
    # except Exception as e:
    #     print('error in HasMusicNotEnded()', e)
    #     return True

def IsMusicPaused():
    paused = youtubeDriver.execute_script("""const video = document.querySelector('video');
        return (
            window.location.pathname === '/watch' &&
            video &&
            video.paused                
        );
        """)
    DebugPrint(f'is music paused: {paused}')
    return paused

def IsVideoOpen():
    '''returns true or false depending on whether a video url is open (if it contains /watch)'''
    currentLink = youtubeDriver.execute_script("""const video = document.querySelector('video');
        return window.location.pathname;
        """)
    isVideoOpen = '/watch' in currentLink

    DebugPrint(f'isVideoOpen = {isVideoOpen}')
    return isVideoOpen

def PlayDefaultPlaylist():
    DebugPrint('playing default playlist')
    PlayPlaylist()
    defaultPlaylist.isPlaying = True

def AddCurrentSongToHistory():
    '''Append a Song to history. Must be Song class.'''
    global songHistory

    songHistory.append(currentSong)

    #removes oldest song if it goes over the limit
    if len(songHistory) > options['songHistoryLimit']:
        songHistory.pop(0)

def GoBackSong():
    global songQeueue, songHistory

    if len(songHistory) <= 0:
        print('There are no songs to go back to.')
        return
    
    #adds past song to queue
    songQueue.insert(0, songHistory[-1])
    
    #removes song from history
    songHistory.pop(-1)

    # adds current song back to queue
    songQueue.insert(1, currentSong)

    #skips current song
    SkipSong(announce=False, goingBack=True)

def NextSong(force = False, goingBack = False):
    global defaultPlaylist, skipCurrentSong, isSongPaused, isSongBroken, isSkipping
    # print(f'is music playing: {HasMusicNotEnded()}')
    DebugPrint(f'isSongPaused {isSongPaused}')

    if not force:
        #if is not in the youtube video playing page, return.
        if not IsVideoOpen():
            sleep(1)
            return
        #if it is currently skipping a song, return.
        if isSkipping:
            sleep(1)
            return

    #if song has ended, go to next song
    if not HasMusicNotEnded() or force or isSongBroken:
        #saves song that just finished to the history.
        if not isSongBroken and not goingBack:
            AddCurrentSongToHistory()

        isSongBroken = False

        #if there is a song in queue
        DebugPrint(f'len(songQueue) {len(songQueue)}')
        if len(songQueue) > 0:
            defaultPlaylist.isPlaying = False
            DebugPrint('playing next song from queue')
            song = songQueue[0]
            songQueue.pop(0)
            PlaySong(song)
            PrintQueue()
        else: #no song in queue, play default playlist
            PlayDefaultPlaylist()

        # if not isSongPaused:
        #     Play()
    #decides if it should play, if it is paused.
    else:
        # print('is playing')

        #is its paused, stay paused and dont skip.
        if isSongPaused:
            Pause()
            return

        #if it is not playing and not supposed to be paused, play
        else:
            isVideoPaused = youtubeDriver.execute_script("""const video = document.querySelector('video');
                return (
                    window.location.pathname === '/watch' &&
                    video &&
                    video.paused
                );
                """)
            DebugPrint(f'isVideoPaused = {isVideoPaused}')
            if isVideoPaused:
                Play('Next song')
                DebugPrint('Song is paused, playing from next song function')
                return

def PlaySong(song):
    global currentSong
    try:
        youtubeDriver.get(song.url)

        currentSong = song
        # player = youtubeDriver.find_element(By.ID, "movie_player")
        DebugPrint('PlaySong(): playing song')
        # sleep(1)
        Play('Play')

        LogPlayedSong()

        sleep(0.5)
    except Exception as e:
        print(f'Error in PlaySong() {e}')

    # #
    # youtubeDriver.execute_script("""
    # const button = document.querySelector('.ytp-playlist-loop-button');

    # if (button && button.getAttribute('aria-pressed') !== 'true') {
    #     button.click();
    # }
    # """)

def PlayPlaylist():
    '''Plays the next song from the default playlist.'''
    global defaultPlaylist
    defaultPlaylist.isPlaying = True

    # #if link includes a video
    # print(defaultPlaylistLink)
    # if 'watch?' in defaultPlaylistLink:
    #     PlaySong(Song(defaultPlaylistLink, 'defaultplaylist', 'default playlist'))
    # #if link doesnt include a video
    # else:
    url = defaultPlaylist.GoToNextSong()
    title, duration = SearchSong(url)
    PlaySong(Song(url, title, defaultPlaylist.username, duration))

    # firstVideo = youtubeDriver.find_element(By.CSS_SELECTOR, "style-scope.ytd-playlist-video-renderer")
    # firstVideo.click()

def Play(calledFrom = ''):
    global isSongPaused, youtubeDriver, isSongBroken

    DebugPrint(f'Play() was called from: {calledFrom}')

    for tries in range(0,10):
        try:
            #ensure play works despite long loading time
            if IsMusicPaused() or not HasMusicNotEnded():
                youtubeDriver.find_element(By.CSS_SELECTOR,".ytp-play-button").click()
                isSongPaused = False
                return
        except:
            print('Error in Play(): Couldnt unpause video')
            #if couldnt play video, skip it.
            if tries == 9:
                # errorCounter += 1
            # if errorCounter >= 1:
                print(f'Video failed to play. Skipping song: {currentSong.title}')

                #removes this song from the queue, because it does not get removed if Play() errors out.     
                # if len(songQueue) > 0:
                #     if songQueue[0].url == currentSong.url:
                #         songQueue.pop(0)
                isSongBroken = True
                return
                
        
        sleep(1)

def Pause():
    global isSongPaused, youtubeDriver
    try:
        if not IsMusicPaused():
            youtubeDriver.find_element(By.CSS_SELECTOR,".ytp-play-button").click()
            print('pause.')
            isSongPaused = True
    except Exception as e:
        print(f'Error in Pause(), could not pause song. {e}')

def TogglePauseSong():
    global isSongPaused, youtubeDriver

    isSongPaused = not isSongPaused

    print(f'TogglePauseSong(): isSongPaused = {isSongPaused}')
    sleep(0.7)

def UpdateQueueVisuals():
    DebugPrint('updating visuals')
    threading.Thread(target=Visuals.ChangeNextSongs, args=(youtubeDriver, songQueue, defaultPlaylist, currentSong)).start()

def CheckAndSkipSong(username):
    global lastSkip
    currentTime = datetime.now()

    if len(lastSkip) == 2:
        lastSkipperName = lastSkip[0]
        lastSkipTime = lastSkip[1]

        timeDifference = currentTime - lastSkipTime
        #cooldown is over
        if timeDifference.total_seconds() > options['skipCooldown']:
            SkipSong()
            lastSkip = [username, datetime.now()] #gets datetime again because the skipping takes time.
        #cooldown not over but same person skipped again
        elif username == lastSkipperName:
            SkipSong()
            lastSkip = [username, datetime.now()]
        else:
            print("Cannot skip song, currently on cooldown.")
    else: #first skip
        SkipSong()
        lastSkip = [username, datetime.now()]

def SkipSong(announce = True, goingBack=False):
    global isSkipping
    # #go to the last second of the video
    # youtubeDriver.execute_script("""
    # const video = document.querySelector('video');
    # video.currentTime = video.duration-1;
    # """)
    if announce:
        SendChats(f'Skipping song: {currentSong.title}')

    isSkipping = True
    try:
        NextSong(force=True, goingBack=goingBack)
    finally:
        isSkipping = False

def VolumeUp(increment=1):
    increment /= 100
    print('Increasing Volume.')
    youtubeDriver.execute_script("""
        video = document.querySelector('video');
        video.volume = Math.min(1, video.volume + arguments[0]);
    """, increment)

def VolumeDown(increment=1):
    increment /= 100
    print('Lowering Volume.')
    youtubeDriver.execute_script("""
        video = document.querySelector('video');
        video.volume = Math.max(0, video.volume - arguments[0]);
    """, increment)

def CheckVideoError():
    global currentSongTime
    error = youtubeDriver.execute_script("""
    const error = document.querySelector('.ytp-error');
    return error && error.offsetParent !== null;
    """)

    if error:
        #refresh tab and go back to where it was
        print('There was an error with youtube. Refreshing tab')
        youtubeDriver.refresh()
        sleep(2)
        youtubeDriver.execute_script("""
            const video = document.querySelector('video');

            video.currentTime = arguments[0];
            video.play();
            """, currentSongTime)
    else: #no error, save current video time in case refresing is necessary
        if currentSong:
            currentSongTime = youtubeDriver.execute_script("""
                const video = document.querySelector('video');
                return video ? video.currentTime : 0;
                """)

def CheckScroll():
    global lastScrollPosition
    hasScrolled, lastScrollPosition = utils.HasScrolled(youtubeDriver, lastScrollPosition)
    if hasScrolled:
        UpdateQueueVisuals()

def AddSong(song, username):
    global lastDisallowedSong
    title = ''
    duration = 0

    try:
        #get song
        if 'youtube.com' in song or 'youtu.be' in song:
            url = CleanYoutubeLink(song)
        else:
            url, title, duration = SearchSongByText(song)
            if url is False:
                SendChats(f'@{username}, could not find song.')
                return

        #doesnt add if already in queue
        for q in songQueue:
            DebugPrint(f'----comparing----- \n|{url}| and \n|{q.url}|\n---------')
            if url == q.url:
                SendChats(f'@{username}, {q.title} not added. Song already in queue.')
                return
        
        #old
        # #opens the link in a new tab to grab title and duration
        # if not 'blank' in youtubeDriver.title:
        #     youtubeDriver.switch_to.new_window('tab') #open new tab
        # # try:
        # youtubeDriver.get(url) #open song link

        # opens the link to grab title and duration
        # ytHelperDriver.get(url)

        #get title
        # title = WebDriverWait(youtubeDriver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, "yt-formatted-string.style-scope.ytd-watch-metadata"))).text
        # for tries in range(0,20):
        #     title = ytHelperDriver.title.removesuffix(" - YouTube")
        #     if not 'youtube.com' in title:
        #         break
        #     sleep(0.3)
        # print(f'title: {title}')

        # #get duration
        # duration = GetPlayingSongDuration(ytHelperDriver)
        if not title or not duration:
            title, duration = SearchSong(url, username)

        #doesnt add if song is too long
        if not utils.ValidateVideo(duration, options):
            SendChats(f'@{username}, this song is too long to be added. The limit is {utils.ConvertTimeToPretty(options["songTimeLimit"])}')
            lastDisallowedSong = Song(url, title, username, duration)
        else:
            queueTime = GetQueueTime()
            DebugPrint(f'duration: {duration}')        
            DebugPrint(f'name: {username}')        
            DebugPrint(f'url: {url}')
            
            # youtubeDriver.close()
            # youtubeDriver.switch_to.window(songTab)

            newSong = Song(url, title, username, duration)
            songQueue.append(newSong)
            
            SendChats(f'@{username}, added {title} to song queue, in position #{len(songQueue)}. Playing in ~{queueTime}.')
            
            DebugPrint(f'Added {title} to song queue')

            # ytHelperDriver.get('https://www.youtube.com')
            # except Exception as e:        
            #     print(e)
            #     if youtubeDriver.current_window_handle == newTab:
            #         youtubeDriver.close()
            #         youtubeDriver.switch_to.window(songTab)
            #     SendChats(f'@{username} failed to add your song')
    except Exception as e:
        print(f'Error in AddSong(): {e}')
        SendChats(f'@{username}, there was an error adding the song. Try requesting with the link if you used search.')

    UpdateQueueVisuals()

def FindSongInQueue(song, username=''):
    '''Finds the song by name or url in the queue. If username != "", it considers the username matching NECESSARY for the song to be found. Returns the index of the song in the queue.'''
    global songQueue

    if song != '':
        #if youtube link
        if 'youtu.be' in song or 'youtube.com' in song:
            song = CleanYoutubeLink(song)

            for i, queuedSong in enumerate(songQueue):
                DebugPrint(f'comparing \n|{queuedSong.username}| and \n|{queuedSong.username}|')
                DebugPrint(f'comparing \n|{queuedSong.url}| and \n|{song}|')

                if username != '':
                    if queuedSong.username != username:
                        DebugPrint('wrong username')
                        continue

                if queuedSong.url == song:
                    DebugPrint(f'found song at index{i}')
                    return i
        #if text search
        else:
            song = song.split(' ')
            for i, queuedSong in enumerate(songQueue):
                DebugPrint(f'comparing \n|{queuedSong.username}| and \n|{queuedSong.username}|')
                DebugPrint(f'comparing \n|{queuedSong.title}| and \n|{song}|')

                if username != '':
                    if queuedSong.username != username:
                        DebugPrint('wrong username')
                        continue

                #if it does not find all the words fron the request in the title, does not cancel
                found = True
                for word in song:
                    DebugPrint(f'comparing word |{word.lower()}| and |{queuedSong.title.lower()}|')
                    if not word.lower() in queuedSong.title.lower():
                        found = False
                        DebugPrint(f'words did not match, {word.lower()} {queuedSong.title.lower()}')
                        continue
                if found:
                    DebugPrint(f'found song at index {i}')
                    return i
    DebugPrint(f'Could not find song in queue {song}')
    return False

def CancelSong(username, song = 0):
    DebugPrint(f'trying to cancel song by |{username}|: |{song}|')

    #if a song url is provided, remove that song
    # if song != '':
    #     #if youtube link
    #     if 'youtu.be' in song or 'youtube.com' in song:
    #         song = CleanYoutubeLink(song)

    #         for i, queuedSong in enumerate(songQueue):
    #             print(f'comparing \n|{queuedSong.username}| and \n|{queuedSong.username}|')
    #             print(f'comparing \n|{queuedSong.url}| and \n|{song}|')
    #             if queuedSong.username == username and queuedSong.url == song:
    #                 songQueue.pop(i)
    #                 SendChats(f'@{username}, cancelled song from being played: {queuedSong.title}')
    #                 Visuals.ChangeNextSongs(youtubeDriver, songQueue, defaultPlaylist)
    #                 return
    #     #if text search
    #     else:
    #         song = song.split(' ')
    #         for i, queuedSong in enumerate(songQueue):
    #             print(f'comparing \n|{queuedSong.username}| and \n|{queuedSong.username}|')
    #             print(f'comparing \n|{queuedSong.title}| and \n|{song}|')

    #             if queuedSong.username == username:
    #                 print('same person')
    #                 #if it does not find all the words fron the request in the title, does not cancel
    #                 cancel = True
    #                 for word in song:
    #                     print(f'comparing word |{word.lower()}| and |{queuedSong.title.lower()}|')
    #                     if not word.lower() in queuedSong.title.lower():
    #                         cancel = False
    #                         continue
    #                 if cancel:
    #                     songQueue.pop(i)
    #                     SendChats(f'@{username}, cancelled song from being played: {queuedSong.title}')
    #                     Visuals.ChangeNextSongs(youtubeDriver, songQueue, defaultPlaylist)
    #                     return
    if song:
        songIndex = FindSongInQueue(song, username)

        if songIndex is not False:
            songName = songQueue[songIndex].title
            songQueue.pop(songIndex)
            SendChats(f'@{username}, cancelled song from being played: {songName}')
            UpdateQueueVisuals()
            return

    #if no url is provided, cancel the last song the person requested
    else:
        index = len(songQueue) - 1
        while index >= 0:
            DebugPrint(f'cancelling song index: {index}')
            DebugPrint(f'searching song to cancel: {songQueue[index].username} asked by {username}')
            if songQueue[index].username == username:
                DebugPrint(f'trying to pop index {index} in {songQueue} that has {len(songQueue)} songs')
                songName = songQueue[index].title
                songQueue.pop(index)
                SendChats(f'@{username}, cancelled the song from being played: {songName}')
                UpdateQueueVisuals()
                return

            index -= 1

    SendChats(f'@{username}, failed to cancel song.')

def PrioritizeSong(song, username):
    global songQueue

    songIndex = FindSongInQueue(song)
    DebugPrint(f'song index: {songIndex}')
    if songIndex is not False:
        newQueue = [songQueue[songIndex]]
        songName = newQueue[0].title
        songQueue.pop(songIndex)
        newQueue += songQueue
        songQueue = newQueue
        
        SendChats(f'@{username}, song {songName} has been moved to the top of the queue.')
        UpdateQueueVisuals()
    else:
        SendChats(f'@{username}, could not find song.')

def AllowSong(username):
    songQueue.append(lastDisallowedSong)
    SendChats(f'@{lastDisallowedSong.username}, {username} has allowed the song {lastDisallowedSong.title} and it has been added to the queue.')
    UpdateQueueVisuals()

def PrintQueue():
    print('\n\nQueue:')
    if len(songQueue) == 0:
        print('There are no songs in queue.')
        return

    try:
        songs = ''
        for index, song in enumerate(songQueue):
            songs += f'{index+1} {song.title} - {song.username}\n'
        print(songs)
    except Exception as e:
        print(f'Errpr in PrintQueue: {e}')

def SendQueue():
    if len(songQueue) == 0:
        SendChats('There are no songs in queue.')
        return

    for index, song in enumerate(songQueue):
        SendChats(f'{index+1} {song.title} ({song.GetReadableDuration()})')

def GetQueueTime(returnInSeconds = False):
    timeSeconds = 0

    #adds time from the current song
    timeSeconds += currentSong.duration - currentSongTime

    DebugPrint(f'currentSong.duration {currentSong.duration} currentSongTime {currentSongTime}')

    for song in songQueue:
        timeSeconds += song.duration

    if returnInSeconds:
        return timeSeconds
    else:
        return utils.ConvertTimeToPretty(timeSeconds)

#endregion

def OldMain():
    global currentSong
    currentSong = Song()
    GetOptions()
    StartDriver()

    # clears chat locally to avoid running previous commands
    if not options['getSongsFromChatHistory']:
        ClearChat()

    print('Song request ready.\n')

    delaySecs = 1
    currentDelay = 0
    while not keyboard.is_pressed('shift+esc'):
        sleep(0.05)

        #keyboard commands
        if keyboard.is_pressed(options['pauseSongKey']):
            TogglePauseSong()
            sleep(0.5)

        if keyboard.is_pressed(options['skipSongKey']):
            SkipSong()
            sleep(0.5)
        
        if keyboard.is_pressed(options['volumeUpKey']):
            VolumeUp()
            sleep(0.5)
        
        if keyboard.is_pressed(options['volumeDownKey']):
            VolumeDown()
            sleep(0.5)

        if keyboard.is_pressed('shift+h'):
            try:
                ele = youtubeDriver.find_elements(By.CSS_SELECTOR, '.ytAttributedStringHost.ytAttributedStringWhiteSpacePreWrap')
                for i in ele:
                    print(i.text)

            except Exception as e:
                print('newtest error', e)

        if keyboard.is_pressed('shift+j'):
            inp = input('gimme css: ')
            try:
                ele = youtubeDriver.find_elements(By.CSS_SELECTOR, inp)
                for i in ele:
                    print(i.text)
            
            except Exception as e:
                print('newtest error2', e)

        if keyboard.is_pressed('n'):
            UpdateQueueVisuals()

        #delay so it doesnt use a lot of resources but is still responsive to the keyboard commands
        if currentDelay >= delaySecs:
            GetChats()
            NextSong()
            CheckVideoError()
            currentDelay = 0
        currentDelay += 0.05

    print('\nShutting down.')
    chatDriver.quit()
    youtubeDriver.quit()
    ytHelperDriver.quit()

def MediaKey(event):
    global isSkipping
    if event.event_type != keyboard.KEY_DOWN:
        return

    if event.name == "play/pause media":
        TogglePauseSong()

    elif event.name == "next track":
        if not isSkipping:
            threading.Thread(target=SkipSong,args=(False,)).start()

    elif event.name == "previous track":        
        if not isSkipping:
            GoBackSong()

    elif event.name == options['volumeUpKey']:
        VolumeUp()

    elif event.name == options['volumeDownKey']:
        VolumeDown()

    elif event.name == options['refreshOptions']:
        GetOptions()

def GetChatsLoop():
    while True:
        # print('getting chats')
        GetChats()
        sleep(0.4)

def CheckVisualsLoop():
    '''checks if the visuals on the right need to be updated'''
    while True:
        Visuals.CheckVisualChanges(youtubeDriver, songQueue, defaultPlaylist, currentSong)
        CheckScroll()        
        sleep(3)

def Main():
    global currentSong
    currentSong = Song()
    GetOptions()
    StartDriver()

    # clears chat locally to avoid running previous commands
    if not options['getSongsFromChatHistory']:
        ClearChat()

    keyboard.hook(MediaKey)

    PlayDefaultPlaylist()
    print('Song request ready.\n')
    
    #chat reading and visual updates thread
    threading.Thread(target=GetChatsLoop).start()
    threading.Thread(target=CheckVisualsLoop).start()

    while True:        
        sleep(1)
        NextSong()
        CheckVideoError()

if __name__ == "__main__":
    Main()

# todo
# default to last playlist when cant get default playlist
# load another default playlist while the code is running
# add command input to close cmd and brave instances
# moderators deny songs
# add error log
# tags blacklist
# #### make sure its only music

#testing
# make sure song plays

#improvements
# save song id instead of full link
# make song fetching faster
# save video details like song title and shit for the default playlist after they have been searched once.
# separate message between command and arguments


#done
# get song title and confirm it in chat when adding it to queue
# see if video exists or not - i copied the link wrong and it gave video not found - just added a try catch
# cancel song command
# !getqueue
# clear chat before start fetching stuff so it doesnt run old stuff
# show song position and minutes until played with feedback
# fix get current song name with default playlist
# implement time limit
# "playing in 0 seconds" if playing default playlist.
# prevent multiple people skipping the same song
# add another window just for song searching and fetching - canceled
# stop opening 3 windows after youtube api is working 
# use youtube api to get song title and duration
# remove old logic for choosing between playlist and queue
# show next songs in the playlist too with the person who wished too -> try to use &list to make that possible or just change the next recommended videos
# update to actual link in the case of receiving a youtu.be link
# control the default playlist by code instead of yt's playlist thing
# default playlist random shuffle
# see if the playlist restarts once its over
# clicking to pause the song is skipping them
# search song by title
# change volume
# try to add cancelling song by title as well
# command to move song up the queue
# unselect search bar after typing who requested
# check if pausing skips current song
# -> allow mod to allow song that was blocked  # allow mods to allow songs if they fail any checks, by tagging the person who requested it 
# the thumbnails below dont change if you scroll down afterwards.
# pause button not working well
# volume increase steps or add number option or make it stronger for the chat commands
# cancel without specifications not working
# show duration when asking for the queue.
# use thread for getting chat or for visuals
# goes to song page when trying to log in
# doesnt work when logged in
# check first song to make sure the thumbnails are right 
#skip songs that are stuck
# if put url and something else afterwards, the something else gets saved as well with the url.
# change the duration of the song on the right side
# key to pause songs is buggy. it pauses then unpauses.
# options updater
# git updater
# option to update options in real time
# see m.youtube links
#prioritize song option
#queue not printing, it sends in the next message
#cooldown not ending
#skipping forever - just ckicked too many times
# add volume increment to options. make it 3
# shorts appearing and messing with the queue visualization
#queue not showing who requested/being offset somehow. try getting the full video thing then getting the things inside them
## go back in song
# tkinter for options