import requests
import utils
from urllib.parse import urlsplit, parse_qs


def SearchSong(url, username=''):
    video_id = parse_qs(urlsplit(url).query).get('v')[0]

    json_data = {
        'context': {
            'client': {
                'clientName': 'WEB',
                'clientVersion': '2.20250116.10.00',
            },
        },
        'videoId': video_id
    }

    headers = {
        'Content-Type': 'application/json',
        'Accept-Language': 'en'
    }
    headers['Referer'] = 'https://music.youtube.com'

    response = requests.post('https://www.youtube.com/youtubei/v1/player', headers=headers, json=json_data)
    # print("Status:", response.status_code)
    # print("Content-Type:", response.headers.get("Content-Type"))
    # print(response.text[:2000])

    data = response.json()
    # print()
    # print(data.get('videoDetails'))
    # print()

    # print('type data', (type(data)))
    #check if music
    # if response.status_code == 200:
    #     json.loads(response.text)
    #     print('IS MUSIC')
    # else:
    #     print(f"Failed with status code: {response.status_code}")
    #     print(f"Response text: {response.text}")
    #     print('IS NOT MUSIC')

    # print(f"Playability Status: {data.get('playabilityStatus', {}).get('status', 'N/A')}")

    # print(f'\n{video_id}\n')
    # print('type data', (type(data)), data)
    videoDetails = data.get('videoDetails')
    # print(f'\nvideo details: {videoDetails}')
    if videoDetails:
        title = videoDetails.get('title')
        duration = int(videoDetails.get('lengthSeconds'))

        # print(f'Song title: {title} | Song duration: {duration}')
        # song = Song(url, title, username, duration)
        # song.PrintInfo()
        # print()
        return title, duration
    else:
        print('Invalid link')
        return '',0

def SearchSongByText(message):
    search = message.strip()

    #limits search to 200 characters
    if len(search) > 200:
        search = search[:200]

    json_data = {
        "context": {
            "client": {
                "clientName": "WEB",
                "clientVersion": "2.20250116.10.00"
            }
        },
        "query": search
    }
    headers = {
        "Content-Type": "application/json",
        "Accept-Language": "en",
        "Referer": "https://www.youtube.com/"
    }
    response = requests.post(
        "https://www.youtube.com/youtubei/v1/search",
        headers=headers,
        json=json_data,
        timeout=10
    )

    data = response.json()
    video = ''

    contents = (
        data["contents"]["twoColumnSearchResultsRenderer"]
        ["primaryContents"]["sectionListRenderer"]["contents"]
    )

    for section in contents:

        if "itemSectionRenderer" not in section:
            continue

        items = section["itemSectionRenderer"]["contents"]
        for item in items:
            if "videoRenderer" not in item:
                continue

            v = item["videoRenderer"]

            #gets the first result
            video = {
                "id": v["videoId"],
                "title": v["title"]["runs"][0]["text"],
                "duration": v.get("lengthText", {}).get("simpleText", "Unknown")
            }

            #print(f'Searched song:{url} {video["title"]} {utils.TimeToSeconds(video["duration"])}')

            #checks if video is valid and returns if so
            url = f'https://www.youtube.com/watch?v={video["id"]}'
            return url, video["title"], utils.TimeToSeconds(video["duration"])
    return False


if __name__ == '__main__':
    # SearchSong('https://www.youtube.com/watch?v=UDVLn4Xvyz8','username1')
    # SearchSong('https://www.youtube.com/watch?v=wYIo-9hF6xs&list=RDwYIo-9hF6xs&start_radio=1','username2')

    s = SearchSongByText('darude sandstorm')
    print(s)