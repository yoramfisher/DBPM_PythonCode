from datetime import datetime
from pytz import timezone
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import griddata
import os
import sys


#
#  GLOBALS
#

VERBOSE=True
MAX_CLIP_VAL = 1.0
SHOW_THE_STREETS = 0
CHAN1_ONLY = False
FIXED_POWER_SUPPLY_V = 20.79 #New.   Give more accurate voltage on plot.
# If you are using older raster data when we used to use 0 and 40v, then you can temporarily change
# this variable to 20, such that 0 maps to +20 and 40 maps to -20 as it used to.
# Going forward, we use 0.79 and 39.79 which maps to exacty +20 and -20 respectively.

tz = timezone("EST")
dt = datetime.now(tz)
dtfor = (dt.strftime("%Y_%m_%d_%H-%M-%S"))

cwd = os.getcwd() + "\\txts\\"   # Yf New 4/11/25


def plot_Raster(dSN,volts, tMax=None, filepath = None):
    global cwd

    if filepath:
        cwd = filepath + "\\"
        
    f = np.loadtxt(cwd + "raster"+ str(volts) +".txt", dtype = float,comments="%", delimiter=None, skiprows = 5)

    if CHAN1_ONLY:
        Ztot =  np.abs(np.array(f[:,2])  )
        #Ztot =  -1*np.array(f[:,2])  
        #Ztot =  1+ np.sign(np.array(f[:,2]) )
        Zmax = (np.array(f[:,2])) # np.max(Ztot)
        # tMax = -Zmax # noralize to ch2 only


    else:

        Ztot =  np.abs((np.array(f[:,2]) + np.array(f[:,3]) + np.array(f[:,4]) + np.array(f[:,5])))
        Zmax = (np.array(f[:,2]) + np.array(f[:,3]) + np.array(f[:,4]) + np.array(f[:,5])) # np.max(Ztot)

# Load data from CSV
#dat = np.genfromtxt(r"raster.txt", dtype = float,comments="%", delimiter=None)
    fMax = np.max(np.abs(f[:,2:5]))
    if tMax is not  None:
        fMax = tMax


    X_dat = f[:,0]-np.min(f[:,0])
    Y_dat = f[:,1]-np.min(f[:,1])
    Z_dat = Ztot/fMax

    if SHOW_THE_STREETS:
        from matplotlib.colors import LinearSegmentedColormap
  
        A = np.array(f[:,2]) 
        B = np.array(f[:,3]) 
        C = np.array(f[:,4]) 
        D = np.array(f[:,5]) 
        xx = abs(((C+D)-(A+B))/fMax)
        yy = abs(((A+D)-(B+C))/fMax)
        Z_dat = (xx  + yy) / 2.0
  
     
    
# Convert from pandas dataframes to numpy arrays
    X, Y, Z, = np.array([]), np.array([]), np.array([])
    for i in range(len(X_dat)):
        X = np.append(X, X_dat[i])
        Y = np.append(Y, Y_dat[i])
        Z = np.append(Z, Z_dat[i])

# create x-y points to be used in heatmap
    xi = np.linspace(X.min(), X.max(), 1000)
    yi = np.linspace(Y.min(), Y.max(), 1000)

    
     
# Interpolate for plotting
    zi = griddata((X, Y), Z, (xi[None,:], yi[:,None]), method='cubic')

# clip zi
    zic = np.clip(zi, a_min = 0, a_max = MAX_CLIP_VAL)

    if SHOW_THE_STREETS:

        plt.contourf(xi, yi, zi, 15, cmap=plt.cm.viridis )
        cbar = plt.colorbar()
        plt.show()

        return

    

# I control the range of my colorbar by removing data 
# outside of my range of interest
    # zmin = 0
    # zmax = 1
    # zi[(zi<zmin) | (zi>zmax)] = None
    # #figR = plt.figure()
    # #rPlot = figR.add_subplot(1,1,1)
    
#plt.zlabel("Intensity (Normalized)")
#plt.show() 
#
#
#
#
# Create the contour plot
    # The 40 volt supply is negative. Setting it to 0, result in +20v across the sensor
    # Setting it to "40", results in -20V across the sensor. 
    actVolts =  (float(volts) - 20) * (-1) 
    ##plt.contourf(xi, yi, zi, 15, cmap=plt.cm.viridis, robust = True)
    #plt.contourf(xi, yi, zi, 15, cmap=plt.cm.viridis, vmin=0, vmax=MAX_CLIP_VAL, extend='neither')
    plt.contourf(xi, yi, zic, 15, cmap=plt.cm.viridis )
    cbar = plt.colorbar()
    cbar.set_label('Intensity (Normalized)', rotation=90) 
    plt.title ("Device SN" + dSN + " " + str(actVolts) +" 2D scan")
    plt.xlabel ("Position (mm)")
    plt.ylabel ("Position (mm)")

    rpltName = "#RasterScan_SN" + dSN +"_" + str(actVolts) + ".jpg"
    plt.savefig(str(rpltName))


    

    plt.show()
    plt.close()
    return fMax




