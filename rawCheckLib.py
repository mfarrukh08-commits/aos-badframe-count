import functools
import sys
from bitarray import bitarray
from bitarray.util import ba2int
import csv
import ntpath

#Start of Frame '03CCF0FFFF003F3'
START_OF_FRAME=bitarray(endian='big')
START_OF_FRAME.frombytes(b'\x03\xCC\xF0\xFF\xFF\xF0\x03\xF3')

#De-Interleaved SYNC Word '1ACFFC1D'
HEADER_SYNC_WORD=bitarray(endian='big')
HEADER_SYNC_WORD.frombytes(b'\x1A\xCF\xFC\x1D')


PAN1=bitarray('000001')
PAN2=bitarray('000010')
PAN3=bitarray('000011')
PAN4=bitarray('000100')
PAN5=bitarray('000101')
PAN6=bitarray('000110')
PAN7=bitarray('000111')
PAN8=bitarray('001000')
MSS12=bitarray('001001')
MSS34=bitarray('001010')
MSS56=bitarray('001011')
MSS78=bitarray('001100')
OBDH=bitarray('001101')
FILLING=bitarray('111111')
SSMFAT=bitarray('101010')

EDITION =bitarray('01')         #b'01'
SC_TAG = bitarray('10110001')   #0xB1

LDPC_POLYNOMIAL=bitarray(endian='big')
LDPC_POLYNOMIAL.frombytes(b'\x00\x00\x00\x00\x00\x00\x00\x00\x55\x5a\xaa\x68\x00\xc0\x0f\x20\x0f\x00')


#-/////////////////////////////////////////////////////////

class VcfCounter:
    def __init__(self, ccd_counter, ccd_lost, vcdu_counter):
        self.ccd_counter = ccd_counter
        self.ccd_lost = ccd_lost
        self.vcdu_counter = vcdu_counter

    def analysenext(self, vcfcounter):
        self.ccd_counter += 1
        if self.vcdu_counter == 0:
            self.vcdu_counter = vcfcounter
        elif isVcfCounterNotSequential(vcfcounter, self.vcdu_counter):
            self.ccd_lost +=1
        self.vcdu_counter = vcfcounter

#-/////////////////////////////////////////////////////////

List_PAN1=[]
List_PAN2=[]
List_PAN3=[]
List_PAN4=[]
List_PAN5=[]
List_PAN6=[]
List_PAN7=[]
List_PAN8=[]
List_MSS12=[]
List_MSS34=[]
List_MSS56=[]
List_MSS78=[]
List_FILLING=[]
List_OBDH=[]
List_SSMFAT=[]
ccd_count_pan1 = VcfCounter(0, 0, 0)
ccd_count_pan2 = VcfCounter(0, 0, 0)
ccd_count_pan3 = VcfCounter(0, 0, 0)
ccd_count_pan4 = VcfCounter(0, 0, 0)
ccd_count_pan5 = VcfCounter(0, 0, 0)
ccd_count_pan6 = VcfCounter(0, 0, 0)
ccd_count_pan7 = VcfCounter(0, 0, 0)
ccd_count_pan8 = VcfCounter(0, 0, 0)
ccd_count_mss12 = VcfCounter(0, 0, 0)
ccd_count_mss34 = VcfCounter(0, 0, 0)
ccd_count_mss56 = VcfCounter(0, 0, 0)
ccd_count_mss78 = VcfCounter(0, 0, 0)
ccd_count_invalid = VcfCounter(0, 0, 0)
count_obdh = VcfCounter(0, 0, 0)
count_filling = VcfCounter(0, 0, 0)
count_ssmfat = VcfCounter(0, 0, 0)

