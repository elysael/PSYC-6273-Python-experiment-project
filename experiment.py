from psychopy import visual, core, event
from psychopy.hardware import keyboard
import numpy as np
import random as rd
import math
import csv


#setup window and hardware
win = visual.Window(units='pix', color = 'white')
kb = keyboard.Keyboard()
cursorMouse = event.Mouse(win=win, visible=False)
washoutMouse = event.Mouse(win=win, visible=False)

# on-screen instructions
homeText = visual.TextBox(win, text="Move to home poisition.",font_size=18)
cursortargetText = visual.TextBox(win, text="Get cursor straight to the target.",font_size=18)
handtargetText = visual.TextBox(win,text="Get hand straight to the target.",font_size=18, pos=(0, 0))

# visual stimuli (home, cursor, target are circles)
homeposition = visual.Circle(win=win, fillColor= "lightgrey", radius=10)
cursor = visual.Circle(win=win, fillColor= "red", radius=10) #this will be moving/ controlled by participant
washout = visual.Circle(win=win, fillColor= "white", radius=10)
target = visual.Circle(win=win, fillColor = "", lineColor='cadetblue', radius=10, lineWidth=6)

#set up locations that will be the same for all trials:
home_x, home_y = 0, -150
target_x, target_y = 0, 200
reach_distance = target_y - home_y  # = 350
reach_threshold = (reach_distance / 2)  # 1/2 into reach trajectory

#if needed to quit window:
def check_quit():
    if 'q' in event.getKeys(keyList=['q']):
        print("Quitting!")
        win.close()
        core.quit()

# baseline /washout trial (hand and cursor movement are the same)
def aligned():
    target_on = False
    home_on = True
    cursor_on = True
    reached_target = False
    reachDev = None

    while True:
        check_quit()

        if cursor_on:
            mouse_x, mouse_y = cursorMouse.getPos()
            cursor.setPos((mouse_x, mouse_y))
            cursor.draw()

        if home_on:
            homeposition.setPos((home_x, home_y))
            homeposition.draw()

        Hdistance = np.linalg.norm(
            cursorMouse.getPos() - homeposition.getPos()
        )

        if not home_on and not reached_target:
            cursortargetText.draw()
        if home_on and Hdistance > 5:
            homeText.draw()

        if home_on and Hdistance <= 5:
            if reached_target:
                break
            else:
                target_on = True
                home_on = False

        if target_on:
            target.setPos((target_x, target_y))
            target.draw()

        Tdistance = np.linalg.norm(
            cursorMouse.getPos() - target.getPos()
        )

        if target_on and Tdistance <= 5:
            reached_target = True
            home_on = True
            target_on = False

        mouse_x, mouse_y = cursorMouse.getPos()

        distance = math.sqrt(
            (mouse_x - home_x) ** 2 + (mouse_y - home_y) ** 2
        )

        if not reached_target and not home_on and distance >= reach_threshold and reachDev is None:
            reachDev = get_reachDev(mouse_x, mouse_y)

        win.flip()

    return mouse_x, mouse_y, reachDev

    
# rotated trials (cursor rotated x degrees ranging from 15 to 60 degrees) NOTE: positive rotation rotates the cursor to the right of the target

rotations = [15, 20, 30, 45, 60]
rd.shuffle(rotations)

print("Rotation order:", rotations)

