// CMP223 — Microbenchmark de transferência entre RAM e memória da GPU.
//
// Operações medidas: H2D (RAM -> GPU) e D2H (GPU -> RAM).
// Nenhum kernel é executado.
// A campanha utiliza exclusivamente memória host pinned/page-locked.
//
// Uso:
//   ./gpu_transfer_benchmark REPETITIONS WARMUP SEED BYTES [BYTES ...]
//
// Exemplo de execução piloto:
//   ./gpu_transfer_benchmark 30 5 22301 \
//       1024 4096 16384 65536 262144 1048576 4194304 \
//       16777216 67108864 268435456
//
// CSV: stdout. Metadados: stderr.

#include <cuda_runtime.h>

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <iomanip>
#include <iostream>
#include <limits>
#include <random>
#include <string>
#include <vector>

#define CUDA_CHECK(call)                                                \
    do {                                                                \
        const cudaError_t error__ = (call);                             \
        if (error__ != cudaSuccess) {                                   \
            std::cerr << "CUDA error: " << cudaGetErrorString(error__) \
                      << " at " << __FILE__ << ":" << __LINE__ << '\n'; \
            return 1;                                                   \
        }                                                               \
    } while (false)

struct Options {
    int repetitions = 0;
    int warmup = 0;
    std::uint64_t seed = 0;
    std::vector<std::size_t> sizes;
};

struct Measurement {
    double elapsed_ms;
    double gbps;
};

static bool parse_u64(const char* text, std::uint64_t& value) {
    if (text == nullptr || *text == '\0') return false;
    char* end = nullptr;
    const unsigned long long parsed = std::strtoull(text, &end, 10);
    if (end == text || *end != '\0') return false;
    value = static_cast<std::uint64_t>(parsed);
    return true;
}

static bool parse_size(const char* text, std::size_t& value) {
    std::uint64_t parsed = 0;
    if (!parse_u64(text, parsed) || parsed == 0) return false;
    if (parsed > std::numeric_limits<std::size_t>::max()) return false;
    value = static_cast<std::size_t>(parsed);
    return true;
}

static void usage(const char* program) {
    std::cerr << "usage: " << program
              << " REPETITIONS WARMUP SEED BYTES [BYTES ...]\n";
}

static bool parse_options(int argc, char** argv, Options& options) {
    if (argc < 5) {
        usage(argv[0]);
        return false;
    }

    std::uint64_t value = 0;
    if (!parse_u64(argv[1], value) || value == 0 ||
        value > static_cast<std::uint64_t>(std::numeric_limits<int>::max())) {
        std::cerr << "invalid repetition count\n";
        return false;
    }
    options.repetitions = static_cast<int>(value);

    if (!parse_u64(argv[2], value) ||
        value > static_cast<std::uint64_t>(std::numeric_limits<int>::max())) {
        std::cerr << "invalid warmup count\n";
        return false;
    }
    options.warmup = static_cast<int>(value);

    if (!parse_u64(argv[3], options.seed)) {
        std::cerr << "invalid seed\n";
        return false;
    }

    for (int i = 4; i < argc; ++i) {
        std::size_t bytes = 0;
        if (!parse_size(argv[i], bytes)) {
            std::cerr << "invalid byte size: " << argv[i] << '\n';
            return false;
        }
        options.sizes.push_back(bytes);
    }
    return !options.sizes.empty();
}

static double elapsed_ms(
    const std::chrono::steady_clock::time_point& start,
    const std::chrono::steady_clock::time_point& stop) {
    return std::chrono::duration<double, std::milli>(stop - start).count();
}

static Measurement measure_copy(
    void* destination,
    const void* source,
    std::size_t bytes,
    cudaMemcpyKind kind) {
    const auto start = std::chrono::steady_clock::now();
    const cudaError_t status =
        cudaMemcpy(destination, source, bytes, kind);
    const auto stop = std::chrono::steady_clock::now();

    if (status != cudaSuccess) {
        std::cerr << "CUDA copy Error: " << cudaGetErrorString(status) << '\n';
        std::exit(1);
    }

    const double milliseconds = elapsed_ms(start, stop);
    const double seconds = milliseconds / 1000.0;
    const double gbps = seconds > 0.0
        ? static_cast<double>(bytes) / seconds / 1.0e9
        : 0.0;
    return {milliseconds, gbps};
}

static void print_row(
    const cudaDeviceProp& property,
    const char* pci_bus_id,
    std::size_t bytes,
    const char* direction,
    int repetition,
    int order_in_repetition,
    const Measurement& measurement,
    const char* integrity_status) {
    std::cout << '"' << property.name << "\","
              << '"' << pci_bus_id << "\","
              << "pinned," << bytes << ',' << direction << ','
              << repetition << ',' << order_in_repetition << ','
              << std::fixed << std::setprecision(6)
              << measurement.elapsed_ms << ','
              << measurement.gbps << ",OK," << integrity_status << '\n';
}

