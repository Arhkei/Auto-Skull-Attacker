import cv2
import pytesseract as tess
import numpy as np
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Key, Controller as KeyboardController
from PIL import Image, ImageGrab
import time

SKULL_LEVEL = 30
MAX_MARCHES = 2

mouse = MouseController()
keyboard = KeyboardController()
searchIcon = (380, 758)
skullIcon = (573, 847)
searchAction = (602,656)
enemyLocation = (1114, 521)
createTroop = (661, 258)
marchAction = (1756, 922)
addSkullLevel = (667, 546)
subtractSkullLevel = (423, 547)
errorConfirmation = (1102, 614)
sleepTime = 1.5
matchThreshold = 0.8

def grabAndProcess(x1, y1, x2, y2):
    img = np.array(ImageGrab.grab(bbox=(x1, y1, x2, y2)))
    grayImage = cgrayImage = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    (_, blackAndWhiteImage) = cv2.threshold(grayImage, 127, 255, cv2.THRESH_BINARY_INV)
    result = tess.image_to_string(blackAndWhiteImage, config="--psm 7 --oem 3 -c tessedit_char_whitelist=0123456789")
    if not result:
        result = "0"
    print("Result:", result)
    return result

def searchImage(imageName):
    foundImage = 0
    screen = np.array(ImageGrab.grab())
    screen_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
    template = cv2.imread(f'images/{imageName}', cv2.IMREAD_GRAYSCALE)
    result = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
    if max_val >= matchThreshold:
        foundImage = (max_loc[0] + template.shape[1] // 2, max_loc[1] + template.shape[0] // 2)
    
    print(imageName, foundImage, max_val)
    '''
    cv2.rectangle(screen, max_loc,(max_loc[0] + template.shape[1], max_loc[1] + template.shape[0]),(0, 255, 0), 2)
    cv2.imshow('Best Match Found', screen)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    '''
    return foundImage

def pointAndClick(coordinates):
    mouse.position = coordinates
    time.sleep(0.1)
    mouse.click(Button.left)
    time.sleep(sleepTime)

def setSkullLevel(difference):
    mouse.position = subtractSkullLevel
    for num in range(difference):
        mouse.click(Button.left)
        time.sleep(0.25)

def attackTroop():
    time.sleep(sleepTime)
    attackAction = searchImage('attackButton.png')
    pointAndClick(attackAction)
    time.sleep(sleepTime)
    stuckCoordinates = searchImage('stuckOnField.png')
    time.sleep(sleepTime)
    if stuckCoordinates:
        pointAndClick(stuckCoordinates)
        time.sleep(3)
        if searchImage('retreat.png'):
            keyboard.press(Key.esc)
            keyboard.release(Key.esc)
            time.sleep(0.1)
            keyboard.press(Key.esc)
            keyboard.release(Key.esc)            
        else:
            marchButton = searchImage('march.png')
            pointAndClick(marchButton)
            time.sleep(2)
            if searchImage('moveError.png') or searchImage('retreat'):
                keyboard.press(Key.esc)
                keyboard.release(Key.esc)
    else:
        pointAndClick(createTroop)
        time.sleep(2)
        pointAndClick(marchAction)
    
def searchAndAttack():
    if searchImage('connectionLost.png'):
        pointAndClick(errorConfirmation)
        time.sleep(10)
        searchAndAttack()
    elif searchImage('connectionLost2.png'):
        pointAndClick(errorConfirmation)
        time.sleep(10)
        searchAndAttack()
    else:
        pointAndClick(searchIcon)
        pointAndClick(skullIcon)
        time.sleep(sleepTime)
        try:
            maxSkull = int(grabAndProcess(734, 537, 777, 564))
        except:
            maxSkull = 30
        skullDifference = maxSkull - SKULL_LEVEL
        setSkullLevel(skullDifference)
        pointAndClick(searchAction)
        time.sleep(sleepTime)
        if searchImage('searchError.png'):
            pointAndClick(errorConfirmation)
            time.sleep(sleepTime)
            searchAndAttack()
        else:
            pointAndClick(enemyLocation)
            if searchImage('playerBase.png') or searchImage('emptyLand.png'):
                keyboard.press(Key.esc)
                keyboard.release(Key.esc)
                searchAndAttack()
            else:
                attackTroop()
 

searchAndAttack()
time.sleep(3)
while True:
    try:
        processedResult = int(grabAndProcess(1761,295,1851,321)[0])
        if processedResult != MAX_MARCHES or processedResult == "":
            searchAndAttack()
            time.sleep(sleepTime)
        else:
            time.sleep(5)
    except:
        time.sleep(5)