def initialize():

    global List_PAN1
    List_PAN1=[]
    global List_PAN2
    List_PAN2=[]
    global List_PAN3
    List_PAN3=[]
    global List_PAN4
    List_PAN4=[]
    global List_PAN5
    List_PAN5=[]
    global List_PAN6
    List_PAN6=[]
    global List_PAN7
    List_PAN7=[]
    global List_PAN8
    List_PAN8=[]
    global List_MSS12
    List_MSS12=[]
    global List_MSS34
    List_MSS34=[]
    global List_MSS56
    List_MSS56=[]
    global List_MSS78
    List_MSS78=[]
    global List_FILLING
    List_FILLING=[]
    global List_OBDH
    List_OBDH=[]
    global List_SSMFAT
    List_SSMFAT=[]
    global ccd_count_pan1
    ccd_count_pan1 = VcfCounter(0, 0, 0)
    global ccd_count_pan2
    ccd_count_pan2 = VcfCounter(0, 0, 0)
    global ccd_count_pan3
    ccd_count_pan3 = VcfCounter(0, 0, 0)
    global ccd_count_pan4
    ccd_count_pan4 = VcfCounter(0, 0, 0)
    global ccd_count_pan5
    ccd_count_pan5 = VcfCounter(0, 0, 0)
    global ccd_count_pan6
    ccd_count_pan6 = VcfCounter(0, 0, 0)
    global ccd_count_pan7
    ccd_count_pan7 = VcfCounter(0, 0, 0)
    global ccd_count_pan8
    ccd_count_pan8 = VcfCounter(0, 0, 0)
    global ccd_count_mss12
    ccd_count_mss12 = VcfCounter(0, 0, 0)
    global ccd_count_mss34
    ccd_count_mss34 = VcfCounter(0, 0, 0)
    global ccd_count_mss56
    ccd_count_mss56 = VcfCounter(0, 0, 0)
    global ccd_count_mss78
    ccd_count_mss78 = VcfCounter(0, 0, 0)
    global ccd_count_invalid
    ccd_count_invalid = VcfCounter(0, 0, 0)
    global count_obdh
    count_obdh = VcfCounter(0, 0, 0)
    global count_filling
    count_filling = VcfCounter(0, 0, 0)
    global count_ssmfat
    count_ssmfat = VcfCounter(0, 0, 0)

def findByteOffset(firstChunk):
    return firstChunk.search(START_OF_FRAME)

def isSyncWordValid(syncWord):
    if syncWord == HEADER_SYNC_WORD:
        return 1
    else:
        return 0

def isEditionValid(edition):
    if edition == EDITION:
        return 1
    else:
        return 0

def isSpaceCraftTagValid(scTag):
    if scTag == SC_TAG:
        return 1
    else:
        return 0
