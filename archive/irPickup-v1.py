
import RPi.GPIO as GPIO
import math
import os
import pigpio
from datetime import datetime
from time import sleep

# This is for revision 1 of the Raspberry Pi, Model B
# This pin is also referred to as GPIO23
INPUT_WIRE = 27
GPIO.setmode(GPIO.BCM)
GPIO.setup(INPUT_WIRE, GPIO.IN, pull_up_down = GPIO.PUD_UP)

try:
    print ("---------- Waiting for input ----------")
    while True:
        value = 1
        # Loop until we read a 0
        while value:
            value = GPIO.input(INPUT_WIRE)

        # Grab the start time of the command
        startTime = datetime.now()

        # Used to buffer the command pulses
        command = []

        # The end of the "command" happens when we read more than
        # a certain number of 1s (1 is off for my IR receiver)
        numOnes = 0

        # Used to keep track of transitions from 1 to 0
        previousVal = 0
        while True:
            if value != previousVal:
                # The value has changed, so calculate the length of this run
                now = datetime.now()
                pulseLength = now - startTime
                if pulseLength.microseconds < 250:
                    continue
                startTime = now
                command.append((previousVal, pulseLength.microseconds))

            if value:
                numOnes = numOnes + 1
            else:
                numOnes = 0

            # 10000 is arbitrary, adjust as necessary
            if numOnes > 10000:
                break

            previousVal = value
            value = GPIO.input(INPUT_WIRE)

        if len(command) > 0:
            print ("----------Start----------")
            for (val, pulse) in command:
                print (val, pulse)

            binaryString = "".join(map(lambda x: "1" if x[1] > 1000 else "0", filter(lambda x: x[0]==1, command))) 
            print(binaryString)
            print ("-----------End-----------")

            print ("Size of array is: " + str(len(command)))

except KeyboardInterrupt:  
    # exits when CTRL+C was pressed
    print ("/nuser terminatd")

except:
    print ("some error happened")

finally:  
    GPIO.cleanup() # this ensures a clean exit
    print ("---------- Exited ----------")

#0001000111011010001001110000000011000101000000000000000011010111
#0001000111011010001001110000000011000101000000000001000011100111

#0001000111011010001001110000000001000010000000000000000001010100

#11000100001011011111001000000000001000010000000000000000000101010
#110001000010110111110010000000000000000001001110000001100000000000000111000000000000000000110000000000110000000000000000010000011000000010000000001001001
#00000111000100001011011111001000000000010100011000000000000000011101011
#11000100001011011111001000000000001000010000000000000000000101010
#10001000010110111110010000000000000000000001110000001100000000000000111000000000000000000110000000000110000000000000000010000011000000010000000010001001

#0110100001001001100001000000
#01101000010010011000010

#0,1,0,
#512,390,490,370,460,400,500,380,480,380,480,25400,3600,1700,476,1200,487,376,490,370,460,410,487,1200,470,393,495,376,495,376,495.376,495,1200,470,393,495,1200,470,1300,461,401,487,1200, 

#1.0.0.0.1.0.0.0.0.1.0.1.1.0.1.1.1.1.1.0.0.1.0.0.0.0.0.0.0.0.0.0.1.0.1.0.0.0.1.1.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.1.1.1.0.1.0.1.1.1*35000

11000100001011011111010000001100000100000000000000111100011100010000101101111101000000110000000000011001010000000000000010000000000000000000001100001101000000000000000010011011011
11000100001011011111010000001100000100000000000000111100011100010000101101111101000000110000000000011001010000000001000010000000000000000000001100001101000000000000000010000111011
