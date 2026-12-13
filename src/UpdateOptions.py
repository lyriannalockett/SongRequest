def UpdateOptions():
    #get options template
    with open('optTemplate.txt', 'r') as optionsTemplate:
        template = optionsTemplate.readlines()

    #get user options
    with open('options.txt', 'a+') as optionsFile:
        optionsFile.seek(0)
        options = optionsFile.readlines()
        backup = options

    try:
        newOptions = []
        #compare both
        for templateLine in template:
            foundLine = False
            for optionsLine in options:
                #if found, add to the list normally
                if '=' in templateLine and '=' in optionsLine and templateLine.split('=')[0].strip() == optionsLine.split('=')[0].strip():
                    foundLine = True
                    newOptions.append(optionsLine)
                    break
            if not foundLine:
                newOptions.append(templateLine)

        #write user options
        with open('options.txt', 'w') as optionsFile:
            optionsFile.writelines(newOptions)
    except Exception as e:
        print('Error in utils.UpdateOptions(): e')        
        with open('options.txt', 'w') as optionsFile:
            optionsFile.writelines(backup)

if __name__ == '__main__':
    UpdateOptions()