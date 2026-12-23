import tkinter as tk
from tkinter import font

global window
window = tk.Tk()
window.title('Song Request Options')

global row, column #saves the current row and column
row = 0
column = 0

fontSize = 10
labelFont = font.Font(family='TkDefaultFont', size=fontSize)
titleFont = font.Font(family='TkDefaultFont', size=fontSize, weight='bold')

global options
options = {}

def GetOptions():
    global options
    with open('options.txt', 'r') as optionsTxt:
        lines = optionsTxt.readlines()

    for line in lines:
            line = line.strip()
            line = line.replace(' ', '')
            if '=' in line:
                comm, key = line.split('=', 1)
                options[comm] = key

    #bools
    for key, option in options.items():
        if option.strip().lower() == 'true':
            options[key] = 1
        if option.strip().lower() == 'false':
            options[key] = 0

    print('options1 = ', options)

def GetNextRow(increment=1):
    global row
    row += increment
    return row

def NextColumn():
    global row, column
    column += 2

    #skip column    
    entryLabel = tk.Label(window, text='              ')
    entryLabel.grid(row=0,column=column)

    column += 1
    row = 0

def Column(relativeCol):
    global column
    return relativeCol + column

def SkipLine():
    entryLabel = tk.Label(window, text=' ')
    entryLabel.grid(row=GetNextRow(),column=Column(0))

def AddEntry(txt, defaultValue = ''):
    global row
    entryLabel = tk.Label(window, text=txt, font=labelFont)
    entryLabel.grid(sticky='e', row=GetNextRow(),column=Column(0))

    default = tk.StringVar(value=defaultValue)
    entry = tk.Entry(window, textvariable=default)
    entry.grid(row=row,column=Column(1))

def AddCheckButton(txt, defaultValue=0):
    var = tk.IntVar(value=defaultValue)
    checkLabel = tk.Label(window, text=txt, font=labelFont)
    checkLabel.grid(sticky='e', row=GetNextRow(), column=Column(0))

    check = tk.Checkbutton(window, variable=var, onvalue=1, offvalue=0, command=OnCheckButtonUpdate)
    check.var = var
    if defaultValue:
        check.select()
    check.grid(sticky='W', row=row, column=Column(1))


def AddTitle(txt, skipLine = True):
    if skipLine:
        SkipLine()
    title = tk.Label(window, text=txt, font=titleFont)
    title.grid(sticky='e', row=GetNextRow(), column=Column(0))

def OnCheckButtonUpdate():
    print(f'Checkbox clicked {var.get()}')
    value = var.get()
    if value:        
        print(f'Checkbox clicked {var.get()}')
    else:
        print('Unclicked')

def Save():
    print('Stuff saved! (not really yet.)')

def Cancel():
    print('Changes cancelled. (not really yet.)')

def UndoAll():
    print('Changes undone. (not really yet.)')

def Main():
    global options
    GetOptions()

    AddTitle('Channel', skipLine=False)
    AddEntry('Channel name:', options['channelName'])
    AddCheckButton('Show chat window:', options['showChatWindow'])
    AddCheckButton('Send song feedback in chat:', options['sendSongFeedbackInChat'])

    #keybinds
    AddTitle('Keybinds')
    AddEntry('Volume up key:', options['volumeUpKey'])
    AddEntry('Volume down key:', options['volumeDownKey'])
    AddEntry('Refresh options key:', options['refreshOptions'])

    #default playlist
    AddTitle('Default Playlist')

    AddEntry('Default Playlist Link:', options['defaultPlaylist'])
    AddCheckButton('Randomize playlist:', options['randomOrderDefaultPlaylist'])

    AddEntry('Song time limit:', options['songTimeLimit'])

    #normal chat commands
    AddTitle('Normal Chat Commands')
    AddEntry('Request song:', options['requestSongCommand'])
    AddEntry('Cancel song:', options['cancelSongCommand'])
    AddEntry('Get current song name:', options['getCurrentSongName'])

    #behaviour
    AddTitle('Behaviour')
    AddCheckButton('Get songs from chat history:', options['getSongsFromChatHistory'])
    AddCheckButton('Log played songs:', options['logSongs'])
    AddCheckButton('Debug prints:', options['debugPrints'])

    NextColumn()

    #admin options
    AddTitle('Admin Options', skipLine=False)
    AddCheckButton('Can Mods use admin commands?', options['canModeratorsUseAdminCommands'])
    AddCheckButton('Can VIPs use admin commands?', options['canVIPsUseAdminComands'])
    AddCheckButton('Allow song skipping with chat:', options['allowSongSkippingWithChat'])
    AddCheckButton('Allow going back song with chat:', options['allowGoingBackSongWithChat'])
    AddCheckButton('Allow sending queue to chat:', options['allowModsToPrintQueue'])
    AddCheckButton('Allow accepting rejected songs', options['modsCanAllowBlockedSongs'])
    AddCheckButton('Allow volume changing with chat', options['allowVolumeChangingWithChat'])
    AddCheckButton('Allow prioritizing song with chat', options['allowSongPrioritizingWithChat'])
    AddCheckButton('Allow pausing song with chat', options['allowSongPausingWithChat'])
    AddCheckButton('Allow unpausing song with chat', options['allowSongPlayingWithChat'])

    #admin chat commands
    AddTitle('Admin Chat Commands')
    AddEntry('Skip song:', options['chatSkipSongCommand'])
    AddEntry('Go back to previous song:', options['chatGoBackSongCommand'])
    AddEntry('Prioritize song:', options['prioritizeSong'])
    AddEntry('Allow denied song:', options['allowSong'])
    AddEntry('Pause:', options['chatPauseSongCommand'])
    AddEntry('Play/Unpause:', options['chatPlaySongCommand'])
    AddEntry('Volume up:', options['chatVolumeUpCommand'])
    AddEntry('Volume down:', options['chatVolumeDownCommand'])
    AddEntry('Volume change strength:', options['volumeIncrement'])
    AddEntry('Song skipping cooldown:', options['skipCooldown'])
    AddEntry('Song history limit:', options['songHistoryLimit'])

    SkipLine()







    #add popup to save when closing app


    #buttons
    SkipLine()
    cancelButton = tk.Button(window, text='Cancel',command=Cancel)
    cancelButton.grid(sticky='e', row=GetNextRow(5),column=Column(0))

    cancelButton = tk.Button(window, text='Undo All Changes',command=UndoAll)
    cancelButton.grid(row=row,column=Column(1))

    saveButton = tk.Button(window, text='Save', command=Save)
    saveButton.grid(row=row,column=Column(2))

    window.mainloop()

if __name__ == "__main__":
    Main()