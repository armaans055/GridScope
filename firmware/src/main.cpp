#include <Arduino.h>
#include <SPI.h>
#include <NativeEthernet.h>
#include <NativeEthernetUdp.h>
#include "pmu.h"
using namespace gs;
constexpr int CS=10,CNV=2,BUSY_PIN=3,RST=4,PPS=5;
constexpr unsigned RING=4096;
volatile int16_t ring[6][RING];
int16_t samples[6][N];
volatile uint32_t written=0,anchor=0,utc=0,nextSecond=0,lastRmc=0,lastPulse=0,fault=0;
volatile bool locked=false;
IntervalTimer timer;
EthernetUDP udp;
IPAddress destination(192,168,67,1);
volatile uint32_t ticks=24000000,rem=0;
void acquire(){
    if(written-anchor>=FS)return;
    // Error diffusion across integer 24 MHz PIT periods. Discipline to last PPS.
    uint32_t sum=rem+ticks;
    rem=sum%FS;
    timer.update(float(sum/FS)/24.0f);
    digitalWriteFast(CNV,LOW);delayNanoseconds(100);digitalWriteFast(CNV,HIGH);
    delayMicroseconds(1);
    unsigned start=micros();
    if(!digitalReadFast(BUSY_PIN))fault=written;
    while(digitalReadFast(BUSY_PIN))if(micros()-start>12){fault=written;break;}
    unsigned j=written%RING;
    digitalWriteFast(CS,LOW);
    for(int k=0;k<8;k++){
        int16_t x=SPI.transfer16(0);
        if(k<6){ring[k][j]=x;if(abs((int)x)>32700)fault=written;}
    }
    digitalWriteFast(CS,HIGH);
    written=written+1;
}
void pulse(){
    timer.end();
    uint32_t now=micros(),period=now-lastPulse;
    locked=period>999900 && period<1000100 && now-lastRmc<950000 && nextSecond==utc+1;
    if(period>999900 && period<1000100)ticks=24*period;
    rem=0;
    lastPulse=now;utc=nextSecond;anchor=written;
    timer.begin(acquire,float(ticks/FS)/24.0f);
    timer.priority(32);
    acquire();
}
int pairOf(const char* p){return 10*(p[0]-'0')+p[1]-'0';}
void parse(char *line){
    char* end=strchr(line,'*');
    if(!end || strlen(end)!=3 || line[0]!='$')return;
    uint8_t c=0;for(char* p=line+1;p<end;p++)c^=*p;
    if(c!=strtoul(end+1,nullptr,16))return;
    char* fields[10];
    for(auto &f:fields){f=strsep(&line,",");if(!f)return;}
    if(strlen(fields[0])!=6 || strcmp(fields[0]+3,"RMC") || strcmp(fields[2],"A"))return;
    char *d=fields[9],*t=fields[1];
    if(strlen(d)!=6 || strlen(t)<6 || pairOf(t+4)>59)return;
    int year=2000+pairOf(d+4),month=pairOf(d+2),days=pairOf(d)-1;
    if(month<1 || month>12)return;
    int md[]={31,28,31,30,31,30,31,31,30,31,30,31};
    for(int y=1970;y<year;y++)days+=365+(y%4==0);
    if(year%4==0)md[1]++;
    for(int m=1;m<month;m++)days+=md[m-1];
    noInterrupts();
    nextSecond=days*86400U+pairOf(t)*3600+pairOf(t+2)*60+pairOf(t+4)+1;
    lastRmc=micros();
    interrupts();
}
void setup(){
    Serial1.begin(9600);
    for(int pin:{CS,CNV,RST})pinMode(pin,OUTPUT);
    pinMode(BUSY_PIN,INPUT);pinMode(PPS,INPUT);
    digitalWrite(CS,HIGH);digitalWrite(CNV,HIGH);
    digitalWrite(RST,HIGH);delayMicroseconds(2);digitalWrite(RST,LOW);
    SPI.begin();SPI.beginTransaction(SPISettings(12000000,MSBFIRST,SPI_MODE2));
    byte mac[]={0x02,0x47,0x53,0x00,0x00,0x43};
    Ethernet.begin(mac,IPAddress(192,168,67,67));
    udp.begin(4712);
    attachInterrupt(digitalPinToInterrupt(PPS),pulse,RISING);
}
void sendFrame(Frame& f){
    if(udp.beginPacket(destination,4712)){udp.write(f.data,f.n);udp.endPacket();}
}
void loop(){
    static char buf[110];static int len=0;
    while(Serial1.available()){
        char c=Serial1.read();
        if(c=='\n'){buf[len]=0;parse(buf);len=0;}
        else if(c!='\r' && len<109)buf[len++]=c;
    }
    static uint32_t prev=0,config=0;static float prior=0;
    noInterrupts();
    uint32_t end=written,a=anchor,sec=utc,bad=fault;
    bool ok=locked && micros()-lastPulse<1000100;
    interrupts();
    if(!ok || end<N)return;
    int delta=(int)(end-a)-N/2;
    int offset=delta>=0?delta/256*256:-((-delta+255)/256)*256;
    uint32_t center=a+offset;
    if(center==prev)return;
    if(offset<0){sec--;offset+=FS;}
    if(offset>=FS)return;
    for(int i=0;i<6;i++)for(unsigned j=0;j<N;j++)samples[i][j]=ring[i][(center-N/2+j)%RING];
    if(written-(center-N/2)>=RING)return;
    Estimate e=estimate(samples);
    // Prototype assumes 1 V per engineering unit at the isolated input.
    // Apply per-channel transducer ratios here after bench calibration.
    Frame f;
    if(config!=sec){f.config(sec);sendFrame(f);config=sec;}
    bool invalid=center-prev!=256 || bad-(center-N/2)<N || hypotf(e.xy[0],e.xy[1])<.01;
    f.sample(sec,offset,e,invalid?0:(e.hz-prior)*60,invalid?0x8000:0);
    sendFrame(f);prior=e.hz;prev=center;
}

