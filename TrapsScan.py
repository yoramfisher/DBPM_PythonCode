#!/usr/bin/python
#File: TrapsScan.py
#Inception: 7/15/26
# Purpose - look for evidence of traps or anomolous leakage.
# Description: Fix the Bias voltage at Vb, open shutter, record for 5 min, close shutter, record for 5 min
#   And repeat for Vb in (-20, +20). Expect clean flat pulses, no time drift
#
# There is no plotting routine.  You will need to plot in Excel.

from ast import Global
from venv import create
import serial
import time
import sys
import T4U_read
import RigolDP712
import numpy as np
import matplotlib as plt
import os
import moveAxis
import pandas as pd

USE_PYAUTOGUI = 1
if USE_PYAUTOGUI:
    import pygetwindow as gw
    import pyautogui




#
# Edit values below
#
# Bias Values.  Note that the actual values are (20-v)
startv = 0.79  ##  0 is ~ 20v
endv   = 39.79  ## is ~-20v
stepv  = 5

NUM_OF_CYCLES = 30 #100*2  # Taken at 2 per second. 100 = 50 seconds

path_to_file = 'txts/trscan.txt'


#
# Call this function to click the 'Turn Off' button
# in the X-BEAM App
#         
def ToggleTheShutter():
    while True:
      try:
         # Activate the window (bring it to the foreground)
         window = gw.getWindowsWithTitle("X-BEAM Uility Version 0.92")[0]  # sic
         window.activate()  # Activate the window
         

         # Wait for the window to be active (with a small delay to ensure it's activated)
         time.sleep(1)

         
         # Set coordinate mode to client area
         # pyautogui operates in screen coordinates by default, so we can calculate the client area coordinates relative to the window

         # Move the mouse to the desired coordinates relative to the client area
         window_left, window_top = window.left, window.top
         client_x, client_y = 300,310  # Client area coordinates
         pyautogui.moveTo(window_left + client_x, window_top + client_y)  # Move mouse to the client area position

         # Click at the current mouse position
         pyautogui.click()
         return True

      except Exception as e:
         print(f"Error checking window focus: {e}")
         time.sleep(5)

   
    




# iniFile = ("config/T4UParsPD.ini")
# ini = pd.read_csv(iniFile, header="infer")
# guesscenterX = ini.loc[0,"x"]
# guesscenterY = ini.loc[0,"y"]
# centerZ = 5   #  ini.loc[0,"z"]    Go to a strongly defocussed z pos for Bias scan.
# width = ini.loc[0,"width"]
# N_samples = 100
#N_samples = ini.loc[0,"precision"]


#### mototr SNs need later

#motorX = '80861709'
#motorY = '80861770'
#motorZ = '80861765'
verbose = 0
# def move_motors(x,y):
#    xmotor = moveAxis.setup(motorX)
#    ymotor = moveAxis.setup(motorY)
#    theAxisToMoveSN = motorZ
#    zmotor = moveAxis.setup(theAxisToMoveSN)
#    moveAxis.move(zmotor,centerZ)
#    if verbose:
#         print("X,Y:",  "{:.3f}".format(x), "{:.3f}".format(y) ) 
#    moveAxis.move(xmotor,x)
#    moveAxis.move(ymotor,y)


def ShowHelp():
   print( "Sweep Bias Voltage. At each Bias voltage turn x-rays on/off and record time behavior.")
   print( "  Save output to a file.")
   print ("Usage:")
   print (sys.argv[0])
   print("  Edit this file to change startv, endv, stepv " )
   
   
def createHeader(f):
    """ Save Date Time Gain, and also save a background data set
    """
    import datetime
    now = datetime.datetime.now()   
    f.write ("%" + now.strftime("%Y-%m-%d %H:%M:%S \n"))
    resp = T4U_read.readreg(1)
    f.write("% Deci  {} \n".format(resp))

    resp = T4U_read.readreg(3)
    f.write("% Gain  {} \n".format(resp))
    
    resp = T4U_read.readreg(32)
    f.write("% FWVer  {}.{}.{}.{} \n".format((resp >> 24) & 0x08, \
        (resp >> 16) & 0x08, (resp>>8) & 0x08 , resp & 0x8))
    
    # the next line must be formatted with 5 integers, but contains special information
    f.write("{:.2f} {:.2f} {:.2f} {:.2f} {:.2f} \n".format(startv, endv, stepv, 0,0));


""" v is bias in volts
    sh is boolean shutter status. 1 = Open
"""
def saveToDisk(f, v,sh, vals):
   if f:
      s = "{:.3f} {} {:.3f} {:.3f} {:.3f} {:.3f} \n".\
          format(v, sh, vals[0],vals[1], vals[2], vals[3] )
      f.write( s )
      print( s , end="") # debug info

    
def scan( fname, serialPort):
   """
   fname is file
   serialPort is serial port
   """
   bScanning = True  
   v = startv
   
   while bScanning:
      # set Bias Voltage
      RigolDP712.Rigol_SetVoltage( serialPort, v) 

      for j in range(2):
         r = ToggleTheShutter()  # TOGGLE THE SHUTTER
         time.sleep(5)
         
         start = time.time()
         for i in range(NUM_OF_CYCLES):
            vals = T4U_read.readv()
            time.sleep(0.5)
            saveToDisk(fname, v, 1-j, vals)
         
         end = time.time()

         print( "Elapsed Time: ", end-start)   
         
            
      v += stepv
   
      if (v > endv):
          # we are done
          done = 1
          break


   
#
#
def main(argv):
   print("Hello from Main")
   ###move_motors(guesscenterX,guesscenterY) 
   ser = RigolDP712.Rigol_tryConnect()
   if ser:
      f = open(path_to_file, 'w')
      createHeader( f )
      
      scan( f, ser )
      f.close()
      ser.close()

#
#
#
if __name__ == "__main__":
   if USE_PYAUTOGUI:
      print("The code will now toggle the shutter twice to check. ")
      print(" After you confirm the shutter is closed, press 'c', and then")
      print(" Click on the X-BEAM window to make it active, and do not touch the mouse!")
      r = ToggleTheShutter()
      time.sleep(5)
      while(True):
         if (r):
            r = ToggleTheShutter()
         
         print(" Verify that shutter is now CLOSED.")
         print("Press 'c' to continue or 't' to toggle shutter")
         k = input()
         if k == 't':
            continue
         else:
            break

   #Continue on to main code. Shutter should be closed.      
   argv = sys.argv
   main(argv[1:])
   
