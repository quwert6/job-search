import time
import requests
import csv
import sys
import operator

import config
from config import REQUEST_DELAY, TOP_CHECK
from models.job import JobPosting
from scrapers.greenhouse import fetch_greenhouse_jobs
from scrapers.lever import fetch_lever_jobs
from storage.exporter import save_to_csv, save_to_json

#general TODOS
#TODO add command to skip the program printing out the top results based on how recently it was posted
#TODO write to companies.csv "T" when a site pull succeeds so that it'll run on strict mode from now on

#known issues and bugs
#1: some of the varible names should be made clearer

def main() -> None:
    #init constants
    FIELDS = []
    TITLES = []
    companyData = csv.reader(open('companies.csv'),delimiter=',')
    
    #find all fields according to companies.csv
    for i in companyData:
        if i[1]!='FIELDS':
            k = 0
            fieldsFinder = str(i[1])
            while k < i[1].count(',')+1:
                if i[1].find(',') != -1:
                    if fieldsFinder[:(fieldsFinder.find(','))] not in FIELDS:
                        FIELDS.append(fieldsFinder[:(fieldsFinder.find(','))])
                        fieldsFinder = fieldsFinder[(fieldsFinder.find(','))+1:]
                else:
                    if fieldsFinder not in FIELDS:
                        FIELDS.append(fieldsFinder)
                    k=i[1].count(',')+2
                k+=1


    titlesData = csv.reader(open('titles.csv'),delimiter=',')
    
    #find all job titles according to titles.csv
    TITLES.append([])
    TITLES.append([])
    TITLES.append([])
    titlesParsed = 0
    for i in titlesData:
        if i[0]!='JOB TITLE':
            TITLES[0].append(i[0])
            TITLES[1].append([])
            TITLES[2].append([])
            titlesFinder = str(i[1])
            fieldsFinder = str(i[2])

            k=0
            while k < titlesFinder.count(";")+1:
                if titlesFinder.find(';') != -1:
                    TITLES[1][titlesParsed].append(titlesFinder[:(titlesFinder.find(";"))])
                    titlesFinder = titlesFinder[(titlesFinder.find(";"))+1:]
                else:
                    TITLES[1][titlesParsed].append(titlesFinder)
                    k=titlesFinder.count(";")+1
                k+=1
            
            k=0
            while k < (fieldsFinder.count(";")+2):
                if fieldsFinder.find(';') != -1:
                    TITLES[2][titlesParsed].append(fieldsFinder[:(fieldsFinder.find(";"))])
                    fieldsFinder = fieldsFinder[(fieldsFinder.find(";"))+1:]
                else:
                    TITLES[2][titlesParsed].append(fieldsFinder)
                    k=fieldsFinder.count(";")+1
                k+=1

            titlesParsed +=1
    

    COMMANDS_LETTERS = "hsdbqml"
    POSTED_AT_HEADER = 8 #TODO find this programatically so that it can be done for other headers too

    #Match local constants to config
    DEBUG = config.DEBUG
    STRICT = config.STRICT
    MUTE = config.MUTE

    #init variables
    nextStep = False
    userField = ""
    
    #read user arguments and react accordingly
    if len(sys.argv)>1:
        for i in sys.argv[1:]:
            if i[0] == "-":
                if i[1] == "-":
                    if i == "--HELP":
                        showHelp()
                    elif i == "--STRICT":
                        STRICT = True 
                    elif i == "--DEBUG":
                        DEBUG = True
                    elif i == "--BROAD":
                        STRICT = False
                    elif i == "--QUIET":
                        DEBUG = False
                    elif i == "--MUTE":
                        MUTE = True
                    elif i == "--LOUD":
                        MUTE = False
                    else:
                        print('command "' + i[2:] + '" not recognised. For a list of commands run python3 main.py --HELP')
                else:    
                    if ("h" in i):
                        showHelp()
                    if ("s" in i):
                        STRICT = True 
                    if ("d" in i):
                        DEBUG = True
                    if ("b" in i):
                        STRICT = False
                    if ("q" in i):
                        DEBUG = False
                    if ("m" in i):
                        MUTE = True
                    if ("l" in i):
                        MUTE = False
                    unknownCommands = ""
                    for character in i[1:]:
                        if (not character in COMMANDS_LETTERS) and (not character in unknownCommands):
                            print('command "-' + character + '" not recognised. For a list of commands run python3 main.py --h')
                            unknownCommands += character

    DEBUG = DEBUG and not MUTE #mute overrides debug messages

    #Debug Messages
    cPrint("Debug mode active.",DEBUG)
    cPrint(("FIELDS: "+str(FIELDS)),DEBUG)
    cPrint(("TITLES: "),DEBUG)
    for i in TITLES:
        cPrint((str(i)),DEBUG)


    #asks user what field they want to work in
    print("Fields in csv:")
    for i in range(0,len(FIELDS),1):
        print(str(i) + "- " + FIELDS[i])
    
    try:
        fieldInt = int(input("Enter integer 0-" + str(len(FIELDS)-1) + " to select field of work:"))
    except:
        fieldInt = 0
    
    try:
        userField = FIELDS[fieldInt]
        nextStep = True
    except:
        nextStep = False

    while not nextStep:
        fieldInt = int(input("Give int in range 0-" + str(len(FIELDS)-1) + ":"))
        try:
            userField = FIELDS[fieldInt]
            nextStep = True
        except:
            nextStep = False

    user_list = []
    with open("./companies.csv","r") as companies_file:
        companies_list = csv.reader(companies_file)
        for row in companies_list:
            if (row[0] != "COMPANY" and userField in row[1]) and ((row[3] == "T") or not STRICT):
                user_list.append((row[0].lower(),(row[0][0].upper() + row[0].lower()[1:])))
    nextStep = False

    #User creates lists of companies to check for job postings
    user_input = ""
    while(not nextStep):
        user_input = input("Input Name of company to add to the list or press ENTER to continue:")
        if(user_input != ""):
            user_list.append((user_input.lower(),(user_input[0].upper() + user_input.lower()[1:])))
            print("Added "+(user_input[0].upper() + user_input.lower()[1:])+" to list")
            nextStep = False
        else:
            nextStep=True

    cPrint("Field: "+userField,DEBUG)

    #get preferred job titles
    print("\nJob Titles in csv for "+userField+":" )
    titlesList = []
    titlesKeywordsList = []
    titleInt = 0
    for i in range(0,len(TITLES[0]),1):
        if userField in TITLES[2][i]:
            titlesList.append(TITLES[0][i])
            titlesKeywordsList.append(TITLES[1][i])
        
    print("0- all")
    for i in range(0,len(titlesList),1):
        print(str(i+1)+"- "+titlesList[i])


    nextStep = False
    while not nextStep:
        try:
            titleInt = int(input("Give int in range 0-" + str(len(titlesList)) + ":"))
        except: 
            print("Invalid Input: defaulting to 'all'")
            titleInt = 0
        try:
            if not titleInt:
                 nextStep = True
                 userTitle = ['*','*']
                 break
            else:
                userTitle = titlesKeywordsList[titleInt-1]
                nextStep = True
        except:
            nextStep = False

    if titleInt:
        cPrint("Title: "+TITLES[0][titleInt-1],DEBUG)
    else:
        cPrint("Title: all",DEBUG)

    # Add or swap companies using their career-page slugs
    greenhouse_boards = user_list
    lever_boards = user_list

    companiesSearched = 0
    all_jobs: list[JobPosting] = []

    cPrint(("Searching through Greenhouse..."),not MUTE)

    for token, name in greenhouse_boards:
        
        try:
            jobs = fetch_greenhouse_jobs(token, userTitle, name)
            cPrint((f"\r[Greenhouse] {name}: fetched {len(jobs)} jobs"),not MUTE)
            all_jobs.extend(jobs)
        except requests.RequestException as err:
            cPrint((f"\r[Greenhouse] Failed for {name}: {err}"),DEBUG)
        companiesSearched += 1
        sys.stdout.write("\rCompanies Searched: " + str(companiesSearched))
        sys.stdout.flush()
        time.sleep(REQUEST_DELAY)  # Polite delay between requests

    companiesSearched = 0
    print("")
    cPrint("Searching through Lever...",not MUTE)

    for slug, name in lever_boards:
        try:
            jobs = fetch_lever_jobs(slug, userTitle, name)
            cPrint(f"\r[Lever] {name}: fetched {len(jobs)} jobs",not MUTE)
            all_jobs.extend(jobs)
        except requests.RequestException as err:
            cPrint(f"\r[Lever] Failed for {name}: {err}",DEBUG)
        companiesSearched += 1
        sys.stdout.write("\rCompanies Searched: " + str(companiesSearched))
        sys.stdout.flush()
        time.sleep(REQUEST_DELAY)

    print(f"\nTotal normalized postings: {len(all_jobs)}")
    save_to_json(all_jobs, "jobs.json")
    save_to_csv(all_jobs, "jobs.csv")
    print("Saved output to jobs.json and jobs.csv")
    
    jobsToPrint = (sortCSV(POSTED_AT_HEADER))
    
    
    PRINT_HEADERS = [(" "*15+"JOB TITLE"+" "*15),(" "*10+"COMPANY"+" "*10),(" "*15+"LOCATION"+" "*15),(" "*10+"POSTED DATE"+" "*10)]
    print("")
    sys.stdout.write(" |")
    for i in PRINT_HEADERS:
        sys.stdout.write("-"*(int(len(i)))+"|")
    sys.stdout.write("\n")
    i=0
    sys.stdout.write(" |")
    for i in PRINT_HEADERS:
        sys.stdout.write(i+"|")
    sys.stdout.write("\n")
    i=0
    sys.stdout.write(" |")
    for i in PRINT_HEADERS:
        sys.stdout.write("-"*(int(len(i)))+"|")
    sys.stdout.write("\n")
    i=0
    for row in jobsToPrint:
        
        if (i<TOP_CHECK+1) & (i>0):
            sys.stdout.write(" |")
            sys.stdout.write(row[3][:35]+" "*(len(PRINT_HEADERS[0])-len(row[3][:35]))+"|")
            sys.stdout.write(row[2][:25]+" "*(len(PRINT_HEADERS[1])-len(row[2][:25]))+"|")
            sys.stdout.write(row[4][:35]+" "*(len(PRINT_HEADERS[2])-len(row[4][:35]))+"|")
            print(row[POSTED_AT_HEADER]+" "*(len(PRINT_HEADERS[3])-len(row[POSTED_AT_HEADER]))+"|")
            i+=1
        elif i<1:
            i+=1
        else:
            break
    i=0
    sys.stdout.write(" |")
    for i in PRINT_HEADERS:
        sys.stdout.write("-"*(int(len(i)))+"|")
    sys.stdout.write("\n")
    print("")


