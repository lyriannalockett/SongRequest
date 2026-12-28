import tkinter as tk
from tkinter import font
import UpdateOptions

global window, saved
saved = False
window = tk.Tk()
window.title('Song Request Options')

global row, column #saves the current row and column
row = 0
column = 0

global fontSize, labelFont, titleFont
fontSize = 10
labelFont = font.Font(family='TkDefaultFont', size=fontSize)
titleFont = font.Font(family='TkDefaultFont', size=fontSize, weight='bold')

#organized by:
# ###titles
# ##tooltips/explanations
# #option name - more readable
# options

global titles, tooltips, names, order
titles = []
tooltips = []
names = []
order = [] #where to get the next line from to show in the window: titles, tooltips, or options

global options, newOPtions, newOptionsBools
options = {} #options gotten from the txt file
newOptions = {} #options edited in this code (saved here as tkinter vars), to be saved or tossed away when clicking the buttons.
newOptionsBools = {} #same as the above, but for bools instead.

def GetOptions():
    global options, order
    with open('options.txt', 'r') as optionsTxt:
        lines = optionsTxt.readlines()

    for line in lines:
            line = line.strip()
            line = line.replace(' ', '')

            #options
            if '=' in line:
                comm, key = line.split('=', 1)
                options[comm] = key
                order.append('option')
            #titles
            elif line.startswith('###'):
                titles.append(line.replace('#', ''))
                order.append('title')
            #tooltips
            elif line.startswith('##'):
                tooltips.append(line.replace('#', ''))
                order.append('tooltip')
            #names
            elif line.startswith('#'):
                names.append(line.replace('#', ''))
                order.append('name')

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

def AddEntry(txt, optionName):
    global row, options, newOptions
    entryLabel = tk.Label(window, text=txt, font=labelFont)
    entryLabel.grid(sticky='e', row=GetNextRow(),column=Column(0))

    default = tk.StringVar(value=options[optionName])
    newOptions[optionName] = default
    entry = tk.Entry(window, textvariable=default)
    entry.grid(row=row,column=Column(1))

def AddVariableName(txt):
    global row, options, newOptions
    entryLabel = tk.Label(window, text=txt, font=labelFont)
    entryLabel.grid(sticky='e', row=GetNextRow(),column=Column(0))

def AddEntryWithoutName(optionName):
    global row, options, newOptions
    default = tk.StringVar(value=options[optionName])
    newOptions[optionName] = default
    entry = tk.Entry(window, textvariable=default)
    entry.grid(row=row,column=Column(1))

def AddCheckButton(txt, optionName):
    global newOptionsBools
    var = tk.IntVar(value=options[optionName])
    print(var)
    checkLabel = tk.Label(window, text=txt, font=labelFont)
    checkLabel.grid(sticky='e', row=GetNextRow(), column=Column(0))

    check = tk.Checkbutton(window, variable=var, onvalue=1, offvalue=0)
    check.var = var
    if var.get():
        check.select()
    check.grid(sticky='W', row=row, column=Column(1))
    
    newOptionsBools[optionName] = var

def AddCheckButtonWithoutName(optionName):
    global newOptionsBools
    var = tk.IntVar(value=options[optionName])

    check = tk.Checkbutton(window, variable=var, onvalue=1, offvalue=0)
    check.var = var
    if var.get():
        check.select()
    check.grid(sticky='W', row=row, column=Column(1))
    
    newOptionsBools[optionName] = var

def AddTitle(txt, skipLine = True):
    if skipLine:
        SkipLine()
    title = tk.Label(window, text=txt, font=titleFont)
    title.grid(sticky='e', row=GetNextRow(), column=Column(0))

def Popup(message):
    popupWindow = tk.Toplevel()

    w = 200 # width for the Tk root
    h = 60 # height for the Tk root

    # get screen width and height
    ws = popupWindow.winfo_screenwidth() # width of the screen
    hs = popupWindow.winfo_screenheight() # height of the screen

    # calculate x and y coordinates for the Tk root window
    x = (ws/2) - (w/2)
    y = (hs/2) - (h/2)

    # set the dimensions of the screen 
    # and where it is placed
    popupWindow.geometry('%dx%d+%d+%d' % (w, h, x, y))

    popup = tk.Label(popupWindow, text=message)
    popup.pack()

    ok = tk.Button(popupWindow, text='Ok', command=popupWindow.destroy)
    ok.pack()

def ClosingPopup():
    global window
    if saved:
        window.destroy()
    else: #if not saved, ask if want to save
        popupWindow = tk.Toplevel()

        w = 100 # width for the Tk root
        h = 60 # height for the Tk root

        # get screen width and height
        ws = popupWindow.winfo_screenwidth() # width of the screen
        hs = popupWindow.winfo_screenheight() # height of the screen

        # calculate x and y coordinates for the Tk root window
        x = (ws/2) - (w/2)
        y = (hs/2) - (h/2)

        # set the dimensions of the screen 
        # and where it is placed
        popupWindow.geometry('%dx%d+%d+%d' % (w, h, x, y))

        popup = tk.Label(popupWindow, text='Save changes?')
        popup.grid(row=0, column=0)

        yes = tk.Button(popupWindow, text='  Yes  ', command=SaveAndExit)
        yes.grid(row=1, column=0)

        no = tk.Button(popupWindow, text='  No  ', command=Cancel)
        no.grid(row=1, column=1)