def isCcdValid(ccdTag, vcfcounter):
    if ccdTag == PAN1:
        global ccd_count_pan1, List_PAN1
        ccd_count_pan1.analysenext(ba2int(vcfcounter))
        List_PAN1.append(['PAN1', ba2int(vcfcounter)])
        return 1
    elif ccdTag == PAN2:
        global ccd_count_pan2, List_PAN2
        ccd_count_pan2.analysenext(ba2int(vcfcounter))
        List_PAN2.append(['PAN2', ba2int(vcfcounter)])
        return 1
    elif ccdTag == PAN3:
        global ccd_count_pan3, List_PAN3
        ccd_count_pan3.analysenext(ba2int(vcfcounter))
        List_PAN3.append(['PAN3', ba2int(vcfcounter)])
        return 1
    elif ccdTag == PAN4:
        global ccd_count_pan4, List_PAN4
        ccd_count_pan4.analysenext(ba2int(vcfcounter))
        List_PAN4.append(['PAN4', ba2int(vcfcounter)])
        return 1
    elif ccdTag == PAN5:
        global ccd_count_pan5, List_PAN5
        ccd_count_pan5.analysenext(ba2int(vcfcounter))
        List_PAN5.append(['PAN5', ba2int(vcfcounter)])
        return 1
    elif ccdTag == PAN6:
        global ccd_count_pan6, List_PAN6
        ccd_count_pan6.analysenext(ba2int(vcfcounter))
        List_PAN6.append(['PAN6', ba2int(vcfcounter)])
        return 1
    elif ccdTag == PAN7:
        global ccd_count_pan7, List_PAN7
        ccd_count_pan7.analysenext(ba2int(vcfcounter))
        List_PAN7.append(['PAN7', ba2int(vcfcounter)])
        return 1
    elif ccdTag == PAN8:
        global ccd_count_pan8, List_PAN8
        ccd_count_pan8.analysenext(ba2int(vcfcounter))
        List_PAN8.append(['PAN8', ba2int(vcfcounter)])
        return 1
    elif ccdTag == MSS12:
        global ccd_count_mss12, List_MSS12
        ccd_count_mss12.analysenext(ba2int(vcfcounter))
        List_MSS12.append(['MSS12', ba2int(vcfcounter)])
        return 1
    elif ccdTag == MSS34:
        global ccd_count_mss34, List_MSS34
        ccd_count_mss34.analysenext(ba2int(vcfcounter))
        List_MSS34.append(['MSS34', ba2int(vcfcounter)])
        return 1
    elif ccdTag == MSS56:
        global ccd_count_mss56, List_MSS56
        ccd_count_mss56.analysenext(ba2int(vcfcounter))
        List_MSS56.append(['MSS56', ba2int(vcfcounter)])
        return 1
    elif ccdTag == MSS78:
        global ccd_count_mss78, List_MSS78
        ccd_count_mss78.analysenext(ba2int(vcfcounter))
        List_MSS78.append(['MSS78', ba2int(vcfcounter)])
        return 1
    elif ccdTag == FILLING:
        global count_filling, List_FILLING
        count_filling.vcdu_counter += 1
        List_FILLING.append(['FILLING', ba2int(vcfcounter)])
        return 1
    elif ccdTag == OBDH:
        global count_obdh, List_OBDH
        count_obdh.vcdu_counter += 1
        List_OBDH.append(['OBDH', ba2int(vcfcounter)])
        return 1
    elif ccdTag == SSMFAT:
        global count_ssmfat, List_SSMFAT
        count_ssmfat.vcdu_counter += 1
        List_SSMFAT.append(['SSMFAT', ba2int(vcfcounter)])
        return 1
    else:
        ccd_count_invalid.vcdu_counter += 1
        return 0

def validateFrame(vci):
    validity = isSyncWordValid(vci[0:32]) & isEditionValid(vci[32:34]) & isSpaceCraftTagValid(vci[34:42]) & isCcdValid(vci[42:48], vci[48:72])
    return validity

def isVcfCounterNotSequential(current, previous):
    return (current - previous) != 1

def getAllCcdSum():
    return (
        ccd_count_pan1.ccd_counter + ccd_count_pan2.ccd_counter +
        ccd_count_pan3.ccd_counter + ccd_count_pan4.ccd_counter +
        ccd_count_pan5.ccd_counter + ccd_count_pan6.ccd_counter +
        ccd_count_pan7.ccd_counter + ccd_count_pan8.ccd_counter +
        ccd_count_mss12.ccd_counter + ccd_count_mss34.ccd_counter +
        ccd_count_mss56.ccd_counter + ccd_count_mss78.ccd_counter)

def getLostCcdSum():
    return (
        ccd_count_pan1.ccd_lost + ccd_count_pan2.ccd_lost +
        ccd_count_pan3.ccd_lost + ccd_count_pan4.ccd_lost +
        ccd_count_pan5.ccd_lost + ccd_count_pan6.ccd_lost +
        ccd_count_pan7.ccd_lost + ccd_count_pan8.ccd_lost +
        ccd_count_mss12.ccd_lost + ccd_count_mss34.ccd_lost +
        ccd_count_mss56.ccd_lost + ccd_count_mss78.ccd_lost)