def showHelp():
    """displays the help menu"""
    print("Job Search Tool")
    print("-"*15 + '\n')
    #TODO: Add description for Program
    print("Arguments")
    print("-"*15 + '\n')
    print("-h: [--HELP] show help screen (you know this one)")
    print("-s: [--STRICT] only search companies known to work (much faster but risks missing some listings)")
    print("-b: [--BROAD] search all companies within field (much slower but less likely to miss a listing)")
    print("-d: [--DEBUG] shows all debug messages")
    print("-q: [--QUIET] shows no debug messages (in case DEBUG changed to "+'"True"' +" in config)")
    print("-m: [--MUTE] silences non-essential logs (overrides debug)")
    print("-l: [--LOUD] shows non-essential logs (excludes debug)")
    print("")
    input("press ENTER to continue")
    print("")

def cPrint(text: str,condition: bool):
    """only print if conditions are met.
    Useful for debuggin or for print functions
    that can be turned off.
    """
    if condition:
        print(text)

def sortCSV(sortBy: int):
    """sort jobs data based on given string"""
    jobsData = csv.reader(open('jobs.csv'),delimiter=',')
    jobsData = sorted(jobsData, key=operator.itemgetter(sortBy),reverse=True)
    return jobsData

if __name__ == "__main__":
    main()