#include <stdint.h>
#include <immintrin.h>
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif
API void reduce4(uint8_t *in,uint8_t *group,int n,uint8_t *out,uint16_t *mult){
    for(int i=0;i<n;i++){
        __m128i x=_mm_loadu_si128((__m128i*)(in+16*i));
        uint64_t hi=UINT64_MAX,lo=UINT64_MAX;
        unsigned s=0;
        for(int j=0;j<384;j++){
            __m128i z=_mm_shuffle_epi8(x,_mm_loadu_si128((__m128i*)(group+16*j)));
            uint64_t h=_mm_extract_epi64(z,1),l=_mm_cvtsi128_si64(z);
            if(h<hi||(h==hi&&l<lo)){hi=h;lo=l;s=1;}
            else if(h==hi&&l==lo)s++;
        }
        _mm_storeu_si128((__m128i*)(out+16*i),_mm_set_epi64x(hi,lo));
        mult[i]=s;
    }
}
