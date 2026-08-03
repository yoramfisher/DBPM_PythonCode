#!/usr/bin/python
#File: ToggleScan.py
#Inception: 7/29/26
# Purpose - Toggle Bias between two values and look at rate of decay
# 
# 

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


#
# Edit values below
#
# Bias Values.  Note that the actual values are (20-v)
v1 = 10.79  # 20.70 - v1 = 10
v2 = 30.79  # 20.70 - v2 = -10
delay  = 5  # seconds


path_to_file = 'txts/togscan.txt'



def ShowHelp():
   print( "S")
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
    f.write("{:.2f} {:.2f} {:.2f} {:.2f} {:.2f} \n".format(v1, v2, delay, 0,0));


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
   v = [v1,v2]
   
   for k in range(20):
      # set Bias Voltage
     

      for j in range(2):

         RigolDP712.Rigol_SetVoltage( serialPort, v[j] ) 
                  
         start = time.time()
         for i in range(10):
            vals = T4U_read.readv()
            time.sleep(0.5)
            saveToDisk(fname, v[j], 1-j, vals)
         
         end = time.time()
   

   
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
   #Continue on to main code. Shutter should be closed.      
   argv = sys.argv
   main(argv[1:])
   
