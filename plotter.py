#created 06/14/2022 BWM 
#program to view 4 channels of Bias in loop for manual diamond alignment
#########################
import sys
from BiasScan import *
from plotRaster import *
from plotHVscan import *
from plotBScans import *
import numpy as np 
import pandas as pd 



def main(argv):
    repeat = 0
    bQuery = 1
    if len(argv) >=2:
        
        if argv[0] == "all":
            plot_Raster(argv[1], T4UparsPD[4])
            plot_Raster(argv[1], T4Upars[5])
            plot_Bscan(argv[1])
            plot_HV(argv[1])
        elif argv [0] == "2d":
            plot_Raster(argv[1], T4UparsPD[4])
            plot_Raster(argv[1], T4UparsPD[5])
        elif argv [0] == "bias":
            plot_Bscan(argv[1])
        # New JULY 28 2026 add a nnon-normalized Bias option    
        elif argv [0] == "nnbias":
            plot_Bscan_NN(argv[1])
    
        elif argv [0] == "line":
            plot_HV(argv[1])
        else: 
            print("!Unrecognized option!")
    else:
        print("USAGE:\n  Type one of: (all, 2d, bias, nnbias, or line) followed by the serial number.")

#
#
#
if __name__ == "__main__":
   argv = sys.argv
   main(argv[1:])