def rotated():
    randomROT = rotations.pop(0)
    print("Selected rotation:", randomROT)

    reachDev = None

    for trial in range(1): #this allows you to change how many rotated trials you'd like
        target_on = False
        home_on = True
        cursor_on = True
        reached_target = False

        while True:
            check_quit()

            mouse_x, mouse_y = cursorMouse.getPos()

            relative_x = mouse_x - home_x
            relative_y = mouse_y - home_y

            angle = np.radians(randomROT)     #convert chosen value to angle in degrees

            rotated_x = (
                relative_x * np.cos(angle)    # calculate rotation from hand movement
                - relative_y * np.sin(angle)
            )
            rotated_y = (
                relative_x * np.sin(angle)
                + relative_y * np.cos(angle)
            )

            cursor.setPos((
                rotated_x + home_x,
                rotated_y + home_y
            ))

            if cursor_on:
                cursor.draw()

            if home_on:
                homeposition.setPos((home_x, home_y))
                homeposition.draw()

            Hdistance = np.linalg.norm(
                cursorMouse.getPos() - homeposition.getPos()
            )

            if not home_on and not reached_target:
                cursortargetText.draw()

            if home_on and Hdistance > 5:
                homeText.draw()

            if home_on and Hdistance <= 5:
                if reached_target:
                    break
                else:
                    target_on = True
                    home_on = False

            if target_on:
                target.setPos((target_x, target_y))
                target.draw()

            Tdistance = np.linalg.norm(
                cursor.getPos() - target.getPos()
            )

            if target_on and Tdistance <= 5:
                reached_target = True
                home_on = True
                target_on = False

            distance = np.linalg.norm(
                np.array([mouse_x - home_x, mouse_y - home_y])
            )

            if not reached_target and not home_on and distance >= reach_threshold and reachDev is None:
                reachDev = get_reachDev(mouse_x, mouse_y)

            win.flip()

    return randomROT, mouse_x, mouse_y, reachDev



# make a trial for no cursor reaches. this means participants will be reaching without cursor feedback
def nocursor():
    trial = 0
    n_trials = 1
    target_on = False
    home_on = True
    cursor_on = False
    reached_target = False
    reachDev = None

    while trial < n_trials:
        check_quit()

        mouse_x, mouse_y = cursorMouse.getPos()
        mouse_pos = np.array([mouse_x, mouse_y])

        if home_on:
            homeposition.setPos((home_x, home_y))
            homeposition.draw()

        if not home_on and not reached_target:
            handtargetText.draw()

        Hdistance = np.linalg.norm(
            mouse_pos - homeposition.getPos()
        )

        if home_on and Hdistance > 5:
            homeText.draw() #instruction

        if home_on and Hdistance <= 5:
            target_on = True
            home_on = False

        if target_on:
            target.setPos((target_x, target_y))
            target.draw()

        Tdistance = np.linalg.norm(
            mouse_pos - target.getPos()
        )

        distance = np.linalg.norm(
            np.array([mouse_x - home_x, mouse_y - home_y])
        )

        if not reached_target and not home_on and distance >= reach_threshold and reachDev is None:
            reachDev = get_reachDev(mouse_x, mouse_y)

        if target_on and Tdistance <= 60: #make this distance as large as possible incase there's reach aftereffects
            reached_target = True
            home_on = True
            target_on = False
            trial += 1

        win.flip()

    return mouse_x, mouse_y, reachDev



# function for data input: turn reach dev into degrees
def get_reachDev(mouse_x, mouse_y):

    # calculate movement relative to home position
    relative_x = mouse_x - home_x
    relative_y = mouse_y - home_y

    # straight toward target = 0 degrees
    # right = positive
    # left = negative
    reachDev = math.degrees(math.atan2(relative_x, relative_y))

    return reachDev

# write data file
fname = f'data.csv'
with open(fname, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['trial', 'condition', 'rotation_angle',
                     'mouse_x', 'mouse_y', 'reach_dev'])


# run experiment & put functions together
data = [ ]

def STL():
    print("STL started")
    trial = 0
    ntrials = 4 #total trial number

    while trial < ntrials:

        for block in range(5): #change number in bracket to increase bout #  (1 bout =  4 trials)!

            mouse_x, mouse_y, reachDev = aligned()
            trial += 1
            print("Completed (aligned) Trial:", trial)
            data.append([trial, "aligned", "NA", mouse_x, mouse_y, reachDev])

            randomROT, mouse_x, mouse_y, reachDev = rotated()
            trial += 1
            print("Completed (rotated) Trial Number:", trial)
            data.append([trial, "rotated", randomROT, mouse_x, mouse_y, reachDev])

            mouse_x, mouse_y, reachDev = nocursor()
            trial += 1
            print("Completed (nocursor) Trial Number:", trial)
            data.append([trial, "nocursor", "NA", mouse_x, mouse_y, reachDev])

            mouse_x, mouse_y, reachDev = aligned()
            trial += 1
            print("Completed (washout) Trial:", trial)
            data.append([trial, "aligned", "NA", mouse_x, mouse_y, reachDev])

    return data

STL()

#fill data file
with open(fname, 'a', newline='') as f:
    writer = csv.writer(f)
    writer.writerows(data)

