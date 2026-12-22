#!/usr/bin/python

#File: plotTRScans.py
# Version History
# v1.0 04AUG2026 Spawned from plotBScans.py
#
from datetime import datetime
from matplotlib import markers
from pytz import timezone
import matplotlib 
from matplotlib import pyplot as plt
import numpy as np
import os


FIXED_POWER_SUPPLY_V = 20.79 #New.   Give more accurate voltage on plot.

# Set to true to only plot ChA, otherwise plots Sum of A-D
IS_INTENSITY_MONITOR = False

#CLASSIC DATA. If you use python nnbias sn on bscan data taken before 8/3/26
# it will not subtract the fixed power supply, and show the bias flipped.
# Enable below only if loading older data
CLASSIC_DATA_MODE = False
VERBOSE=True

DATA_PER_SECOND = 2 # 2 is 2 Hz caq rate.
#
#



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

            
    

"""
 File format is BiasV ShutterStat A  B  C  D
 
"""
def plot_TRscan (dSN):
    dat = np.loadtxt((cwd + r"\txts\trscan.txt"), dtype = float, delimiter = None, comments = '%',skiprows = 5,)

    bias_voltage = FIXED_POWER_SUPPLY_V - np.array(dat)[:,0] 
    if VERBOSE:
        print("Reading input file: " + cwd + r"\txts\trscan.txt" )
        print(f"  Bias Voltage: {sorted(set(bias_voltage))}")    
        if IS_INTENSITY_MONITOR:
            print("Intensity Monitor Mode! Only plotting CHA")          
    
    x = np.arange(len(dat))  / DATA_PER_SECOND

    shut = np.array(dat)[:,1]
    tCounts = (np.array(dat)[:,2] + np.array(dat)[:,3] + np.array(dat)[:,4] + np.array(dat)[:,5])
    if IS_INTENSITY_MONITOR:
        tCounts = np.array(dat)[:,2] 
    else:
        tCounts = (np.array(dat)[:,2] + np.array(dat)[:,3] + np.array(dat)[:,4] + np.array(dat)[:,5])
    ## fMax =  np.mean(np.abs(tCounts)) + np.std(np.abs(tCounts))
    y = tCounts  ## /fMax
    #y = tCounts/np.max(tCounts) 
    
    
    
    if 1:
        # --- 1. Identify Continuous Blocks of 1s and 0s ---
        # Find indices where the shutter state changes
        change_points = np.where(np.diff(shut) != 0)[0] + 1
        # Include start (0) and end boundary
        split_indices = np.concatenate(([0], change_points, [len(shut)]))

        # --- 2. Create Plot and Add Background Shading ---
        fig, ax = plt.subplots(figsize=(10, 5))

        # Plot the main signal line
        ax.plot(x,y, color="black", linewidth=2, label="Signal", zorder=3)

        # Loop through contiguous segments and shade them
        for i in range(len(split_indices) - 1):
            start_idx = split_indices[i]
            end_idx = split_indices[i + 1] - 1
            
            state = shut[start_idx]
            
            # Define start and end x-coordinates for the span
            x_start = x[start_idx]
            # For a continuous region, extend slightly to the next point if available
            x_end = x[end_idx + 1] if end_idx + 1 < len(x) else x[end_idx]
            
            # Choose color based on shutter state (1 vs 0)
            color = "darkblue" if state == 1 else "lightblue"
            
            # Add vertical span with transparency (alpha)
            ax.axvspan(x_start, x_end, color=color, alpha=0.3, zorder=1)

        # --- Formatting ---
        ax.set_ylabel("Signal (Counts)")
        ax.set_xlabel("Time  (s)")
        ax.set_title("Trap Scan. Vary Bias and Open/Close the Shutter")

        label1 = "Shutter Open"
        label2 = "Shutter Closed"
        if oops_they_are_flipped:
            label1 = "Shutter Closed"
            label2 = "Shutter Open" 
            
        # Optional: Custom Legend
        from matplotlib.patches import Patch
        legend_elements = [
            ax.get_lines()[0],
            Patch(facecolor="darkblue", alpha=0.3, label=label1),
            Patch(facecolor="lightblue", alpha=0.3, label=label2)
        ]
        ax.legend(handles=legend_elements, loc="upper right")



        
        # Top Axis for Bias Voltage
        secax = ax.secondary_xaxis('top')
        # Pick where ticks should go (e.g., matching x positions)
                
         # If shutter starts at 0: split_indices[1::2] gives indices where shutter switches to 1
        # Include 0 at the start if you also want the initial voltage labeled
        tick_indices = split_indices[:-1:2]  # Adjust step/start index based on initial shutter state


        secax.set_xticks(x[tick_indices])
        secax.set_xticklabels([f"{round(bias_voltage[i])} V" for i in tick_indices])
        secax.set_xlabel("Bias Voltage")
        
        # Remove padding on the x-axis (x margin = 0)
        ax.margins(x=0)
        
        # Automatically adjust subplot padding
        plt.tight_layout()
        
        BpltName = "#TRScan_SN" + dSN + ".jpg"
        plt.savefig(str(BpltName))
        print(f"Saved File: {BpltName} ")
        
        #
        plt.show()
        #
        
        plt.close()

    else:
        figB = plt.figure()
        bPlot = figB.add_subplot(1,1,1)
        bPlot.plot(y, color ="blue")
    

        bPlot.set_title("Trap Scan SN" + dSN)
        bPlot.set_xlabel("Time")
        bPlot.set_ylabel("Counts")
        # To show the plot
        plt.show() 
        #
        BpltName = "#TRScan_SN" + dSN + ".jpg"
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
    oops_they_are_flipped = True
        
    plot_TRscan("12345")
