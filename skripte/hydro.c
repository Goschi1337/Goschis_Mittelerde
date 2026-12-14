/* Priority-Flood nach Barnes mit D8-Abfluss und Akkumulation.
   hydro W H hoehe.f32 seed.u8 gewicht.f32 gefuellt.f32 richtung.i8 akk.f32 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef struct { float k; int32_t i; } E;
static E *hp; static long hn = 0;
static void push(float k, int32_t i){ long c = hn++; while (c > 0){ long p = (c-1)/2; if (hp[p].k <= k) break; hp[c] = hp[p]; c = p; } hp[c].k = k; hp[c].i = i; }
static E pop(void){ E top = hp[0]; E last = hp[--hn]; long c = 0; for(;;){ long l = 2*c+1; if (l >= hn) break; long r = l+1; long m = (r < hn && hp[r].k < hp[l].k) ? r : l; if (hp[m].k >= last.k) break; hp[c] = hp[m]; c = m; } if (hn > 0) hp[c] = last; return top; }
static float *rd(const char *f, long n){ float *a = malloc(n*4); FILE *p = fopen(f, "rb"); if(!p||fread(a,4,n,p)!=(size_t)n){fprintf(stderr,"lesen %s\n",f);exit(1);} fclose(p); return a; }
int main(int argc, char **argv){
  int W = atoi(argv[1]), H = atoi(argv[2]); long N = (long)W*H;
  float *h = rd(argv[3], N), *w = rd(argv[5], N);
  uint8_t *seed = malloc(N); { FILE *p = fopen(argv[4], "rb"); if(fread(seed,1,N,p)!=(size_t)N) return 1; fclose(p); }
  float *F = malloc(N*4), *A = malloc(N*4); int8_t *D = malloc(N); uint8_t *cl = calloc(N,1);
  int32_t *ord = malloc(N*4); long no = 0; hp = malloc(N*sizeof(E));
  const float eps = 0.0006f;
  for (long i = 0; i < N; i++){ D[i] = -1; if (seed[i]){ F[i] = h[i]; cl[i] = 1; push(h[i], (int32_t)i); } }
  static const int dx[8] = {1,1,0,-1,-1,-1,0,1}, dy[8] = {0,1,1,1,0,-1,-1,-1};
  while (hn > 0){
    E e = pop(); int32_t c = e.i; ord[no++] = c; int cx = c % W, cy = c / W;
    for (int k = 0; k < 8; k++){
      int nx = cx+dx[k], ny = cy+dy[k]; if (nx<0||ny<0||nx>=W||ny>=H) continue;
      long n = (long)ny*W+nx; if (cl[n]) continue; cl[n] = 1;
      float f = h[n]; float m = F[c] + eps; if (f < m) f = m; F[n] = f;
      D[n] = (int8_t)((k+4)%8);   /* Richtung von n nach c */
      push(f, (int32_t)n);
    }
  }
  for (long i = 0; i < N; i++) A[i] = w[i];
  for (long j = no-1; j >= 0; j--){ int32_t i = ord[j]; if (D[i] >= 0){ int x = i % W + dx[D[i]], y = i / W + dy[D[i]]; A[(long)y*W+x] += A[i]; } }
  FILE *p;
  p = fopen(argv[6],"wb"); fwrite(F,4,N,p); fclose(p);
  p = fopen(argv[7],"wb"); fwrite(D,1,N,p); fclose(p);
  p = fopen(argv[8],"wb"); fwrite(A,4,N,p); fclose(p);
  return 0;
}
