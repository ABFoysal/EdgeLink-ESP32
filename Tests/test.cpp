#include "../Firmware/src/history.h"
#include <assert.h>
#include <stdio.h>
int main(){
    History<3> h;
    assert(!h.front());h.pop();
    for(unsigned i=0;i<1000;i++)h.push({i,i,20});
    assert(h.dropped==997);
    for(unsigned i=997;i<1000;i++){assert(h.front()->seq==i);h.pop();}
    assert(!h.front());
    unsigned a[]={3100,11,25,23,0};
    assert(median(a)==23);
    puts("PASS ring wrap, ordering, overflow and median");
}