#
#   Compute the (x,y) position of each point and plot it on a x-y plot
#
def plot_Raster_ex(dSN,volts, tMax=None, filepath = None):
    
    if filepath:
        cwd = filepath + "\\"
            
           
    
    f = np.loadtxt(cwd + "raster"+ str(volts) +".txt", dtype = float,comments="%", delimiter=None, skiprows = 5)


    if VERBOSE:
        print(len(f))
    
    # normal
         
    A = np.array(f[:,2]) 
    B = np.array(f[:,3]) 
    C = np.array(f[:,4]) 
    D = np.array(f[:,5]) 
    
    
    # whackadoodle channel order
    A = np.array(f[:,2]) 
    B = np.array(f[:,4]) 
    C = np.array(f[:,3]) 
    D = np.array(f[:,5]) 
        
    # motor positions
    mx= np.array(f[:,0])
    my= np.array(f[:,1])
  
 
    sum = (A + B + C + D )

    # If any channel is at noise level, position info is not useful.    
    # Define your threshold
    threshold = 800.0

    # Mask requires ALL 4 channels to be above noise level
    valid_mask = (abs(A) > threshold) & (abs(B) > threshold) & (abs(C) > threshold) & (abs(D) > threshold)

    with np.errstate(divide='ignore', invalid='ignore'):
        # Substitute 1.0 where invalid to avoid division by zero
        safe_sum = np.where(valid_mask, sum, 1.0)
        
        # Calculate position only where valid_mask is True; otherwise set to 0.0 (or np.nan)
        xx = np.where(valid_mask, -((A + D) - (B + C)) / safe_sum, np.nan)
        yy = np.where(valid_mask, -((A + B) - (C + D)) / safe_sum, np.nan)
        
                
 


    plt.plot(xx,yy)
    plt.xlim(-1,1)
    plt.ylim(-1,1)
    #plt.plot(mx,my)
    actVolts =  (float(volts) - 20) * (-1) 
    plt.title ("Device SN" + dSN + " " + str(actVolts) +" 2D scan")
    plt.suptitle(cwd)
    plt.show()

    return

    



if __name__ == "__main__":
    bias1 = 40.0
    bias2 = 0.0
    snum = 0
    if len(sys.argv) == 1:
        snum = "test"
        bias1 = 40.0
        bias2 = 0.0
  
        
        filepath =r"z:\PRODUCTS\DBPM\W401_APS_Matt_Highland\SN #10\Plots and Raw data\Round 2" # nice
        filepath =r"z:\PRODUCTS\DBPM\W401_APS_Matt_Highland\SN #10\Plots and Raw data" # nice
        filepath =r"z:\PRODUCTS\DBPM\M407_1_UHV\M407_1_UHV_SN11_ANL_1496\SydorOnly\TestData"
        filepath =r"z:\PRODUCTS\DBPM\M402\M402_SN020_ANSTO\SydorOnly\TestData"
        filepath =r"z:\PRODUCTS\DBPM\M402\M402_SN020_Oxford\20221018_T4U_Scan_Data_M402_SN020_DP120"
        
        
        # z:\PRODUCTS\DBPM\M402\M402_SN019\Round 2\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M402\M402_SN019\M402 SN_019 Sent to customer\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M402\M402_SN019\Round 2\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M402\M402_SN019\M402 SN_019 Sent to customer\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M105V\M105V_SN013\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M105V\M105V_SN013\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M404UHV\M404UHV_SN014\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M404UHV\M404UHV_SN014\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M405UHV\SN023\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M405UHV\SN023\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M405UHV\SN022\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M405UHV\SN022\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M407UHV\M407_SN13\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M407UHV\M407_SN13\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M105UHV\M105UHV_SN13\Round 2\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M105UHV\M105UHV_SN13\Round 2\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M407_1_UHV\M407_1_UHV_SN12\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M407_1_UHV\M407_1_UHV_SN12\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M105UHV\M105UHV_SN13\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M105UHV\M105UHV_SN13\SydorOnly\TestData\
        # z:\PRODUCTS\DBPM\M402\M402_SN020_Oxford\20221018_T4U_Scan_Data_M402_SN020_DP120\
        # z:\PRODUCTS\DBPM\M402\M402_SN020_Oxford\20221018_T4U_Scan_Data_M402_SN020_DP120\

        
        # plot_Raster(snum,bias1, filepath = filepath)# "Positive" Bias
        # plot_Raster(snum,bias2, filepath = filepath)# "Positive" Bias
        # plot_Raster_ex(snum,bias1, filepath=filepath)# "Neg" Bias
        # plot_Raster_ex(snum,bias2, filepath=filepath)# "Positive" Bias
        
        sys.exit()


    if len( sys.argv) >= 2:
        snum = sys.argv[1]

    if snum == 0:
        print("Usage: plotRaster.py <sernum>")
        sys.exit(-1)


    # YF Swap the two for #1491
    if 1: # swap
        fmax = plot_Raster(snum,bias1) # "Negative" Bias
        plot_Raster(snum,bias2, fmax)# "Positive" Bias
    else:
        fmax = plot_Raster(snum,bias2) # "Positive" Bias
        plot_Raster(snum,bias1, fmax)# "Negative" Bias
    


    
