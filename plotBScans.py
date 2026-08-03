#!/usr/bin/python

#File: plotDD.py
# 6/15/22
from datetime import datetime
from matplotlib import markers
from pytz import timezone
import matplotlib 
from matplotlib import pyplot as plt
import numpy as np
import os

# YF 7/15/26
# 7/28/2026
# v 2.0 - Add a non-normalized Bias Scan option

FIXED_POWER_SUPPLY_V = 20.78 #New.   Give more accurate voltage on plot.

# Set to true to only plot ChA, otherwise plots Sum of A-D
IS_INTENSITY_MONITOR = True

#CLASSIC DATA. If you use python nnbias sn on bscan data taken before 8/3/26
# it will not subtract the fixed power supply, and show the bias flipped.
# Enable below only if loading older data
CLASSIC_DATA_MODE = False



cwd = os.getcwd()
tz = timezone("EST")
dt = datetime.now(tz)
dtfor = (dt.strftime("%Y_%m_%d_%H-%M-%S"))

"""
   Need to parse tha Gain from the text file
   Return values in units of Amps
"""
def open_file(filepath):
    # 1. Open the file to parse metadata first
    gain_val = -1
    with open(filepath, 'r') as f:
        while True:
            pos = f.tell()          # Store the byte position BEFORE reading the line
            line = f.readline()
            
            if not line:            # End of file reached
                break
                
            clean_line = line.lstrip('%').strip()
            
            if clean_line.startswith("Gain"):
                gain_val = int(clean_line.split()[1])
                
            # Stop as soon as we reach non-comment data
            if not line.startswith('%'):
                f.seek(pos)         # Reset pointer back to start of this data line
                break

        if gain_val>=0:        
            dat = np.loadtxt(f, dtype = float, delimiter = None, skiprows=1) 
            
            

            # 2. Modify ONLY columns 2 through 5 in-place
            # Column 1 (index 0) remains untouched!
            dat[:, 1:] = toCurrent(dat[:, 1:], gain_val)

            # Update columns 2-5 in-place using your function
            # column 1 is bias voltage - does not get converted to A
            return dat
        else:
            return None    

            
    


def plot_Bscan (dSN):
    dat = np.loadtxt((cwd + r"\txts\bscan.txt"), dtype = float, delimiter = None, comments = '%',skiprows = 5,)

    x = (np.array(dat)[:,0] -FIXED_POWER_SUPPLY_V) * -1  # new 7/15/26
    tCounts = (np.array(dat)[:,1] + np.array(dat)[:,2] + np.array(dat)[:,3] + np.array(dat)[:,4])
    fMax =  np.mean(np.abs(tCounts)) + np.std(np.abs(tCounts))
    y = tCounts/fMax
    #y = tCounts/np.max(tCounts) 
    figB = plt.figure()
    bPlot = figB.add_subplot(1,1,1)
    bPlot.plot(x, y, color ="blue")
 

    bPlot.set_title("Bias Scan SN" + dSN)
    bPlot.set_xlabel("Bias (V)")
    bPlot.set_ylabel("Current (Normalized)")
# To show the plot
#plt.show() 
#
    BpltName = "#BScan_SN" + dSN + ".jpg"
    figB.savefig(str(BpltName))
    plt.close()




"""
   pass in "nnbias" on cmd line eg: python plotter.py nnbias 12R
"""
def plot_Bscan_NN (dSN):

    filename = cwd + r"\txts\bscan.txt"
    dat = open_file( filename)
    
    # bscans taken before 8/3/26 need this enabled for plotting
    # normalized scans!
    if CLASSIC_DATA_MODE:
        print("Classic Data Mode is Enabled.")
        x = FIXED_POWER_SUPPLY_V - np.array(dat)[:,0]   # new 7/15/26
    else:    
        x = np.array(dat)[:,0]   # new 8/3/26 The data file is already in correct voltage
       # units. No need to subtract the fixed power supply voltage.

    # test in progress tCounts = (np.array(dat)[:,1] + np.array(dat)[:,2] + np.array(dat)[:,3] + np.array(dat)[:,4])
    A = ( np.array(dat)[:,1] ) * 1e9
    B = ( np.array(dat)[:,2] ) * 1e9
    C = ( np.array(dat)[:,3] ) * 1e9
    D = ( np.array(dat)[:,4] ) * 1e9

    ##fMax =  np.mean(np.abs(tCounts)) + np.std(np.abs(tCounts))

    figB = plt.figure()
    bPlot = figB.add_subplot(1,1,1)

    if IS_INTENSITY_MONITOR:
        bPlot.plot(x, A, color ="red", label="Channel A")    
    else:    
        bPlot.plot(x, A, color ="red", label="Channel A")
        bPlot.plot(x, B, color ="orange", label="Channel B")
        bPlot.plot(x, C, color ="green", label="Channel C")
        bPlot.plot(x, D, color ="blue", label="Channel D")

 

    bPlot.set_title("Device Bias Scan SN" + dSN)
    bPlot.set_xlabel("Bias (V)")
    bPlot.set_ylabel("Current (nA)")
    # Add the legend
    bPlot.legend()

    # Show the plot #
    plt.show() 


    BpltName = "#BScan_SN" + dSN + ".jpg"
    figB.savefig(str(BpltName))
    plt.close()


def toCurrent(counts, range):
    """ Given raw CVounts - return nanoAmps
        range is 0,1,2
    """
    # Resistor values are 5Meg, (5M || 15k) = 14955.13, and (5M || 47) = 46.99955
    kGainResistors = [  5e6, 14955.13, 47, 0 ] # 3 is not valid
    kVREF = 1.50 # Volts
    fcalSlope = 1.0
    fcalOffset = 0
    kMAX_COUNTS = 524288.0

    # 00 = Highest Gain (R = 5M)
    # 01 = Mid Gain (R = 5M || 15k)
    # 10 = Low Gain (R = 5M || 47)

    adcResistor = kGainResistors[ range ]
    maxAmpsPerPixel = kVREF / adcResistor

    f = ( counts / kMAX_COUNTS) * maxAmpsPerPixel
    nA = (f - fcalOffset)/fcalSlope    
    return nA


if __name__ == "__main__":
    print("Start.")
    
    plot_Bscan_NN("12345")
