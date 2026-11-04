// Diagnóstico do Cidia (diagnosticos/cidia-concorrencia-20261104/PLANO.md): onde está o limite de ~50% do enlace?
// Testes, todos com 256 MiB e memória pinned, medidos pelo relógio monotônico do host (steady_clock):
//   copia     : cudaMemcpyAsync H2D ou D2H numa GPU sozinha (referência, como na campanha formal);
//   simultanea: as duas GPUs copiando ao mesmo tempo (H2D+H2D, D2H+D2H, H2D+D2H); throughput agregado;
//   p2p       : cudaMemcpyPeerAsync GPU0 -> GPU1 e GPU1 -> GPU0 (registra se o acesso direto entre pares existe);
//   zc_le/zc_escreve: kernel lendo/escrevendo memória pinned mapeada do host (zero-copy), sem o motor de cópia.
// Cada medida faz R cópias seguidas; N rodadas com a ordem dos testes sorteada por semente. O conteúdo é conferido
// fora do tempo medido (cópias: ida e volta comparadas; zero-copy: soma conferida no host). Saída CSV em stdout.
// Uso: cidia_concorrencia <rodadas N> <copias por medida R> <semente>
#include <cuda_runtime.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <thread>
#include <vector>
#define CK(x) do { cudaError_t e_ = (x); if (e_ != cudaSuccess) { fprintf(stderr, "CUDA %s:%d %s\n", __FILE__, __LINE__, cudaGetErrorString(e_)); exit(2); } } while (0)
using clk = std::chrono::steady_clock;
static const size_t B = 256ull << 20;

struct Gpu { int dev; char *d; char *h; char *h2; char *zc; char *zc_dev; cudaStream_t s; int sms; };

__global__ void le(const uint4 *__restrict__ p, size_t n, unsigned long long *out) {
  unsigned long long acc = 0;
  for (size_t i = blockIdx.x * (size_t)blockDim.x + threadIdx.x; i < n; i += (size_t)gridDim.x * blockDim.x) { uint4 v = p[i]; acc += (unsigned long long)(v.x ^ v.y) + (v.z ^ v.w); }
  atomicAdd(out, acc);
}
__global__ void escreve(uint4 *p, size_t n, unsigned v) {
  for (size_t i = blockIdx.x * (size_t)blockDim.x + threadIdx.x; i < n; i += (size_t)gridDim.x * blockDim.x) p[i] = make_uint4(v, (unsigned)i, v ^ 0x5a5a5a5au, (unsigned)(i >> 32));
}
static void padrao(char *h, unsigned semente) { uint32_t *w = (uint32_t *)h; uint32_t x = semente | 1; for (size_t i = 0; i < B / 4; i++) { x ^= x << 13; x ^= x >> 17; x ^= x << 5; w[i] = x; } }

static double copia(Gpu &g, bool h2d, int R) {
  CK(cudaSetDevice(g.dev)); CK(cudaStreamSynchronize(g.s));
  auto t0 = clk::now();
  for (int i = 0; i < R; i++) CK(cudaMemcpyAsync(h2d ? g.d : g.h, h2d ? g.h : g.d, B, h2d ? cudaMemcpyHostToDevice : cudaMemcpyDeviceToHost, g.s));
  CK(cudaStreamSynchronize(g.s));
  return std::chrono::duration<double>(clk::now() - t0).count();
}
static double zc(Gpu &g, bool leitura, int R, unsigned long long *acc_dev) {
  CK(cudaSetDevice(g.dev)); CK(cudaStreamSynchronize(g.s));
  size_t n = B / sizeof(uint4); int grid = g.sms * 8;
  auto t0 = clk::now();
  for (int i = 0; i < R; i++) {
    if (leitura) le<<<grid, 256, 0, g.s>>>((const uint4 *)g.zc_dev, n, acc_dev); else escreve<<<grid, 256, 0, g.s>>>((uint4 *)g.zc_dev, n, 0xC0DE0000u + i);
    CK(cudaGetLastError());
  }
  CK(cudaStreamSynchronize(g.s));
  return std::chrono::duration<double>(clk::now() - t0).count();
}
static bool confere_copia(Gpu &g) {  // ida e volta: h -> d -> h2, compara
  CK(cudaSetDevice(g.dev)); memset(g.h2, 0, B);
  CK(cudaMemcpy(g.d, g.h, B, cudaMemcpyHostToDevice)); CK(cudaMemcpy(g.h2, g.d, B, cudaMemcpyDeviceToHost));
  return memcmp(g.h, g.h2, B) == 0;
}

