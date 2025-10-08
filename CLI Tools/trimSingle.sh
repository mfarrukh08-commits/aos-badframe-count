
#!/bin/bash

#The script will help you trimming the raw data files to correctly analyse it

#Copy the file in rawdata directory and run

#run `chmod a+x trimRawFiles.sh` to add permission to the script

#Global variables
 
exRaw="RAW"
char_offset=0

trim() {
    let "byte_offset= $2/2"
    echo "$byte_offset bytes offset"
    outputFileName="TMP.RAW"
    `dd if=$1 bs=512k status=none | { dd bs=$byte_offset count=1 of=/dev/null status=none; dd bs=512k of=$outputFileName status=none;}`
}

whetherRequired() {
    char_offset=`hexdump -n 2064 -ve '1/1 "%.2x"' $1 | grep -aob '03ccf0fffff0' | head -1 | awk 'BEGIN {FS=":"}{print $1}'`
}


echo "Processing $1"
whetherRequired $1
if [[ $char_offset -gt 0 ]] 
then
trim $1 $char_offset
echo "Processed file name: ${outputFileName}"
else
echo "No need to Process $1"
fi
