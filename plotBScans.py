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

FIXED_POWER_SUPPLY_V = 20.8 #New.   Give more accurate voltage on plot.

cwd = os.getcwd()
tz = timezone("EST")
dt = datetime.now(tz)
dtfor = (dt.strftime("%Y_%m_%d_%H-%M-%S"))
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
 
# To show the plot
    bPlot.set_title("Device Bias Scan SN" + dSN)
    bPlot.set_xlabel("Bias (V)")
    bPlot.set_ylabel("Current (Normalized)")
#plt.show() 
    BpltName = "#BScan_SN" + dSN + ".jpg"
    figB.savefig(str(BpltName))
    plt.close()
