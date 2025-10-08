#!/bin/bash

exRaw="RAW"
exOk="OK"
ex=""
channel01="CH1"
channel02="CH2"
channel=""


startRename() {
ccc=0;
for i in $channel/*.$ex; do
    echo $i
     numExt=${i:(-7)}
     start=${i:0:${#i} - 7}
     num=(${numExt//./ })
     ext=${num[1]}
    ((ccc=((10#$ccc))+1))
   # echo "ccc is $ccc"
    ccc=`printf "%03d" $ccc`
    if [[ $((10#$num)) -eq $((10#$ccc)) ]]
    then
    	echo "no need to rename"
    	continue
    else
    newname=$start$ccc.$ext
    mv $i $newname
    echo "Renamed to $newname"
    fi    
done

ex=$exOk
ddd=0;
for i in $channel/*.$ex; do
    echo $i
     numExt=${i:(-6)}
     start=${i:0:${#i} - 6}
     num=(${numExt//./ })
     if [[ $((10#$num)) -eq 0 ]]
     then
	echo "skipping 000.OK"
	continue
     fi
     ext=${num[1]}
    ((ddd=((10#$ddd))+1))
    ddd=`printf "%03d" $ddd`
    if [[ $((10#$num)) -eq $((10#$ddd)) ]]
    then
    	echo "no need to rename"
    	continue
    else
    newname=$start$ddd.$ext
    mv $i $newname
    echo "Renamed to $newname"
    fi    
done


}

channel=$channel01
ex=$exRaw
startRename

echo "Press C to continue to trim CH2" 
read -s -n 1 key  
if [[ $key = "c" ]]; then 
    channel=$channel02
    ex=$exRaw
    startRename
else
    echo "Exiting"
fi
