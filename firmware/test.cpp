#include "src/pmu.h"
#include <cstdio>
#include <cassert>
using namespace gs;
int main(){
    int16_t y[6][N];Frame frame;
    FILE* file=fopen("frames.bin","wb");assert(file);
    frame.config(1700000000);fwrite(frame.data,1,frame.n,file);
    for(int hz=58;hz<=62;hz++){
        double a=tau*hz*.0001,peak=sqrt(2.)*.75*32768/10/pow(1+a*a,1.5);
        for(int i=0;i<6;i++)for(int j=0;j<N;j++)
            y[i][j]=(int16_t)round(peak*cos(tau*hz*(j-N/2)/FS+.4-i*tau/3-3*atan(a)));
        Estimate e=estimate(y);double worst=0;
        for(int i=0;i<6;i++){
            double p=.4-i*tau/3;
            worst=fmax(worst,hypot(e.xy[2*i]-.75*cos(p),e.xy[2*i+1]-.75*sin(p))/.75);
        }
        printf("%d Hz, estimate %.6f Hz, max TVE %.6f percent\n",hz,e.hz,100*worst);
        assert(worst<.001 && fabs(e.hz-hz)<.01);
        frame.sample(1700000000,256*(hz-58),e,0,0);fwrite(frame.data,1,frame.n,file);
    }
    fclose(file);
}
