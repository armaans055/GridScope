#pragma once
#include <cmath>
#include <stdint.h>
#include <string.h>
namespace gs {
constexpr int N=1536, FS=15360;
constexpr double tau=6.283185307179586;
struct Estimate {float xy[12];float hz;};
// Symmetric six-cycle window. Solve two normal equations about midpoint,
// then rotate a half sample to the integer UTC reporting instant.
inline double fit(const int16_t *y,double f,float *xy){
    double w=tau*f/FS, c=cos(w),s=sin(w);
    double a=cos(w*(.5-N/2)),b=sin(w*(.5-N/2));
    double cc=0,ss=0,re=0,im=0;
    for(int k=0;k<N;k++){
        re+=a*y[k];im-=b*y[k];cc+=a*a;ss+=b*b;
        double t=c*a-s*b;b=b*c+s*a;a=t;
    }
    if(xy){
        double rc=tau*f*.0001,ph=3*atan(rc)+w/2;
        double scale=10.0/32768/sqrt(2.)*pow(1+rc*rc,1.5);
        xy[0]=scale*(cos(ph)*re/cc-sin(ph)*im/ss);
        xy[1]=scale*(sin(ph)*re/cc+cos(ph)*im/ss);
    }
    return re*re/cc+im*im/ss;
}
inline Estimate estimate(const int16_t y[6][N]){
    double l=54,h=66;
    for(int i=0;i<22;i++){
        double a=(2*l+h)/3,b=(l+2*h)/3;
        if(fit(y[0],a,nullptr)<fit(y[0],b,nullptr))l=a;else h=b;
    }
    Estimate r={};r.hz=(l+h)/2;
    for(int i=0;i<6;i++)fit(y[i],r.hz,r.xy+2*i);
    return r;
}
struct Frame {
    uint8_t data[256];int n=0;
    void u16(uint16_t x){data[n++]=x>>8;data[n++]=x;}
    void u32(uint32_t x){u16(x>>16);u16(x);}
    void real(float x){uint32_t bits;memcpy(&bits,&x,4);u32(bits);}
    void name(const char* s){for(int i=0;i<16;i++)data[n++]=*s?*s++:' ';}
    void start(uint16_t type,uint32_t sec,uint32_t frac){
        n=0;u16(type);u16(0);u16(67);u32(sec);u32(frac);
    }
    void finish(){
        data[2]=(n+2)>>8;data[3]=n+2;
        uint16_t crc=0xffff;
        for(int i=0;i<n;i++){
            crc^=uint16_t(data[i])<<8;
            for(int j=0;j<8;j++)crc=(crc&0x8000)?(crc<<1)^0x1021:crc<<1;
        }
        u16(crc);
    }
    void config(uint32_t sec){
        start(0xaa32,sec,0);u32(FS);u16(1);name("GRIDSCOPE");u16(67);
        u16(10);u16(6);u16(0);u16(0);
        const char *names[]={"VA","VB","VC","IA","IB","IC"};
        for(auto s:names)name(s);
        for(int i=0;i<6;i++)u32((i>=3?0x01000000:0)|100000);
        u16(0);u16(1);u16(60);finish();
    }
    void sample(uint32_t sec,uint32_t frac,const Estimate& r,float df,uint16_t status){
        start(0xaa02,sec,frac);u16(status);
        for(float x:r.xy)real(x);
        real(r.hz);real(df);finish();
    }
};
}