def Save():
    global options, newOptions, saved
    with open('options.txt', 'w') as optFile:
        for optName in options.keys():
            #saves text entries
            if optName in newOptions:
                optFile.write(f'{optName}={newOptions[optName].get()}\n')
            elif optName in newOptionsBools: #saves bools
                opt = 'true' if newOptionsBools[optName].get() == 1 else 'false'
                optFile.write(f'{optName}={opt}\n')            
            else: #saves whatever was not saved above
                optFile.write(f'{optName}={options[optName]}\n')

    UpdateOptions.UpdateOptions()
    saved = True
    Popup(f'Saved successfully.')

def SaveAndExit():
    global window
    Save()
    window.destroy()

def Cancel():
    global window
    window.destroy()

def UndoAll():
    global window, row, columng, fontSize, labelFont, titleFont
    window.destroy()
    
    window = tk.Tk()
    window.title('Song Request Options')
    
    fontSize = 10
    labelFont = font.Font(family='TkDefaultFont', size=fontSize)
    titleFont = font.Font(family='TkDefaultFont', size=fontSize, weight='bold')

    row = 0
    column = 0

    Main()
    print('Changes undone.')

def Main():
    global options
    GetOptions()

    AddTitle('Channel', skipLine=False)
    AddEntry('Channel name:', 'channelName')
    AddCheckButton('Show chat window:', 'showChatWindow')
    AddCheckButton('Send song feedback in chat:', 'sendSongFeedbackInChat')

    #keybinds
    AddTitle('Keybinds')
    AddEntry('Volume up key:', 'volumeUpKey')
    AddEntry('Volume down key:', 'volumeDownKey')
    AddEntry('Refresh options key:', 'refreshOptions')

    #default playlist
    AddTitle('Default Playlist')

    AddEntry('Default Playlist Link:', 'defaultPlaylist')
    AddCheckButton('Randomize playlist:', 'randomOrderDefaultPlaylist')

    AddEntry('Song time limit:', 'songTimeLimit')

    #normal chat commands
    AddTitle('Normal Chat Commands')
    AddEntry('Request song:', 'requestSongCommand')
    AddEntry('Cancel song:', 'cancelSongCommand')
    AddEntry('Get current song name:', 'getCurrentSongName')

    #behaviour
    AddTitle('Behaviour')
    AddCheckButton('Get songs from chat history:', 'getSongsFromChatHistory')
    AddCheckButton('Log played songs:', 'logSongs')
    AddCheckButton('Debug prints:', 'debugPrints')

    NextColumn()

    #admin options
    AddTitle('Admin Options', skipLine=False)
    AddCheckButton('Can Mods use admin commands?', 'canModeratorsUseAdminCommands')
    AddCheckButton('Can VIPs use admin commands?', 'canVIPsUseAdminComands')
    AddCheckButton('Allow song skipping with chat:', 'allowSongSkippingWithChat')
    AddCheckButton('Allow going back song with chat:', 'allowGoingBackSongWithChat')
    AddCheckButton('Allow sending queue to chat:', 'allowModsToPrintQueue')
    AddCheckButton('Allow accepting rejected songs', 'modsCanAllowBlockedSongs')
    AddCheckButton('Allow volume changing with chat', 'allowVolumeChangingWithChat')
    AddCheckButton('Allow prioritizing song with chat', 'allowSongPrioritizingWithChat')
    AddCheckButton('Allow pausing song with chat', 'allowSongPausingWithChat')
    AddCheckButton('Allow unpausing song with chat', 'allowSongPlayingWithChat')

    #admin chat commands
    AddTitle('Admin Chat Commands')
    AddEntry('Skip song:', 'chatSkipSongCommand')
    AddEntry('Go back to previous song:', 'chatGoBackSongCommand')
    AddEntry('Prioritize song:', 'prioritizeSong')
    AddEntry('Allow denied song:', 'allowSong')
    AddEntry('Pause:', 'chatPauseSongCommand')
    AddEntry('Play/Unpause:', 'chatPlaySongCommand')
    AddEntry('Volume up:', 'chatVolumeUpCommand')
    AddEntry('Volume down:', 'chatVolumeDownCommand')
    AddEntry('Volume change strength:', 'volumeIncrement')
    AddEntry('Song skipping cooldown:', 'skipCooldown')
    AddEntry('Song history limit:', 'songHistoryLimit')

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

    window.protocol("WM_DELETE_WINDOW", ClosingPopup)

    window.mainloop()

def MainTwo():
    global titles, tooltips, names, order, options
    GetOptions()

    currentTitle = 0
    currentTooltip = 0
    currentOption = 0
    currentName = 0

    #transforms the titles and options into lists for adding by index
    optKeys = options.keys()
    optValues = options.values()

    for line in order:
        if line == 'title':
            AddTitle(titles[currentTitle])
            currentTitle += 1

        elif line == 'tooltip':
            pass

        elif line == 'option':
            #if text option
            opt = optValues[currentOption]
            if isinstance(opt, str):
                AddEntryWithoutName(opt)
                currentOption += 1
            #if bool option
            elif isinstance(opt, bool):
                AddCheckButtonWithoutName(opt)
                currentOption += 1

        if line == 'name':
            AddVariableName(names[currentName])
            print(f'added name {names[currentName]}')
            currentName += 1

    #buttons
    SkipLine()
    cancelButton = tk.Button(window, text='Cancel',command=Cancel)
    cancelButton.grid(sticky='e', row=GetNextRow(5),column=Column(0))

    cancelButton = tk.Button(window, text='Undo All Changes',command=UndoAll)
    cancelButton.grid(row=row,column=Column(1))

    saveButton = tk.Button(window, text='Save', command=Save)
    saveButton.grid(row=row,column=Column(2))

    window.protocol("WM_DELETE_WINDOW", ClosingPopup)

    window.mainloop()

if __name__ == "__main__":
    Main()
    # MainTwo()