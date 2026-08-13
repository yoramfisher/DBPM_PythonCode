#created 06/14/2022 BWM 
#program to view 4 channels of Bias in loop for manual diamond alignment
# V 2.0  YF 8/13/2026

#########################
import sys
##### from BiasScan import *
from plotRaster import *
from plotHVscan import *
from plotBScans import *
from plotTRScans import plot_TRscan

import numpy as np 
import pandas as pd 


iniFile = ("config/T4UParsPD.ini")
ini = pd.read_csv(iniFile, header="infer")


def main(argv):
    repeat = 0
    bQuery = 1
    if len(argv) >=2:
        
        if argv[0] == "all":
            s1v = ini.loc[0,"s1v"]
            s2v = ini.loc[0,"s2v"]
            plot_Raster(argv[1], s1v)
            plot_Raster(argv[1], s2v)
            plot_Bscan_NN(argv[1])
            plot_HV(argv[1])
            plot_TRscan(argv[1])
            
        elif argv[0] == "2d":
            s1v = ini.loc[0,"s1v"]
            s2v = ini.loc[0,"s2v"]
            plot_Raster(argv[1], s1v)
            plot_Raster(argv[1], s2v)
        elif argv[0] == "bias":
            plot_Bscan(argv[1])
        # New JULY 28 2026 add a nnon-normalized Bias option    
        elif argv[0] == "nnbias":
            plot_Bscan_NN(argv[1])

        # New Aug 4 2026 add a trscan option
        elif argv[0] == "trscan":
            plot_TRscan(argv[1])
    
        elif argv[0] == "line":
            plot_HV(argv[1])
            
        elif argv[0] == "nxy": # Normalized x,y plot ( W I P )
            s1v = ini.loc[0,"s1v"]
            s2v = ini.loc[0,"s2v"]
            plot_Raster_ex(argv[1], s1v)
            
        else: 
            print("!Unrecognized option!")
    else:
        print("USAGE:\n  Type one of: (all, 2d, bias, nnbias, trscan, or line) followed by the serial number.")

#
#
#
if __name__ == "__main__":
   argv = sys.argv
   main(argv[1:])