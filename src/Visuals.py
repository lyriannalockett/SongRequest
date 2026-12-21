from selenium.webdriver.common.by import By
from time import sleep
import utils

recommVidBlock = '.ytd-item-section-renderer.lockup.ytLockupViewModelWrapper' # the video wrapper to get the other fields from.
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
        searchBoxCurrentValue = searchBox.get_attribute("value")

        # print(f'\nsearchbox value = {searchBoxCurrentValue}\n')
        # searchBox.send_keys(f'Requested by {currentSong.username}')
        if not currentSong.username in searchBoxCurrentValue:
            searchBox.click()
            searchBox.send_keys(f'Requested by {currentSong.username}')
        youtubeDriver.execute_script("document.activeElement.blur()") # unselects the textbox because that can get annoying
        return True
    except:
        print('Could not find text box to type who requested it')
        return False

def GetRecommendedChannelNames(youtubeDriver, recommendedVideos):
    channelNames = []
    otherElements = []

    # go through all recommended videos and get the channel name and rest of information.
    for v in recommendedVideos:
        block = v.find_element(By.CSS_SELECTOR, recommVidChannelName).find_elements(By.CSS_SELECTOR, '.ytContentMetadataViewModelMetadataRow')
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


def ChangeNextSongs(youtubeDriver, songQueue, defaultPlaylist, currentSong):
    for tries in range(0,5):
        if WriteWhoRequested(youtubeDriver, currentSong):
            break
        sleep(1)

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


        recommendedVideos = youtubeDriver.find_elements(By.CSS_SELECTOR, recommVidBlock)
        # print(f'\n\recommendedVideos = {len(recommendedVideos)} = {recommendedVideos}\n\n')

        titles = []
        thumbnails = []
        visualDurations = []

        for v in recommendedVideos:
            titles.append(v.find_element(By.CSS_SELECTOR, recommVidTitlesCSS))
            thumbnails.append(v.find_element(By.CSS_SELECTOR, recommVidThumbnail))
            visualDurations.append(v.find_element(By.CLASS_NAME, recommVidDuration))
        
        channelNames = GetRecommendedChannelNames(youtubeDriver, recommendedVideos)

        # titles = youtubeDriver.find_elements(By.CSS_SELECTOR, recommVidTitlesCSS)
        # thumbnails = youtubeDriver.find_elements(By.CSS_SELECTOR, recommVidThumbnail)
        # channelNames = GetRecommendedChannelNames(youtubeDriver)
        ## visualDurations = youtubeDriver.find_elements(By.CLASS_NAME, recommVidDuration)
        # visualDurations = GetRecommendedVideoDurations(youtubeDriver)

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
                
            except Exception as e:
                # print(f'error in Visuals.ChangeNextSongs(), for i, song in enumerate(songs), {e}')
                pass
        #made the rest of the stuff blank
        for i in range(len(songs), len(songs)+5):
            try:
                youtubeDriver.execute_script('arguments[0].textContent = arguments[1];', titles[i], '')
                youtubeDriver.execute_script('arguments[0].src = arguments[1];', thumbnails[i], '')
                youtubeDriver.execute_script("arguments[0].textContent = arguments[1]; ", channelNames[i], '')
            except Exception as e:
                # print(f'error in Visuals.ChangeNextSongs(), for i in range(len(songs), len(songs)+5):, {e}')
                pass
    except Exception as e:
        # print('error in visuals - change next songs:', e)
        pass

def CheckVisualChanges(youtubeDriver, songQueue, defaultPlaylist, currentSong):
    '''Checks if the page has changed by itself to the wrong visuals by checking if the first thumbnail is correct.'''
    try:
        videoID = 0

        if len(songQueue)>0:
            videoID = songQueue[0].GetVideoID()
        else:
            videoID = defaultPlaylist.InspectNextSong().split('?v=')[1]

        thumblink = f"https://img.youtube.com/vi/{videoID}/mqdefault.jpg"
        firstThumb = youtubeDriver.find_element(By.CSS_SELECTOR, recommVidThumbnail).get_attribute("src")

        # print(f'comparing visuals: {thumblink} and {firstThumb}')

        if thumblink != firstThumb:
            ChangeNextSongs(youtubeDriver, songQueue, defaultPlaylist, currentSong)
            
    except Exception as e:
        # print('error in visuals - CheckVisualChanges:', e)
        pass
