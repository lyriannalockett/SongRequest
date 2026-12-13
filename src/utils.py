import datetime

def TimeToSeconds(prettyTime):
    timeList = prettyTime.split(':')
    timeSeconds = 0 #in seconds
    if len(timeList) == 3: # hours
        timeSeconds += int(timeList[0]) * 120
        timeSeconds += int(timeList[1]) * 60
        timeSeconds += int(timeList[2])
    else: # minutes
        timeSeconds += int(timeList[0]) * 60
        timeSeconds += int(timeList[1])
                
    return timeSeconds

def ValidateVideo(duration, options=''):
    '''checks if video is within the time limit'''

    if options == '':
        timeLimit = 390
    else:
        timeLimit = options['songTimeLimit']

    # print(type(duration),type(timeLimit))
    
    if duration > timeLimit:
        return False
    else:
        return True

def GetNextSongs(songQueue, defaultPlaylist, howMany):
    '''Returns the urls of the next x songs, combining the queue and the default playlist.'''
    nextSongs = []

    for song in songQueue:
        if len(nextSongs) <= howMany:
            nextSongs.append(song.url)
        else: #if this many has already reached the max, return
            return nextSongs
    
    #if not, get default playlist songs too
    startIndex = 0
    if defaultPlaylist.isPlaying:
        startIndex += 1
    for i in range(startIndex, howMany+1):
        nextSongs.append(defaultPlaylist.InspectNextSong(i))
    return nextSongs

if __name__ == '__main__':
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

    class DefaultPlaylist:
        songs = []
        username = 'Default Playlist'
        currentIndex = 0 # the index of the song that played last/is currently playing from the default playlist.
        isPlaying = True

        def __init__(self, songs=''):
            '''url, title, duration'''
            self.songs = songs

        def InspectNextSongs(self, amount=5):
            '''Returns the URLs of the next songs'''
            nextSongList = []
            for i in range(self.currentIndex+1, self.currentIndex+amount+2):
                i = i % len(self.songs) #loops back to the beginning if it is near the end
                nextSongList.append(self.songs[i])
            return nextSongList

        def InspectNextSong(self, indexSkip=1):
            index = self.currentIndex + indexSkip
            if index >= len(self.songs):
                index = 0

            return self.songs[index]

    songQueue = [Song('https://www.youtube.com/watch?v=3YxaaGgTQYM', '', '',0 ),Song('https://www.youtube.com/watch?v=cvaIgq5j2Q8', '', '',0 ),Song('https://www.youtube.com/watch?v=49tpIMDy9BE', '', '',0 ),]
    defaultPlaylist = DefaultPlaylist(['https://www.youtube.com/watch?v=EvuL5jyCHOw', 'https://www.youtube.com/watch?v=_OIPDU8kCNo', 'https://www.youtube.com/watch?v=NQNrZ8Nd894', 'https://www.youtube.com/watch?v=rdKfuwy6LUM', 'https://www.youtube.com/watch?v=trS2nrkN0_k', 'https://www.youtube.com/watch?v=HyHNuVaZJ-k', 'https://www.youtube.com/watch?v=00WOxO_jsH8', 'https://www.youtube.com/watch?v=ViP87WipSm0', 'https://www.youtube.com/watch?v=R8OOWcsFj0U', 'https://www.youtube.com/watch?v=88sARuFu-tc', 'https://www.youtube.com/watch?v=PTWgYF2mtro', 'https://www.youtube.com/watch?v=gBkWR-WfEeU', 'https://www.youtube.com/watch?v=Yrp7BOipBLc', 'https://www.youtube.com/watch?v=q4CR8nVy65I', ...]
    )
    print(GetNextSongs(songQueue,defaultPlaylist, 7))

def HasScrolled(youtubeDriver, lastScrollPosition):
    scroll = youtubeDriver.execute_script("return window.scrollY;")
    if lastScrollPosition != scroll:
        return True, scroll
    else:
        return False, scroll

def ConvertTimeToPretty(timeSeconds, short=False):
    hours, minutes, seconds = str(datetime.timedelta(seconds=timeSeconds)).split(':')
    # print(f'trying to convert {hours} {type(hours)} {minutes} {type(minutes)} {seconds} {type(seconds)}')
    hours = int(hours.split(' ')[-1])
    minutes = int(minutes)
    seconds = int(float(seconds))

    timeResult = ''

    if short:
        #if short, like 02:30
        if hours > 0:
            timeResult += f'{hours:02d}:'
        if minutes > 0:
            timeResult += f'{minutes:02d}:'
        timeResult += f'{seconds:02d}'
    else:
        if hours > 0:
            timeResult += f'{hours} hour'
            if hours >= 2 or hours == 0:
                timeResult +='s'
            timeResult += ', '
        if minutes > 0:
            timeResult += f'{minutes} minute'
            if minutes >= 2 or minutes == 0:
                timeResult +='s'
            timeResult += ', '
        timeResult += f'{seconds} second'
        if seconds >= 2 or seconds == 0:
            timeResult +='s'

    return timeResult