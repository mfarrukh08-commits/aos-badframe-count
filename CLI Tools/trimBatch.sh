#!/bin/bash

#The script will help you trimming the raw data files to correctly analyse it

#Copy the file in rawdata directory and run

#run `chmod a+x trimRawFiles.sh` to add permission to the script

#Global variables
 
exRaw="RAW"
channel01="CH1"
channel02="CH2"
channel=""
char_offset=0

trim() {
#    echo "$2 in $1"
    let "byte_offset= $2/2"
    outputFileName="${channel}_trimmed/${1#$channel/}"
    echo "Generating $outputFileName"
#    echo "$byte_offset is byte_offset"
     `dd if=$1 bs=512k status=none | { dd bs=$byte_offset count=1 of=/dev/null status=none; dd bs=512k of=$outputFileName status=none;}`
}

whetherRequired() {
    char_offset=`hexdump -n 2064 -ve '1/1 "%.2x"' $1 | grep -aob '03ccf0fffff0' | head -1 | awk 'BEGIN {FS=":"}{print $1}'`
}


processRawFile() {
    echo "Processing $1"
    whetherRequired $1
    if [[ $char_offset -gt 0 ]] 
	then
	    echo "Start of frame after $char_offset bytes"
	    echo "Trimming $1"
	    trim $1 $char_offset
	else
	    echo "No need to Process $1"
    fi
}

makeDirectory() {
    if mkdir -p "${channel}_trimmed" ; then
      	echo "${channel}_trimmed Directory created successfully"
    else
    	echo "Failed to create ${channel}_trimmed Directory"
	exit 1
fi
}

start() {
    echo "Processing $channel!"
#    `mkdir -p "${channel}_trimmed"`
    makeDirectory
    for i in $channel/*.$exRaw; do
   	processRawFile $i
    done

}
channel=$channel01
start

echo "Press C to continue to trim $CH2" 
read -s -n 1 key  
if [[ $key = "c" ]]; then 
    channel=$channel02
    start
else
    echo "Exiting"
fi

