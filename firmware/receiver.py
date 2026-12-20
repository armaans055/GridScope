"""Decode GridScope's fixed six-channel profile. Default is a loopback self-test."""
import binascii,socket,struct,sys
from pathlib import Path
def decode(b):
    tag,size,idcode,sec,frac=struct.unpack_from('>HHHII',b)
    if size!=len(b) or idcode!=67 or binascii.crc_hqx(b,65535):raise ValueError('frame integrity')
    if tag==0xaa32:
        assert size==174 and struct.unpack_from('>IH',b,14)==(15360,1)
        assert struct.unpack_from('>5H',b,36)==(67,10,6,0,0)
        return b[46:142].decode()
    if tag!=0xaa02 or size!=74:raise ValueError('profile')
    stat,*values=struct.unpack_from('>H14f',b,14)
    return sec,frac/15360,stat,values[-2],values[-1],tuple(complex(*values[i:i+2]) for i in range(0,12,2))
if __name__=='__main__':
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as rx:
        if '--live' in sys.argv:
            rx.bind(('192.168.67.1',4712))
            while True:print(decode(rx.recv(512)))
        rx.bind(('127.0.0.1',0))
        rx.settimeout(2)
        raw=Path(__file__).with_name('frames.bin').read_bytes()
        count=0
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as tx:
            while raw:
                n=int.from_bytes(raw[2:4],'big')
                assert 0<n<=len(raw)
                tx.sendto(raw[:n],rx.getsockname())
                r=decode(rx.recv(512))
                if count:assert abs(r[3]-(57+count))<.01 and r[2]==0
                else:assert r.startswith('VA')
                count+=1
                raw=raw[n:]
        assert count==6
        print('PASS | one CFG-2 and five DATA datagrams, lengths, CRC and frequency')

