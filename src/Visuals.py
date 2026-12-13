from selenium.webdriver.common.by import By
import utils

recommVidTitlesCSS = '.ytLockupMetadataViewModelTitle'

# also gets the date added and views
recommVidChannelName = '.ytContentMetadataViewModelHost'
recommVidThumbnail = '.ytThumbnailViewModelImage img'
recommVidThumbBlock = 'ytLockupViewModelContentImage'
recommVidDuration = 'ytBadgeShapeText'

def WriteWhoRequested(youtubeDriver, currentSong):
    '''writes the name of the person who requested the song in the searchbar'''
    try: #needs to be inside of a try catch because, depending on the window size, the search bar may not exist.
        searchBox =  youtubeDriver.find_element(By.CSS_SELECTOR, '.ytSearchboxComponentInput.yt-searchbox-input.title')
        searchBox.click()
        # searchBox.send_keys(f'Requested by {currentSong.username}')
        searchBox.send_keys(f'Requested by {currentSong.username}')
        youtubeDriver.execute_script("document.activeElement.blur()") # unselects the textbox because that can get annoying
    except:
        print('Could not find text box to type who requested it')

def GetRecommendedChannelNames(youtubeDriver):    
    blocks = youtubeDriver.find_elements(By.CSS_SELECTOR, recommVidChannelName)
    channelNames = []
    otherElements = []
    for element in blocks:
        block = element.find_elements(By.CSS_SELECTOR, '.ytContentMetadataViewModelMetadataRow')
        channelNames.append(block[0]) #the first one is the channel name, the others are not.
        block.pop(0)
        otherElements = otherElements + block
    
    #make the rest blank
    for elem in otherElements:
        youtubeDriver.execute_script("arguments[0].textContent = arguments[1];", elem, '')
    
    return channelNames
    # channelNames = []
    # #appends if the 
    # for t in texts:
    #     if not any(i.isdigit() for i in "any string"):
    #         channelNames.append(t)

    # return channelNames

def GetRecommendedVideoDurations(youtubeDriver):
    thumbBlock = youtubeDriver.find_elements(By.CLASS_NAME, recommVidThumbBlock)
    durs = []
    for t in thumbBlock:
        durs.append(t.find_element(By.CLASS_NAME, recommVidDuration))
    return durs


def ChangeNextSongs(youtubeDriver, songQueue, defaultPlaylist):
    try:
        #get next songs from queue
        songs = []
        urls = []
        usernames = []
        durations = []
        for s in songQueue:
            songs.append(s.title)
            urls.append(s.url)
            usernames.append(s.username)
            durations.append(s.duration)

        #get 5 more songs from the default playlist
        defPlaySongNames, defPlayUrls, defPlayDurations = defaultPlaylist.InspectNextSongsInfo(5)
        songs = songs + defPlaySongNames
        urls = urls + defPlayUrls
        usernames.extend([defaultPlaylist.username]*6)
        durations = durations + defPlayDurations

        # print(f'next songs: {songs}')
        # print(f'usernames: {usernames}')

        titles = youtubeDriver.find_elements(By.CSS_SELECTOR, recommVidTitlesCSS)
        thumbnails = youtubeDriver.find_elements(By.CSS_SELECTOR, recommVidThumbnail)
        channelNames = GetRecommendedChannelNames(youtubeDriver)
        # visualDurations = youtubeDriver.find_elements(By.CLASS_NAME, recommVidDuration)
        visualDurations = GetRecommendedVideoDurations(youtubeDriver)
        print(f'visualDurations: {len(visualDurations)}')
        for i, song in enumerate(songs):
            try:
                #change titles
                youtubeDriver.execute_script('arguments[0].textContent = arguments[1];', titles[i], song)

                #change thumbnails
                videoID = urls[i].split('?v=')[1]
                youtubeDriver.execute_script('arguments[0].src = arguments[1];', thumbnails[i], f"https://img.youtube.com/vi/{videoID}/mqdefault.jpg")

                #change channel names to the person who requested it.
                youtubeDriver.execute_script("arguments[0].textContent = arguments[1]; arguments[0].style.fontSize = '14px';", channelNames[i], usernames[i])
                # videos = youtubeDriver.find_elements(By.CSS_SELECTOR, "yt-lockup-view-model")

                #change video durationss
                youtubeDriver.execute_script("arguments[0].textContent = arguments[1];", visualDurations[i], utils.ConvertTimeToPretty(durations[i], short=True))
                
                # for i, video in enumerate(videos):
                #     channelName = video.find_elements(By.CSS_SELECTOR, 'a[href^="/@"]')

                #     if channelName:
                #         youtubeDriver.execute_script("arguments[0].textContent = arguments[1];", channelName[0], usernames[i])
            except Exception as e:
                print(f'error in Visuals.ChangeNextSongs(), for i, song in enumerate(songs), {e}')
        #made the rest of the stuff blank
        for i in range(len(songs), len(songs)+5):
            try:
                youtubeDriver.execute_script('arguments[0].textContent = arguments[1];', titles[i], '')
                youtubeDriver.execute_script('arguments[0].src = arguments[1];', thumbnails[i], '')
                youtubeDriver.execute_script("arguments[0].textContent = arguments[1]; ", channelNames[i], '')
            except Exception as e:
                print(f'error in Visuals.ChangeNextSongs(), for i in range(len(songs), len(songs)+5):, {e}')
            

    except Exception as e:
        print('error in visuals - change next songs:', e)