def getFileName(path):
    head, tail = ntpath.split(path)
    return tail or ntpath.basename(head)

#filename=sys.argv[1]
def startProcess(filename):
    initialize()
    print (getFileName(str(filename)))
    with open(filename, 'rb') as rawdata:
        with  open('stats.csv', 'w') as stats:
            byte_offset_chunk = bitarray(endian='big')
            byte_offset_chunk.frombytes(rawdata.read(2064))
            occurences = findByteOffset(byte_offset_chunk)
            if len(occurences) == 0:
                print ('Noisy or invalid file selected!')
                return 1
            byte_offset = occurences[0]/8
            if byte_offset > 0:
                print(str(byte_offset) + ' bytes ignored')
            rawdata.seek(byte_offset, 0)
            chunker = functools.partial(rawdata.read, 2064)
            counter=0
            counter_noisy_frames=0

            for chunk in iter(chunker, b''):
                virtual_channels = chunk[0:2048]
                vc_interleaved = bitarray(endian='big')
                vc_i = bitarray(endian='big')
                vc_q = bitarray(endian='big')
                vc_interleaved.frombytes(virtual_channels)
                try:
                    decrypt_vc = vc_interleaved[0:144] ^ LDPC_POLYNOMIAL
                    vc_i = decrypt_vc[0::2]
                    vc_q = decrypt_vc[1::2]
                    if ( validateFrame(vc_i) == False ) | ( validateFrame(vc_q) == False ):
                        counter_noisy_frames += 1
                except ValueError as ve:
                    #counter_noisy_frames += 1
                    print ("LDPC failed : Length mismatched during XOR!")
                counter +=1
            print ("Lines checked "+str(counter))
            print ("Noisy virtual frames "+str(counter_noisy_frames))
            print ("Bad CCD PAN1 count "+str(ccd_count_pan1.ccd_lost))
            print ("Bad CCD PAN2 count "+str(ccd_count_pan2.ccd_lost))
            print ("Bad CCD PAN3 count "+str(ccd_count_pan3.ccd_lost))
            print ("Bad CCD PAN4 count "+str(ccd_count_pan4.ccd_lost))
            print ("Bad CCD PAN5 count "+str(ccd_count_pan5.ccd_lost))
            print ("Bad CCD PAN6 count "+str(ccd_count_pan6.ccd_lost))
            print ("Bad CCD PAN7 count "+str(ccd_count_pan7.ccd_lost))
            print ("Bad CCD PAN8 count "+str(ccd_count_pan8.ccd_lost))
            print ("Bad CCD MSS12 count "+str(ccd_count_mss12.ccd_lost))
            print ("Bad CCD MSS34 count "+str(ccd_count_mss34.ccd_lost))
            print ("Bad CCD MSS56 count "+str(ccd_count_mss56.ccd_lost))
            print ("Bad CCD MSS78 count "+str(ccd_count_mss78.ccd_lost))
            print ("(All CCDs V Lost CCDs) = ( "+str(getAllCcdSum()) +" V "+str(getLostCcdSum())+" )" )
            print ("CCD Statistics have been stored in stats.csv")
            thewriter = csv.writer(stats)
            thewriter.writerow(['CCD', 'VCFC'])
            thewriter.writerows(List_PAN1)
            thewriter.writerows(List_PAN2)
            thewriter.writerows(List_PAN3)
            thewriter.writerows(List_PAN4)
            thewriter.writerows(List_PAN5)
            thewriter.writerows(List_PAN6)
            thewriter.writerows(List_PAN7)
            thewriter.writerows(List_PAN8)
            thewriter.writerows(List_MSS12)
            thewriter.writerows(List_MSS34)
            thewriter.writerows(List_MSS56)
            thewriter.writerows(List_MSS78)
            thewriter.writerows(List_FILLING)
            thewriter.writerows(List_OBDH)
            thewriter.writerows(List_SSMFAT)
