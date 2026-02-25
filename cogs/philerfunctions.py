import json
import discord
from random import randrange, choice
import string



def getUserValues(user):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    

    for username in data:
        if username["userid"] == user:
            return username
    
    return None

def pingToID(user):
    user = user.replace("<","")
    user = user.replace(">","")
    user = user.replace("@","")
    return int(user)


def replaceUserValue(user, aspect, value):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for profile in data:
        if profile["userid"] == user:
            profile[aspect] = value
            break
    
    with open("userdata.json", "w") as f:
        json.dump(data, f, indent=5)

def appendToData(profile):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
        data.append(profile)
    
    with open("userdata.json", "w") as f:
        json.dump(data, f, indent=5)

def readData(aspect, profile):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for user in data:
        if user[aspect] == profile:
            return user
    
    return None

def addCrystals(user, amount: int):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for profile in data:
        if profile["userid"] == user:
            profile["crystals"] += amount
            print(f'Added {amount} crystals to {profile["discordname"]}')
            break
    
    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)

def subtractCrystals(user, amount: int):
    addCrystals(user, -amount)

def setCrystals(user, amount: int):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for profile in data:
        if profile["userid"] == user:
            profile["crystals"] = amount
            print(f'Set {amount} crystals to {profile["discordname"]}')
            break
    
    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)

def readInventoryItem(profile, item):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for x in data:
        if x["userid"] == profile:
            inv = x["inventory"]
            print(inv)
            return inv[item]


def addInventoryItem(profile, item, amount):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for x in data:
        if x["userid"] == profile:
            inv = x["inventory"]
            inv[item] += amount
            print("added items")
            break
    
    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)


def removeInventoryItem(profile, item, amount):
    with open("userdata.json", "r") as f:
        data = json.load(f)
    
    for x in data:
        if x["userid"] == profile:
            inv = x["inventory"]
            inv[item] -= amount
            print("added items")
            break
    
    with open("userdata.json", "w") as fa:
        json.dump(data, fa, indent=5)

def generateCode(value):


    randomlength = randrange(10, 21)

    letters = string.ascii_letters
    letters += "123456789"

    code = ''
    for x in range(randomlength):
        letter = choice(letters)
        code += letter
    
    information = {"code": code,
                    "value": value}
    
    with open ('redeems.json', 'r') as f:
        data = json.load(f)
        data.append(information)
    
    with open ('redeems.json', 'w') as f:
        json.dump(data, f, indent=3)
    
    return code


