#!/usr/bin/env python
import os
import sys
import time
import ctypes
import threading
from ctypes.util import find_library

import firebase_admin
from firebase_admin import credentials
from firebase_admin import db

# The service-account key is NEVER stored in this repo.
# Point this env var at the JSON key file kept outside the project folder:
#   export GOOGLE_APPLICATION_CREDENTIALS="$HOME/.secrets/firebase-key.json"
key_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
if not key_path or not os.path.isfile(key_path):
    sys.exit("Set GOOGLE_APPLICATION_CREDENTIALS to the path of your Firebase service-account key file.")
cred = credentials.Certificate(key_path)

# Initialize the app with a None auth variable, limiting the server's access
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://uist-d09df-default-rtdb.firebaseio.com/',
    'databaseAuthVariableOverride': None
})

ref = db.reference('/')

CFArrayRef = ctypes.c_void_p
CFMutableArrayRef = ctypes.c_void_p
CFIndex = ctypes.c_long

MultitouchSupport = ctypes.CDLL("/System/Library/PrivateFrameworks/MultitouchSupport.framework/MultitouchSupport")

CFArrayGetCount = MultitouchSupport.CFArrayGetCount
CFArrayGetCount.argtypes = [CFArrayRef]
CFArrayGetCount.restype = CFIndex

CFArrayGetValueAtIndex = MultitouchSupport.CFArrayGetValueAtIndex
CFArrayGetValueAtIndex.argtypes = [CFArrayRef, CFIndex]
CFArrayGetValueAtIndex.restype = ctypes.c_void_p

MTDeviceCreateList = MultitouchSupport.MTDeviceCreateList
MTDeviceCreateList.argtypes = []
MTDeviceCreateList.restype = CFMutableArrayRef

class MTPoint(ctypes.Structure):
    _fields_ = [("x", ctypes.c_float),
                ("y", ctypes.c_float)]

class MTVector(ctypes.Structure):
    _fields_ = [("position", MTPoint),
                ("velocity", MTPoint)]

class MTData(ctypes.Structure):
    _fields_ = [
      ("frame", ctypes.c_int),
      ("timestamp", ctypes.c_double),
      ("identifier", ctypes.c_int),
      ("state", ctypes.c_int),
      ("unknown1", ctypes.c_int),
      ("unknown2", ctypes.c_int),
      ("normalized", MTVector),  # normalized position and vector of the touch (0.0 to 1.0)
      ("size", ctypes.c_float),  # the value in correlation with "shunt current"
      ("unknown3", ctypes.c_int),
      ("angle", ctypes.c_float),
      ("major_axis", ctypes.c_float),
      ("minor_axis", ctypes.c_float),
      ("unknown4", MTVector),
      ("unknown5_1", ctypes.c_int),
      ("unknown5_2", ctypes.c_int),
      ("unknown6", ctypes.c_float),
    ]

MTDataRef = ctypes.POINTER(MTData)

MTContactCallbackFunction = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, MTDataRef,
    ctypes.c_int, ctypes.c_double, ctypes.c_int)

MTDeviceRef = ctypes.c_void_p

MTRegisterContactFrameCallback = MultitouchSupport.MTRegisterContactFrameCallback
MTRegisterContactFrameCallback.argtypes = [MTDeviceRef, MTContactCallbackFunction]
MTRegisterContactFrameCallback.restype = None

MTDeviceStart = MultitouchSupport.MTDeviceStart
MTDeviceStart.argtypes = [MTDeviceRef, ctypes.c_int]
MTDeviceStart.restype = None


