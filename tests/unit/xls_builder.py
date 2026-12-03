"""Builds tiny OLE2/BIFF8 .xls files for parser tests (a valid container, optionally with a cyclic DIFAT chain)."""
import struct, sys
def build(wb_stream, difat_loop=False):
    SS=512
    nwb=(len(wb_stream)+SS-1)//SS
    # sectors: 0=FAT, 1=DIR, 2..=WB, optional last=DIFAT
    fat=[0xFFFFFFFD, 0xFFFFFFFE]+[3+i if i<nwb-1 else 0xFFFFFFFE for i in range(nwb)]
    fat=[x if x not in range(3,3+nwb) else x for x in fat]
    # fix chain: wb sectors 2..2+nwb-1
    fat=[0xFFFFFFFD,0xFFFFFFFE]+[(2+i+1) if i<nwb-1 else 0xFFFFFFFE for i in range(nwb)]
    nsec=2+nwb
    difat_sec=None
    if difat_loop:
        difat_sec=nsec; fat.append(0xFFFFFFFC); nsec+=1
    fat+= [0xFFFFFFFF]*(128-len(fat))
    hdr=bytearray(512)
    hdr[0:8]=bytes.fromhex('d0cf11e0a1b11ae1'); hdr[24:26]=struct.pack('<H',0x3E); hdr[26:28]=struct.pack('<H',3)
    hdr[28:30]=b'\xfe\xff'; hdr[30:32]=struct.pack('<H',9); hdr[32:34]=struct.pack('<H',6)
    hdr[44:48]=struct.pack('<I',1); hdr[48:52]=struct.pack('<I',1); hdr[56:60]=struct.pack('<I',4096)
    hdr[60:64]=struct.pack('<I',0xFFFFFFFE); hdr[68:72]=struct.pack('<I',difat_sec if difat_loop else 0xFFFFFFFE)
    hdr[72:76]=struct.pack('<I',1 if difat_loop else 0)
    d=[0]+[0xFFFFFFFF]*108; hdr[76:512]=struct.pack('<109I',*d)
    fat_b=struct.pack('<128I',*fat)
    def ent(name,typ,start,size):
        e=bytearray(128); n=(name+'\x00').encode('utf-16le'); e[:len(n)]=n
        e[64:66]=struct.pack('<H',len(n)); e[66]=typ; e[68:72]=e[72:76]=e[76:80]=struct.pack('<I',0xFFFFFFFF)
        e[116:120]=struct.pack('<I',start); e[120:124]=struct.pack('<I',size); return bytes(e)
    root=bytearray(ent('Root Entry',5,0xFFFFFFFE,0)); root[76:80]=struct.pack('<I',1)
    dirb=bytes(root)+ent('Workbook',2,2,len(wb_stream))+bytes(256)
    wbp=wb_stream+b'\x00'*(nwb*SS-len(wb_stream))
    out=bytes(hdr)+fat_b+dirb+wbp
    if difat_loop: out+=struct.pack('<128I',*([0xFFFFFFFF]*127+[difat_sec]))
    return out
def rec(rt,pl): return struct.pack('<HH',rt,len(pl))+pl