def CheckVisualChanges(youtubeDriver, songQueue, defaultPlaylist):
    '''Checks if the page has changed by itself to the wrong visuals by checking if the first thumbnail is correct.'''
    try:
        
        # #get thumbnail link of the next song to be played.
        # videoIDs = []
        # # if len(songQueue) > 0:
        # #     videoIDs.append(songQueue[0].url.split('?v=')[1])
        # #     if len(songQueue) >= 7:                
        # #         videoIDs.append(songQueue[6].url.split('?v=')[1])
        # #     else:
        # #         videoIDs.append(defaultPlaylist.InspectNextSong().split('?v=')[1])
        # # else:
        # #     videoIDs.append(defaultPlaylist.InspectNextSong().split('?v=')[1])
        # #     videoIDs.append(defaultPlaylist.InspectNextSong(6).split('?v=')[1])
        # nextSongs = utils.GetNextSongs(songQueue, defaultPlaylist, 7)
        # print(f'nextSongs = {nextSongs}')
        # print(f'trying to split {nextSongs[0]}')
        # videoIDs.append(nextSongs[0].split('?v=')[1])
        # print(f'trying to split {nextSongs[6]}')
        # videoIDs.append(nextSongs[6].split('?v=')[1])
        
        # thumbLinks = []
        # for v in videoIDs:
        #     thumbLinks.append(f"https://img.youtube.com/vi/{v}/mqdefault.jpg")
        # thumbs = youtubeDriver.find_elements(By.CSS_SELECTOR, recommVidThumbnail)

        # #gets first and 7th thumbnails to make sure they are good
        # thumbnails = [thumbs[0].get_attribute("src")]
        # thumbnails.append(thumbs[6].get_attribute("src"))
        
        # for i, link in enumerate(thumbLinks):
        #     print(f'thumbnail = {thumbnails[i]}')
        #     print(f'thumbLink = {link}')
            
        #     if thumbnails[i] != link and thumbnails[i] != '':
        #         ChangeNextSongs(youtubeDriver, songQueue, defaultPlaylist)
        #         return
        

        #----------------------------
        videoID = 0

        if len(songQueue)>0:
            videoID = songQueue[0].GetVideoID()
        else:
            videoID = defaultPlaylist.InspectNextSong().split('?v=')[1]

        thumblink = f"https://img.youtube.com/vi/{videoID}/mqdefault.jpg"
        firstThumb = youtubeDriver.find_element(By.CSS_SELECTOR, recommVidThumbnail).get_attribute("src")

        # print(f'comparing visuals: {thumblink} and {firstThumb}')

        if thumblink != firstThumb:
            ChangeNextSongs(youtubeDriver, songQueue, defaultPlaylist)
            
    except Exception as e:
        print('error in visuals - CheckVisualChanges:', e)