@MTContactCallbackFunction
def my_callback(device, data_ptr, n_fingers, timestamp, frame):
    # data = data_ptr[0]
    # print(frame)
    arrX = list()
    arrY = list()
    
    s = {
    "TOP" : {
        "ix" : {"x1": 0.46, "x2": 0.48, "y1": 0.54, "y2": 0.57},
        "pa" : {"x1": 0.53, "x2": 0.54, "y1": 0.40, "y2": 0.43},
        "id" : {"x1": 0.63, "x2": 0.66, "y1": 0.37, "y2": 0.42}
    },
    "FRONT" : {
        "ix" : {"x1": 0.50, "x2": 0.51, "y1": 0.26, "y2": 0.31},
        "pa" : {"x1": 0.64, "x2": 0.65, "y1": 0.25, "y2": 0.27},
        "id" : {"x1": 0.56, "x2": 0.57, "y1": 0.25, "y2": 0.26}
    },
    "BACK" : {
        "ix" : {"x1": 0.48, "x2": 0.49, "y1": 0.73, "y2": 0.74},
        "pa" : {"x1": 0.35, "x2": 0.36, "y1": 0.73, "y2": 0.74},
        "id" : {"x1": 0.43, "x2": 0.44, "y1": 0.73, "y2": 0.74}
    },
    "LEFT" : {
        "ix" : {"x1": 0.35, "x2": 0.36, "y1": 0.49, "y2": 0.50},
        "pa" : {"x1": 0.34, "x2": 0.35, "y1": 0.27, "y2": 0.28},
        "id" : {"x1": 0.35, "x2": 0.36, "y1": 0.37, "y2": 0.38}
    },
    "RIGHT" : {
        "ix" : {"x1": 0.64, "x2": 0.65, "y1": 0.49, "y2": 0.50},
        "pa" : {"x1": 0.65, "x2": 0.66, "y1": 0.71, "y2": 0.73},
        "id" : {"x1": 0.64, "x2": 0.65, "y1": 0.60, "y2": 0.62}
    }
}

    tobesent = {
        "TOP" : {"moduleL1": "Null", "sizeL1": -1.0, "moduleL2": "Null", "sizeL2": -1.0},
        "FRONT" : {"moduleL1": "Null", "sizeL1": -1.0, "moduleL2": "Null", "sizeL2": -1.0},
        "BACK" : {"moduleL1": "Null", "sizeL1": -1.0, "moduleL2": "Null", "sizeL2": -1.0},
        "LEFT" : {"moduleL1": "Null", "sizeL1": -1.0, "moduleL2": "Null", "sizeL2": -1.0},
        "RIGHT" : {"moduleL1": "Null", "sizeL1": -1.0, "moduleL2": "Null", "sizeL2": -1.0}    
    }



    for i in range(n_fingers):
        # print(timestamp)
        data = data_ptr[i]
        d = "pos_x=%.2f, pos_y=%.2f, angle=%.3f, major_axis=%.2f, minor_axis=%.2f, size=%.6f" % (data.normalized.position.x,
                                data.normalized.position.y,
                                data.angle,
                                data.major_axis,
                                data.minor_axis,
								data.size)
        print("%d: %s" % (i, d)) 
        # print(n_fingers)
        arrX.append(data.normalized.position.x)
        arrY.append(data.normalized.position.y)

    face = ""
    moduleL1 = ""
    moduleL2 = ""
    sizeL1 = -1
    sizeL2 = -1
    for i in range(n_fingers):
        if (arrX[i]>=s["TOP"]["ix"]["x1"] and arrX[i]<=s["TOP"]["ix"]["x2"]) and (arrY[i]>=s["TOP"]["ix"]["y1"] and arrY[i]<=s["TOP"]["ix"]["y2"]): #TOP 
            face = "TOP"
            sizeL1 =  data_ptr[i].size 
            for j in range(n_fingers):
                if(j!=i):
                    if (arrX[j]>=s["TOP"]["pa"]["x1"] and arrX[j]<=s["TOP"]["pa"]["x2"]) and (arrY[j]>=s["TOP"]["pa"]["y1"] and arrY[j]<=s["TOP"]["pa"]["y2"]): #TOPPASS 
                        sizeL2 = data_ptr[j].size         
                    if (arrX[j]>=s["TOP"]["id"]["x1"] and arrX[j]<=s["TOP"]["id"]["x2"]) and (arrY[j]>=s["TOP"]["id"]["y1"] and arrY[j]<=s["TOP"]["id"]["y2"]): #TOPIDENTITY
                        # if(data_ptr[j].size >=SOMETHING and data_ptr[j].size <=SOMETHING):
                        moduleL1 = "slider" 
                        moduleL2 = "slider"
        
        if (arrX[i]>=s["FRONT"]["ix"]["x1"] and arrX[i]<=s["FRONT"]["ix"]["x2"]) and (arrY[i]>=s["FRONT"]["ix"]["y1"] and arrY[i]<=s["FRONT"]["ix"]["y2"]): #FRONT 
            face = "FRONT"
            sizeL1 =  data_ptr[i].size 
            for j in range(n_fingers):
                if(j!=i):
                    if (arrX[j]>=s["FRONT"]["pa"]["x1"] and arrX[j]<=s["FRONT"]["pa"]["x2"]) and (arrY[j]>=s["FRONT"]["pa"]["y1"] and arrY[j]<=s["FRONT"]["pa"]["y2"]): #FRONTPASS 
                        sizeL2 = data_ptr[j].size         
                    if (arrX[j]>=s["FRONT"]["id"]["x1"] and arrX[j]<=s["FRONT"]["id"]["x2"]) and (arrY[j]>=s["FRONT"]["id"]["y1"] and arrY[j]<=s["FRONT"]["id"]["y2"]): #FRONTIDENTITY
                        # if(data_ptr[j].size >=SOMETHING and data_ptr[j].size <=SOMETHING):
                        moduleL1 = "slider" 
                        moduleL2 = "slider"

        if (arrX[i]>=s["BACK"]["ix"]["x1"] and arrX[i]<=s["BACK"]["ix"]["x2"]) and (arrY[i]>=s["BACK"]["ix"]["y1"] and arrY[i]<=s["BACK"]["ix"]["y2"]): #BACK 
            face = "BACK"
            sizeL1 =  data_ptr[i].size 
            for j in range(n_fingers):
                if(j!=i):
                    if (arrX[j]>=s["BACK"]["pa"]["x1"] and arrX[j]<=s["BACK"]["pa"]["x2"]) and (arrY[j]>=s["BACK"]["pa"]["y1"] and arrY[j]<=s["BACK"]["pa"]["y2"]): #BACKPASS 
                        sizeL2 = data_ptr[j].size         
                    if (arrX[j]>=s["BACK"]["id"]["x1"] and arrX[j]<=s["BACK"]["id"]["x2"]) and (arrY[j]>=s["BACK"]["id"]["y1"] and arrY[j]<=s["BACK"]["id"]["y2"]): #BACKIDENTITY
                        # if(data_ptr[j].size >=SOMETHING and data_ptr[j].size <=SOMETHING):
                        moduleL1 = "slider" 
                        moduleL2 = "slider"

        if (arrX[i]>=s["LEFT"]["ix"]["x1"] and arrX[i]<=s["LEFT"]["ix"]["x2"]) and (arrY[i]>=s["LEFT"]["ix"]["y1"] and arrY[i]<=s["LEFT"]["ix"]["y2"]): #LEFT 
            face = "LEFT"
            sizeL1 =  data_ptr[i].size 
            for j in range(n_fingers):
                if(j!=i):
                    if (arrX[j]>=s["LEFT"]["pa"]["x1"] and arrX[j]<=s["LEFT"]["pa"]["x2"]) and (arrY[j]>=s["LEFT"]["pa"]["y1"] and arrY[j]<=s["LEFT"]["pa"]["y2"]): #LEFTPASS 
                        sizeL2 = data_ptr[j].size         
                    if (arrX[j]>=s["LEFT"]["id"]["x1"] and arrX[j]<=s["LEFT"]["id"]["x2"]) and (arrY[j]>=s["LEFT"]["id"]["y1"] and arrY[j]<=s["LEFT"]["id"]["y2"]): #LEFTIDENTITY
                        # if(data_ptr[j].size >=SOMETHING and data_ptr[j].size <=SOMETHING):
                        moduleL1 = "slider" 
                        moduleL2 = "slider"

        if (arrX[i]>=s["RIGHT"]["ix"]["x1"] and arrX[i]<=s["RIGHT"]["ix"]["x2"]) and (arrY[i]>=s["RIGHT"]["ix"]["y1"] and arrY[i]<=s["RIGHT"]["ix"]["y2"]): #RIGHT 
            face = "RIGHT"
            sizeL1 =  data_ptr[i].size 
            for j in range(n_fingers):
                if(j!=i):
                    if (arrX[j]>=s["RIGHT"]["pa"]["x1"] and arrX[j]<=s["RIGHT"]["pa"]["x2"]) and (arrY[j]>=s["RIGHT"]["pa"]["y1"] and arrY[j]<=s["RIGHT"]["pa"]["y2"]): #RIGHTPASS 
                        sizeL2 = data_ptr[j].size         
                    if (arrX[j]>=s["RIGHT"]["id"]["x1"] and arrX[j]<=s["RIGHT"]["id"]["x2"]) and (arrY[j]>=s["RIGHT"]["id"]["y1"] and arrY[j]<=s["RIGHT"]["id"]["y2"]): #RIGHTIDENTITY
                        # if(data_ptr[j].size >=SOMETHING and data_ptr[j].size <=SOMETHING):
                        moduleL1 = "slider" 
                        moduleL2 = "slider"
                        
    if(face ==""):
        return 0
    tobesent[face]["moduleL1"] = moduleL1
    tobesent[face]["sizeL1"] = sizeL1
    tobesent[face]["moduleL2"] = moduleL2
    tobesent[face]["sizeL2"] = sizeL2
    print(tobesent)
    if frame % 30 == 0:
        ref.update(tobesent)

        
    return 0
    
devices = MultitouchSupport.MTDeviceCreateList()
num_devices = CFArrayGetCount(devices)
for i in range(num_devices):
    device = CFArrayGetValueAtIndex(devices, i)
    MTRegisterContactFrameCallback(device, my_callback)
    MTDeviceStart(device, 0)

# Keep the process alive without spinning a CPU core at 100%
while threading.active_count():
    time.sleep(1)