int main(int argc, char** argv) {
    Options options;
    if (!parse_options(argc, argv, options)) return 2;

    int device = 0;
    CUDA_CHECK(cudaGetDevice(&device));

    cudaDeviceProp property{};
    CUDA_CHECK(cudaGetDeviceProperties(&property, device));

    char pci_bus_id[32] = {};
    CUDA_CHECK(cudaDeviceGetPCIBusId(
        pci_bus_id, static_cast<int>(sizeof(pci_bus_id)), device));

    // Inicializa o contexto fora das regiões medidas.
    CUDA_CHECK(cudaFree(nullptr));

    std::mt19937_64 engine(options.seed);

    std::cerr << "benchmark=cmp223_gpu_transfer\n"
              << "gpu_name=" << property.name << '\n'
              << "pci_bus_id=" << pci_bus_id << '\n'
              << "compute_capability=" << property.major << '.'
              << property.minor << '\n'
              << "host_memory=pinned/page-locked\n"
              << "repetitions=" << options.repetitions << '\n'
              << "warmup=" << options.warmup << '\n'
              << "seed=" << options.seed << '\n'
              << "timer=std::chrono::steady_clock\n"
              << "timed_operation=blocking cudaMemcpy only\n"
              << "size_order=randomized_for_each_repetition_by_seed\n"
              << "pcie_metadata=collect_with_external_preflight\n";

    std::cout << "gpu_name,pci_bus_id,host_memory,bytes,direction,"
              << "repetition,order_in_repetition,elapsed_ms,GBps,"
              << "operation_status,integrity_status\n";

    for (int repetition = 1;
         repetition <= options.repetitions;
         ++repetition) {
        std::vector<std::size_t> ordered_sizes = options.sizes;
        std::shuffle(ordered_sizes.begin(), ordered_sizes.end(), engine);
        const bool h2d_first = (repetition % 2) == 1;

        for (const std::size_t bytes : ordered_sizes) {
            void* h_src = nullptr;
            void* h_dst = nullptr;
            void* d_buffer = nullptr;

            CUDA_CHECK(cudaMallocHost(&h_src, bytes));
            CUDA_CHECK(cudaMallocHost(&h_dst, bytes));
            CUDA_CHECK(cudaMalloc(&d_buffer, bytes));

            std::memset(h_src, 0xA5, bytes);
            std::memset(h_dst, 0x00, bytes);

            // Aquecimento: não entra no CSV.
            for (int i = 0; i < options.warmup; ++i) {
                CUDA_CHECK(cudaMemcpy(
                    d_buffer, h_src, bytes, cudaMemcpyHostToDevice));
                CUDA_CHECK(cudaMemcpy(
                    h_dst, d_buffer, bytes, cudaMemcpyDeviceToHost));
            }
            CUDA_CHECK(cudaDeviceSynchronize());

            // Garante conteúdo conhecido para uma eventual primeira medição D2H.
            CUDA_CHECK(cudaMemcpy(
                d_buffer, h_src, bytes, cudaMemcpyHostToDevice));
            CUDA_CHECK(cudaDeviceSynchronize());

            // Lambda para verificação pós-H2D (fora da janela cronometrada).
            auto verify_h2d_post = [&]() -> int {
                std::memset(h_dst, 0x00, bytes);
                CUDA_CHECK(cudaMemcpy(
                    h_dst, d_buffer, bytes, cudaMemcpyDeviceToHost));
                const bool h2d_integrity_ok =
                    (std::memcmp(h_src, h_dst, bytes) == 0);
                if (!h2d_integrity_ok) {
                    std::cerr << "verification=FAIL bytes=" << bytes
                              << " stage=H2D_post_check\n";
                    return 4;
                }
                return 0;
            };

            if (h2d_first) {
                // Ímpar: H2D primeiro
                CUDA_CHECK(cudaDeviceSynchronize());
                const Measurement h2d = measure_copy(
                    d_buffer, h_src, bytes, cudaMemcpyHostToDevice);
                print_row(property, pci_bus_id, bytes, "H2D",
                          repetition, 1, h2d,
                          "NOT_DIRECTLY_CHECKED");

                // Verifica H2D após medição, fora da janela
                if (verify_h2d_post() != 0) return 4;

                CUDA_CHECK(cudaDeviceSynchronize());
                std::memset(h_dst, 0x00, bytes);
                const Measurement d2h = measure_copy(
                    h_dst, d_buffer, bytes, cudaMemcpyDeviceToHost);
                const bool valid = std::memcmp(h_src, h_dst, bytes) == 0;
                print_row(property, pci_bus_id, bytes, "D2H",
                          repetition, 2, d2h,
                          valid ? "PASS" : "FAIL");
                if (!valid) {
                    std::cerr << "verification=FAIL bytes=" << bytes
                              << " direction=D2H repetition=" << repetition << '\n';
                    return 4;
                }
            } else {
                // Par: D2H primeiro
                CUDA_CHECK(cudaDeviceSynchronize());
                std::memset(h_dst, 0x00, bytes);
                const Measurement d2h = measure_copy(
                    h_dst, d_buffer, bytes, cudaMemcpyDeviceToHost);
                const bool valid = std::memcmp(h_src, h_dst, bytes) == 0;
                print_row(property, pci_bus_id, bytes, "D2H",
                          repetition, 1, d2h,
                          valid ? "PASS" : "FAIL");
                if (!valid) {
                    std::cerr << "verification=FAIL bytes=" << bytes
                              << " direction=D2H repetition=" << repetition << '\n';
                    return 4;
                }

                CUDA_CHECK(cudaDeviceSynchronize());
                const Measurement h2d = measure_copy(
                    d_buffer, h_src, bytes, cudaMemcpyHostToDevice);
                print_row(property, pci_bus_id, bytes, "H2D",
                          repetition, 2, h2d,
                          "NOT_DIRECTLY_CHECKED");

                // Verifica H2D após medição, fora da janela
                if (verify_h2d_post() != 0) return 4;
            }

            CUDA_CHECK(cudaFree(d_buffer));
            CUDA_CHECK(cudaFreeHost(h_src));
            CUDA_CHECK(cudaFreeHost(h_dst));
        }
    }

    std::cerr << "benchmark_status=PASS\n";
    return 0;
}
