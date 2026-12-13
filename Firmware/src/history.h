#pragma once
#include <stdint.h>
struct Sample { uint32_t seq,ms,mv; };
template<unsigned N> class History {
    Sample data[N];
    unsigned start=0,n=0;
public:
    uint32_t dropped=0;
    void push(Sample s){
        if(n==N){pop();dropped++;}
        data[(start+n++)%N]=s;
    }
    const Sample *front() const {return n?&data[start]:nullptr;}
    void pop(){if(n){start=(start+1)%N;n--;}}
};
inline unsigned median(unsigned *a){
    for(int i=1;i<5;i++){
        unsigned v=a[i]; int j=i;
        while(j&&a[j-1]>v){a[j]=a[j-1];j--;}
        a[j]=v;
    }
    return a[2];
}
