#ifdef __AVX512BITALG__
#include <immintrin.h>
#endif
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define C 160
#define R 456
static int row[C][16],deg[C],col[R][4],answer[40];
static uint16_t keep[R][C],state[41][C];
static unsigned long long nodes,count,cap;
#if defined(__AVX512BITALG__) && defined(__clang__) && __clang_major__ == 18
__attribute__((target("avx512f,avx512bw,avx512bitalg,evex512")))
#endif
static void search(int d){
    if(cap&&count>=cap)return;
    if(d==40){
        count++;
        if(!cap||count==1)
            for(int i=0;i<40;i++)printf("%d%c",answer[i],i==39?'\n':' ');
        return;
    }
    nodes++;
    uint16_t *cur=state[d],*next=state[d+1];
#ifdef __AVX512BITALG__
    __m512i bestv=_mm512_set1_epi16(32767);
    for(int i=0;i<C;i+=32){
        __m512i v=_mm512_loadu_si512(cur+i);
        __m512i scores=_mm512_slli_epi16(_mm512_popcnt_epi16(v),8);
        scores=_mm512_or_si512(scores,_mm512_and_si512(v,_mm512_set1_epi16(-32768)));
        scores=_mm512_or_si512(scores,_mm512_add_epi16(_mm512_set1_epi16(i),
            _mm512_set_epi16(31,30,29,28,27,26,25,24,23,22,21,20,19,18,17,16,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,0)));
        bestv=_mm512_min_epu16(bestv,scores);
    }
    __m256i h=_mm256_min_epu16(_mm512_castsi512_si256(bestv),_mm512_extracti64x4_epi64(bestv,1));
    __m128i l=_mm_min_epu16(_mm256_castsi256_si128(h),_mm256_extracti128_si256(h,1));
    int score=_mm_extract_epi16(_mm_minpos_epu16(l),0);
    if(score<256)return;
    int c=score&255;
#else
    int best=17,c=-1;
    for(int i=0;i<C;i++){
        if(cur[i] & 32768)continue; int n=__builtin_popcount(cur[i]);
        if(n<best){best=n;c=i;if(n==0)return;}
    }
#endif
    for(unsigned b=cur[c];b;b&=b-1){
        int r=row[c][__builtin_ctz(b)];
        answer[d]=r;
        for(int i=0;i<C;i++)next[i]=cur[i]&keep[r][i];
        for(int j=0;j<4;j++)next[col[r][j]]=65535;
        search(d+1);
    }
}
int main(int argc,char **argv){
    int n;
    if(argc>2)return 2;
    if(argc==2){
        char *end;
        cap=strtoull(argv[1],&end,10);
        if(!cap||*end)return 2;
    }
    if(scanf("%d",&n)!=1||n>R||n<1)return 2;
    for(int r=0;r<n;r++)for(int j=0;j<4;j++){
        int c;if(scanf("%d",&c)!=1||c<0||c>=C||deg[c]>=15)return 3;
        col[r][j]=c;row[c][deg[c]++]=r;
    }
    for(int i=0;i<C;i++)state[0][i]=(1u<<deg[i])-1;
    for(int r=0;r<n;r++){
        int conflict[R]={0};
        for(int j=0;j<4;j++){
            int c=col[r][j];
            for(int t=0;t<deg[c];t++)conflict[row[c][t]]=1;
        }
        for(int c=0;c<C;c++){
            keep[r][c]=65535;
            for(int t=0;t<deg[c];t++)if(conflict[row[c][t]])keep[r][c]^=1u<<t;
        }
    }
    search(0);
    fprintf(stderr,"%llu %llu\n",nodes,count);
}
