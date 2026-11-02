// Validação cruzada do instrumento: banda medida por eventos da GPU, no método do bandwidthTest da NVIDIA (versão HIP).
// Diferente do benchmark do estudo (relógio do host, uma condição por medida, ordem aleatória), aqui
// cada medida é um laço de ITER cópias síncronas do mesmo volume, cronometrado por hipEvent na GPU.
// Saída CSV: memory,direction,bytes,iterations,repetition,elapsed_ms_total,gbps,check
#include <hip/hip_runtime.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#define CK(x) do { hipError_t e_ = (x); if (e_ != hipSuccess) { fprintf(stderr, "%s:%d %s\n", __FILE__, __LINE__, hipGetErrorString(e_)); exit(2); } } while (0)

int main(int argc, char **argv) {
  const int iters = argc > 1 ? atoi(argv[1]) : 50, reps = argc > 2 ? atoi(argv[2]) : 5, warm = 5;
  const size_t sizes[] = {1u << 10, 4u << 10, 16u << 10, 64u << 10, 256u << 10, 1u << 20, 4u << 20, 16u << 20, 64u << 20, 256u << 20};
  const size_t maxb = 256u << 20, probe = 4096;
  void *dev, *pinned, *pageable = malloc(maxb); unsigned char back[4096];
  CK(hipMalloc(&dev, maxb)); CK(hipHostMalloc(&pinned, maxb, hipHostMallocDefault));
  if (!pageable) { fprintf(stderr, "malloc falhou\n"); return 2; }
  hipEvent_t a, b; CK(hipEventCreate(&a)); CK(hipEventCreate(&b));
  fprintf(stderr, "method=hipEvent around %d synchronous hipMemcpy per measurement; %d warmups; %d repetitions\n", iters, warm, reps);
  printf("memory,direction,bytes,iterations,repetition,elapsed_ms_total,gbps,check\n");
  const char *mems[] = {"pinned", "pageable"}, *dirs[] = {"H2D", "D2H"};
  for (int m = 0; m < 2; ++m) for (int d = 0; d < 2; ++d) for (size_t s : sizes) {
    void *host = m == 0 ? pinned : pageable; const bool h2d = d == 0;
    memset(host, 0xA5, s); CK(hipMemset(dev, 0x5A, s)); CK(hipDeviceSynchronize());
    for (int w = 0; w < warm; ++w) CK(h2d ? hipMemcpy(dev, host, s, hipMemcpyHostToDevice) : hipMemcpy(host, dev, s, hipMemcpyDeviceToHost));
    for (int r = 1; r <= reps; ++r) {
      CK(hipDeviceSynchronize()); CK(hipEventRecord(a));
      for (int i = 0; i < iters; ++i) CK(h2d ? hipMemcpy(dev, host, s, hipMemcpyHostToDevice) : hipMemcpy(host, dev, s, hipMemcpyDeviceToHost));
      CK(hipEventRecord(b)); CK(hipEventSynchronize(b));
      float ms; CK(hipEventElapsedTime(&ms, a, b));
      size_t n = s < probe ? s : probe; bool ok = true;
      if (h2d) { CK(hipMemcpy(back, dev, n, hipMemcpyDeviceToHost)); for (size_t i = 0; i < n; ++i) ok &= back[i] == 0xA5; }
      else { for (size_t i = 0; i < n; ++i) ok &= ((unsigned char *)host)[i] == 0x5A; }
      printf("%s,%s,%zu,%d,%d,%.6f,%.6f,%s\n", mems[m], dirs[d], s, iters, r, ms, (double)s * iters / (ms * 1e6), ok ? "OK" : "FAIL");
    }
  }
  CK(hipFree(dev)); CK(hipHostFree(pinned)); free(pageable); return 0;
}