int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "uso: %s <rodadas> <copias por medida> <semente>\n", argv[0]); return 1; }
  int N = atoi(argv[1]), R = atoi(argv[2]); unsigned semente = (unsigned)strtoul(argv[3], 0, 10);
  int ng = 0; CK(cudaGetDeviceCount(&ng)); ng = std::min(ng, 2);
  std::vector<Gpu> G(ng);
  for (int i = 0; i < ng; i++) {
    Gpu &g = G[i]; g.dev = i; CK(cudaSetDevice(i)); cudaDeviceProp p; CK(cudaGetDeviceProperties(&p, i)); g.sms = p.multiProcessorCount;
    char bus[32]; CK(cudaDeviceGetPCIBusId(bus, sizeof bus, i));
    fprintf(stderr, "gpu%d=%s bus=%s sms=%d\n", i, p.name, bus, g.sms);
    CK(cudaMalloc(&g.d, B)); CK(cudaHostAlloc(&g.h, B, cudaHostAllocPortable)); CK(cudaHostAlloc(&g.h2, B, cudaHostAllocPortable));
    CK(cudaHostAlloc(&g.zc, B, cudaHostAllocMapped | cudaHostAllocPortable)); CK(cudaHostGetDevicePointer((void **)&g.zc_dev, g.zc, 0));
    CK(cudaStreamCreateWithFlags(&g.s, cudaStreamNonBlocking));
    padrao(g.h, semente + i); padrao(g.zc, semente + 100 + i);
  }
  int p2p = 0; if (ng == 2) { CK(cudaDeviceCanAccessPeer(&p2p, 0, 1)); if (p2p) { CK(cudaSetDevice(0)); CK(cudaDeviceEnablePeerAccess(1, 0)); CK(cudaSetDevice(1)); CK(cudaDeviceEnablePeerAccess(0, 0)); } }
  fprintf(stderr, "p2p_acesso_direto=%d\n", p2p);
  unsigned long long *acc_dev[2] = {0, 0};
  for (int i = 0; i < ng; i++) { CK(cudaSetDevice(i)); CK(cudaMalloc(&acc_dev[i], sizeof(unsigned long long))); }
  // integridade e aquecimento (fora do tempo medido)
  for (int i = 0; i < ng; i++) {
    fprintf(stderr, "integridade_copia_gpu%d=%s\n", i, confere_copia(G[i]) ? "PASS" : "FAIL");
    unsigned long long esp = 0; const uint32_t *w = (const uint32_t *)G[i].zc;
    for (size_t k = 0; k < B / 4; k += 4) esp += (unsigned long long)(w[k] ^ w[k + 1]) + (w[k + 2] ^ w[k + 3]);
    CK(cudaSetDevice(i)); CK(cudaMemset(acc_dev[i], 0, 8)); zc(G[i], true, 1, acc_dev[i]); unsigned long long got; CK(cudaMemcpy(&got, acc_dev[i], 8, cudaMemcpyDeviceToHost));
    fprintf(stderr, "integridade_zc_leitura_gpu%d=%s\n", i, got == esp ? "PASS" : "FAIL");
    zc(G[i], false, 1, acc_dev[i]); const uint32_t *z = (const uint32_t *)G[i].zc;
    fprintf(stderr, "integridade_zc_escrita_gpu%d=%s\n", i, (z[0] == 0xC0DE0000u && z[B / 4 - 4] == 0xC0DE0000u) ? "PASS" : "FAIL");
    padrao(G[i].zc, semente + 100 + i);
    copia(G[i], true, 2); copia(G[i], false, 2);
  }
  std::vector<std::string> testes;
  for (int i = 0; i < ng; i++) for (const char *t : {"copia_H2D", "copia_D2H", "zc_le", "zc_escreve"}) testes.push_back(std::string(t) + "_gpu" + std::to_string(i));
  if (ng == 2) for (const char *t : {"simultanea_H2D_H2D", "simultanea_D2H_D2H", "simultanea_H2D_D2H", "p2p_0para1", "p2p_1para0"}) testes.push_back(t);
  std::mt19937_64 rng(semente);
  printf("rodada,ordem,teste,gpu,direcao,copias,bytes,segundos,GBps\n");
  auto linha = [&](int r, int o, const std::string &t, int g, const char *d, double s) { printf("%d,%d,%s,%d,%s,%d,%zu,%.6f,%.4f\n", r, o, t.c_str(), g, d, R, B, s, R * (double)B / s / 1e9); };
  for (int r = 1; r <= N; r++) {
    std::vector<std::string> ord = testes; std::shuffle(ord.begin(), ord.end(), rng);
    for (size_t o = 0; o < ord.size(); o++) {
      const std::string &t = ord[o];
      if (t.rfind("copia_", 0) == 0 || t.rfind("zc_", 0) == 0) {
        int g = t.back() - '0'; bool h2d = t.find("H2D") != std::string::npos || t.find("zc_le") != std::string::npos;
        double s = t.rfind("copia_", 0) == 0 ? copia(G[g], h2d, R) : zc(G[g], t.find("zc_le") != std::string::npos, R, acc_dev[g]);
        linha(r, o, t, g, h2d ? "H2D" : "D2H", s);
      } else if (t.rfind("simultanea_", 0) == 0) {
        bool d0 = t.compare(11, 3, "H2D") == 0, d1 = t.compare(15, 3, "H2D") == 0;
        std::atomic<int> prontos{0}; double seg[2]; clk::time_point ini[2], fim[2];
        auto corre = [&](int g, bool h2d) { CK(cudaSetDevice(g)); CK(cudaStreamSynchronize(G[g].s)); prontos++; while (prontos.load() < 2) {}
          ini[g] = clk::now(); for (int i = 0; i < R; i++) CK(cudaMemcpyAsync(h2d ? G[g].d : G[g].h, h2d ? G[g].h : G[g].d, B, h2d ? cudaMemcpyHostToDevice : cudaMemcpyDeviceToHost, G[g].s));
          CK(cudaStreamSynchronize(G[g].s)); fim[g] = clk::now(); seg[g] = std::chrono::duration<double>(fim[g] - ini[g]).count(); };
        std::thread a(corre, 0, d0), b(corre, 1, d1); a.join(); b.join();
        double tot = std::chrono::duration<double>(std::max(fim[0], fim[1]) - std::min(ini[0], ini[1])).count();
        linha(r, o, t, 0, d0 ? "H2D" : "D2H", seg[0]); linha(r, o, t, 1, d1 ? "H2D" : "D2H", seg[1]);
        printf("%d,%zu,%s,-1,agregado,%d,%zu,%.6f,%.4f\n", r, o, t.c_str(), 2 * R, B, tot, 2 * R * (double)B / tot / 1e9);
      } else {  // p2p
        int src = t == "p2p_0para1" ? 0 : 1, dst = 1 - src;
        CK(cudaSetDevice(src)); CK(cudaStreamSynchronize(G[src].s)); auto t0 = clk::now();
        for (int i = 0; i < R; i++) CK(cudaMemcpyPeerAsync(G[dst].d, dst, G[src].d, src, B, G[src].s));
        CK(cudaStreamSynchronize(G[src].s)); linha(r, o, t, src, p2p ? "P2P" : "P2P_via_host", std::chrono::duration<double>(clk::now() - t0).count());
      }
    }
  }
  for (int i = 0; i < ng; i++) fprintf(stderr, "integridade_copia_final_gpu%d=%s\n", i, confere_copia(G[i]) ? "PASS" : "FAIL");
  return 0;
}
