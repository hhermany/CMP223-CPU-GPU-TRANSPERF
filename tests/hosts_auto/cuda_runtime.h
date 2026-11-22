#pragma once
#include <cstddef>
#include <cstdlib>
#include <cstring>
#include <chrono>
typedef int cudaError_t; enum { cudaSuccess=0 };
enum cudaMemcpyKind { cudaMemcpyHostToDevice, cudaMemcpyDeviceToHost };
struct cudaDeviceProp { char name[256]; int major, minor; };
static char g_bus[32] = "0000:05:00.0";
inline const char* cudaGetErrorString(cudaError_t){return "fake error";}
inline cudaError_t cudaMallocHost(void**p,size_t n){*p=std::malloc(n?n:1);return 0;} inline cudaError_t cudaFreeHost(void*p){std::free(p);return 0;}
inline cudaError_t cudaMalloc(void**p,size_t n){*p=std::malloc(n?n:1);return 0;} inline cudaError_t cudaFree(void*p){std::free(p);return 0;}
// Defeito injetado para provar a verificação (scripts/testar_hosts_auto.sh, parte 5): com CMP223_FAKE_TENDENCIA=<ns>,
// cada cópia demora <ns> × (número de cópias já feitas) a mais, isto é, o tempo cresce ao longo do job (tendência).
static unsigned long g_copias = 0;
inline cudaError_t cudaMemcpy(void*d,const void*s,size_t n,cudaMemcpyKind){std::memcpy(d,s,n);
  if(const char*t=std::getenv("CMP223_FAKE_TENDENCIA")){auto fim=std::chrono::steady_clock::now()+std::chrono::nanoseconds(++g_copias*std::atol(t));
    while(std::chrono::steady_clock::now()<fim){}}
  return 0;}
inline cudaError_t cudaDeviceSynchronize(){return 0;} inline cudaError_t cudaGetDevice(int*d){*d=0;return 0;}
inline cudaError_t cudaGetDeviceProperties(cudaDeviceProp*p,int){std::strcpy(p->name,"FakeGPU");p->major=p->minor=0;return 0;}
inline cudaError_t cudaDeviceGetPCIBusId(char*b,int n,int){std::strncpy(b,g_bus,n);return 0;}
inline cudaError_t cudaDeviceGetByPCIBusId(int*d,const char*b){if(std::strcmp(b,"0000:05:00.0")&&std::strcmp(b,"0000:42:00.0"))return 1;std::strncpy(g_bus,b,31);*d=0;return 0;}
inline cudaError_t cudaSetDevice(int){return 0;}
