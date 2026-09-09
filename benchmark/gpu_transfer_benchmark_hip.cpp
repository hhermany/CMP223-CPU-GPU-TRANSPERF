// CMP223 — Microbenchmark de transferência entre RAM e memória da GPU (AMD/ROCm/HIP).
//
// Equivalente HIP de gpu_transfer_benchmark.cu, com o MESMO protocolo, a MESMA
// interface de linha de comando e o MESMO esquema de colunas do CSV de saída,
// de forma que scripts/coletar_campanha.py e analysis/analisar_campanhas.py
// funcionem sem nenhuma alteração, seja a campanha executada em NVIDIA/CUDA
// ou em AMD/ROCm — basta apontar --benchmark para o binário correspondente.
//
// Operações medidas: H2D (RAM -> GPU) e D2H (GPU -> RAM).
// Nenhum kernel é executado.
//
// Desenho fatorial B x M x D x K (2026-09-09, refinado em aula com o
// Prof. Lucas -- ver docs/desenho-experimental.md):
//   B — tamanho da transferência (--sizes, obrigatório, um ou mais valores).
//   M — memória host: pageable ou pinned/page-locked (--memory-modes).
//   D — direção: H2D e D2H (sempre ambas, como já era).
//   K — granularidade: em quantas chamadas de hipMemcpy o mesmo total de B
//       bytes é dividido (--k-levels). BW_eff é sempre B/T, nunca (K*B)/T.
//
// Uso:
//   ./gpu_transfer_benchmark_hip REPETITIONS WARMUP SEED \
//       [--memory-modes MODE [MODE ...]] [--k-levels K [K ...]] \
//       [--sizes] BYTES [BYTES ...]
//
// --memory-modes aceita "pageable" e/ou "pinned" (default: pinned, igual ao
// comportamento anterior a este desenho). --k-levels aceita um ou mais
// inteiros positivos (default: 1, igual ao comportamento anterior). As três
// flags podem aparecer em qualquer posição depois de SEED.
//
// "--sizes" é OPCIONAL, mas recomendada sempre que --memory-modes ou
// --k-levels forem usadas: sem ela, tamanhos (BYTES) são simplesmente
// qualquer token depois de SEED que não seja reconhecido como flag -- o que
// funciona bem quando não há nenhuma outra flag antes deles, mas fica
// ambíguo se --k-levels (ou --memory-modes) vier IMEDIATAMENTE antes dos
// tamanhos: como ambas aceitam uma lista de inteiros positivos, o laço de
// --k-levels não tem como saber onde os níveis de k terminam e onde os
// tamanhos começam, e acaba consumindo os tamanhos também (silenciosamente,
// sem nenhum tamanho sobrando para medir). "--sizes" resolve isso: ela marca
// explicitamente onde os tamanhos começam, do mesmo jeito que
// --memory-modes/--k-levels já marcam as próprias listas.
// scripts/coletar_campanha.py sempre usa --sizes explicitamente por esse
// motivo.
//
// Cada (bytes, k) precisa ser exatamente divisível -- combinações que não
// forem são rejeitadas com erro antes de qualquer medição, em vez de fatiar
// de forma desigual ou pular condições em silêncio.
//
// CSV: stdout. Metadados: stderr.
//
// Correspondência de API em relação ao gpu_transfer_benchmark.cu:
//   cudaMallocHost           -> hipHostMalloc (memória pinned/page-locked)
//   cudaMalloc               -> hipMalloc
//   cudaMemcpy                -> hipMemcpy (chamada bloqueante, igual à do CUDA)
//   cudaDeviceSynchronize      -> hipDeviceSynchronize
//   cudaGetDeviceProperties    -> hipGetDeviceProperties
//   cudaDeviceGetPCIBusId      -> hipDeviceGetPCIBusId
//   cudaFree / cudaFreeHost    -> hipFree / hipHostFree
//   malloc/free (pageable)     -> malloc/free (idêntico -- host normal, não
//                                  passa por nenhuma API do acelerador)
//
// Nenhuma outra decisão de desenho experimental (ordem das condições,
// alternância H2D/D2H entre repetições, janela cronometrada, verificação de
// integridade) foi alterada em relação ao benchmark CUDA — ver
// docs/metodologia.md.

#include <hip/hip_runtime.h>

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
#include <type_traits>
#include <vector>

#define HIP_CHECK(call)                                                 \
    do {                                                                \
        const hipError_t error__ = (call);                              \
        if (error__ != hipSuccess) {                                    \
            std::cerr << "HIP error: " << hipGetErrorString(error__)    \
                      << " at " << __FILE__ << ":" << __LINE__ << '\n'; \
            return 1;                                                   \
        }                                                                \
    } while (false)

struct Options {
    int repetitions = 0;
    int warmup = 0;
    std::uint64_t seed = 0;
    std::vector<std::size_t> sizes;
    std::vector<std::string> memory_modes{"pinned"};
    std::vector<int> k_levels{1};
};

struct Condition {
    std::size_t bytes;
    std::string memory_mode;
    int k;
};

struct InvalidPair {
    std::size_t bytes;
    int k;
};

struct Measurement {
    double elapsed_ms;
    double gbps;
};

template <typename T>
static std::string join(const std::vector<T>& values) {
    std::string result;
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i != 0) result += ',';
        if constexpr (std::is_same_v<T, std::string>) {
            result += values[i];
        } else {
            result += std::to_string(values[i]);
        }
    }
    return result;
}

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

static bool is_flag(const char* text) {
    return text != nullptr && text[0] == '-' && text[1] == '-';
}

static void usage(const char* program) {
    std::cerr << "usage: " << program
              << " REPETITIONS WARMUP SEED"
              << " [--memory-modes MODE [MODE ...]]"
              << " [--k-levels K [K ...]]"
              << " [--sizes] BYTES [BYTES ...]\n";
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

    bool memory_modes_set = false;
    bool k_levels_set = false;

    int i = 4;
    while (i < argc) {
        const std::string token = argv[i];

        if (token == "--memory-modes") {
            if (!memory_modes_set) {
                options.memory_modes.clear();
                memory_modes_set = true;
            }
            ++i;
            const int start = i;
            while (i < argc && !is_flag(argv[i])) {
                const std::string mode = argv[i];
                if (mode != "pageable" && mode != "pinned") {
                    std::cerr << "invalid memory mode: " << mode
                              << " (expected 'pageable' or 'pinned')\n";
                    return false;
                }
                options.memory_modes.push_back(mode);
                ++i;
            }
            if (i == start) {
                std::cerr << "--memory-modes requires at least one value\n";
                return false;
            }
            continue;
        }

        if (token == "--k-levels") {
            if (!k_levels_set) {
                options.k_levels.clear();
                k_levels_set = true;
            }
            ++i;
            const int start = i;
            while (i < argc && !is_flag(argv[i])) {
                std::uint64_t k_value = 0;
                if (!parse_u64(argv[i], k_value) || k_value == 0 ||
                    k_value > static_cast<std::uint64_t>(std::numeric_limits<int>::max())) {
                    std::cerr << "invalid k level: " << argv[i] << '\n';
                    return false;
                }
                options.k_levels.push_back(static_cast<int>(k_value));
                ++i;
            }
            if (i == start) {
                std::cerr << "--k-levels requires at least one value\n";
                return false;
            }
            continue;
        }

        // --sizes é opcional (ver comentário no topo do arquivo) -- ela
        // desambigua o caso em que --k-levels vem imediatamente antes dos
        // tamanhos, que de outra forma seriam consumidos silenciosamente
        // pelo laço de --k-levels acima (todo token sem "--" na frente vira
        // nível de k), deixando options.sizes vazio sem nenhuma mensagem de
        // erro clara.
        if (token == "--sizes") {
            ++i;
            const int start = i;
            while (i < argc && !is_flag(argv[i])) {
                std::size_t bytes = 0;
                if (!parse_size(argv[i], bytes)) {
                    std::cerr << "invalid byte size: " << argv[i] << '\n';
                    return false;
                }
                options.sizes.push_back(bytes);
                ++i;
            }
            if (i == start) {
                std::cerr << "--sizes requires at least one value\n";
                return false;
            }
            continue;
        }

        if (is_flag(argv[i])) {
            std::cerr << "unknown flag: " << argv[i] << '\n';
            return false;
        }

        std::size_t bytes = 0;
        if (!parse_size(argv[i], bytes)) {
            std::cerr << "invalid byte size: " << argv[i] << '\n';
            return false;
        }
        options.sizes.push_back(bytes);
        ++i;
    }
    if (options.sizes.empty()) {
        std::cerr << "no BYTES given (either trailing, unflagged values, or "
                     "via --sizes) -- if you used --k-levels or "
                     "--memory-modes right before the sizes on the command "
                     "line, put --sizes in front of them instead: it removes "
                     "the ambiguity between size and k values\n";
        return false;
    }
    return true;
}

static double elapsed_ms(
    const std::chrono::steady_clock::time_point& start,
    const std::chrono::steady_clock::time_point& stop) {
    return std::chrono::duration<double, std::milli>(stop - start).count();
}

// Uma única janela cronometrada cobre as K sub-chamadas de hipMemcpy que,
// juntas, transferem o total de `bytes`. BW_eff usa sempre `bytes` (o total
// lógico da condição), nunca k*bytes -- ver docs/metricas.md.
static Measurement measure_copy_chunked(
    void* destination,
    const void* source,
    std::size_t bytes,
    hipMemcpyKind kind,
    int k) {
    const std::size_t chunk_bytes = bytes / static_cast<std::size_t>(k);
    char* dst_bytes = static_cast<char*>(destination);
    const char* src_bytes = static_cast<const char*>(source);

    const auto start = std::chrono::steady_clock::now();
    for (int i = 0; i < k; ++i) {
        const std::size_t offset = static_cast<std::size_t>(i) * chunk_bytes;
        const hipError_t status = hipMemcpy(
            dst_bytes + offset, src_bytes + offset, chunk_bytes, kind);
        if (status != hipSuccess) {
            std::cerr << "HIP copy Error: " << hipGetErrorString(status)
                      << " (chunk " << (i + 1) << "/" << k << ")\n";
            std::exit(1);
        }
    }
    const auto stop = std::chrono::steady_clock::now();

    const double milliseconds = elapsed_ms(start, stop);
    const double seconds = milliseconds / 1000.0;
    const double gbps = seconds > 0.0
        ? static_cast<double>(bytes) / seconds / 1.0e9
        : 0.0;
    return {milliseconds, gbps};
}

static void print_row(
    const hipDeviceProp_t& property,
    const char* pci_bus_id,
    const std::string& host_memory,
    std::size_t bytes,
    int k,
    const char* direction,
    int repetition,
    int order_in_repetition,
    const Measurement& measurement,
    const char* integrity_status) {
    std::cout << '"' << property.name << "\","
              << '"' << pci_bus_id << "\","
              << host_memory << ',' << bytes << ',' << k << ',' << direction << ','
              << repetition << ',' << order_in_repetition << ','
              << std::fixed << std::setprecision(6)
              << measurement.elapsed_ms << ','
              << measurement.gbps << ",OK," << integrity_status << '\n';
}

int main(int argc, char** argv) {
    Options options;
    if (!parse_options(argc, argv, options)) return 2;

    // Validação de desenho: toda combinação (bytes, k) precisa dividir sem
    // resto. Falha rápido, antes de tocar em HIP, em vez de fatiar de forma
    // desigual ou descartar condições em silêncio (docs/metricas.md, K).
    std::vector<InvalidPair> invalid_pairs;
    for (const std::size_t bytes : options.sizes) {
        for (const int k : options.k_levels) {
            if (bytes % static_cast<std::size_t>(k) != 0) {
                invalid_pairs.push_back({bytes, k});
            }
        }
    }
    if (!invalid_pairs.empty()) {
        std::cerr << "ERROR: bytes not evenly divisible by k for "
                  << invalid_pairs.size() << " (bytes,k) combination(s):\n";
        for (const auto& pair : invalid_pairs) {
            std::cerr << "  bytes=" << pair.bytes << " k=" << pair.k << '\n';
        }
        std::cerr << "Choose a (--sizes, --k-levels) grid with no remainder "
                     "for every combination.\n";
        return 2;
    }

    int device = 0;
    HIP_CHECK(hipGetDevice(&device));

    hipDeviceProp_t property{};
    HIP_CHECK(hipGetDeviceProperties(&property, device));

    char pci_bus_id[32] = {};
    HIP_CHECK(hipDeviceGetPCIBusId(
        pci_bus_id, static_cast<int>(sizeof(pci_bus_id)), device));

    // Inicializa o contexto fora das regiões medidas.
    HIP_CHECK(hipFree(nullptr));

    std::mt19937_64 engine(options.seed);

    std::cerr << "benchmark=cmp223_gpu_transfer\n"
              << "accelerator=AMD/ROCm(HIP)\n"
              << "gpu_name=" << property.name << '\n'
              << "pci_bus_id=" << pci_bus_id << '\n'
              << "compute_capability=" << property.major << '.'
              << property.minor << '\n'
              << "host_memory_modes=" << join(options.memory_modes) << '\n'
              << "k_levels=" << join(options.k_levels) << '\n'
              << "sizes_bytes=" << join(options.sizes) << '\n'
              << "repetitions=" << options.repetitions << '\n'
              << "warmup=" << options.warmup << '\n'
              << "seed=" << options.seed << '\n'
              << "timer=std::chrono::steady_clock\n"
              << "timed_operation=blocking hipMemcpy only "
                 "(a single timer spans all k sub-calls of a condition)\n"
              << "condition_order=randomized_for_each_repetition_by_seed "
                 "(bytes x memory_mode x k, jointly)\n"
              << "pcie_metadata=collect_with_external_preflight\n";

    std::cout << "gpu_name,pci_bus_id,host_memory,bytes,k,direction,"
              << "repetition,order_in_repetition,elapsed_ms,GBps,"
              << "operation_status,integrity_status\n";

    std::vector<Condition> base_conditions;
    for (const std::size_t bytes : options.sizes) {
        for (const std::string& memory_mode : options.memory_modes) {
            for (const int k : options.k_levels) {
                base_conditions.push_back({bytes, memory_mode, k});
            }
        }
    }

    for (int repetition = 1;
         repetition <= options.repetitions;
         ++repetition) {
        std::vector<Condition> ordered_conditions = base_conditions;
        std::shuffle(ordered_conditions.begin(), ordered_conditions.end(), engine);
        const bool h2d_first = (repetition % 2) == 1;

        for (const Condition& condition : ordered_conditions) {
            const std::size_t bytes = condition.bytes;
            const std::string& memory_mode = condition.memory_mode;
            const int k = condition.k;
            const bool pinned = (memory_mode == "pinned");

            void* h_src = nullptr;
            void* h_dst = nullptr;
            void* d_buffer = nullptr;

            if (pinned) {
                HIP_CHECK(hipHostMalloc(&h_src, bytes, hipHostMallocDefault));
                HIP_CHECK(hipHostMalloc(&h_dst, bytes, hipHostMallocDefault));
            } else {
                h_src = std::malloc(bytes);
                h_dst = std::malloc(bytes);
                if (h_src == nullptr || h_dst == nullptr) {
                    std::cerr << "malloc failed for pageable host buffer, bytes="
                              << bytes << '\n';
                    return 1;
                }
            }
            HIP_CHECK(hipMalloc(&d_buffer, bytes));

            std::memset(h_src, 0xA5, bytes);
            std::memset(h_dst, 0x00, bytes);

            // Aquecimento: não entra no CSV.
            for (int w = 0; w < options.warmup; ++w) {
                HIP_CHECK(hipMemcpy(
                    d_buffer, h_src, bytes, hipMemcpyHostToDevice));
                HIP_CHECK(hipMemcpy(
                    h_dst, d_buffer, bytes, hipMemcpyDeviceToHost));
            }
            HIP_CHECK(hipDeviceSynchronize());

            // Garante conteúdo conhecido para uma eventual primeira medição D2H.
            HIP_CHECK(hipMemcpy(
                d_buffer, h_src, bytes, hipMemcpyHostToDevice));
            HIP_CHECK(hipDeviceSynchronize());

            // Lambda para verificação pós-H2D (fora da janela cronometrada).
            auto verify_h2d_post = [&]() -> int {
                std::memset(h_dst, 0x00, bytes);
                HIP_CHECK(hipMemcpy(
                    h_dst, d_buffer, bytes, hipMemcpyDeviceToHost));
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
                HIP_CHECK(hipDeviceSynchronize());
                const Measurement h2d = measure_copy_chunked(
                    d_buffer, h_src, bytes, hipMemcpyHostToDevice, k);
                print_row(property, pci_bus_id, memory_mode, bytes, k, "H2D",
                          repetition, 1, h2d,
                          "NOT_DIRECTLY_CHECKED");

                // Verifica H2D após medição, fora da janela
                if (verify_h2d_post() != 0) return 4;

                HIP_CHECK(hipDeviceSynchronize());
                std::memset(h_dst, 0x00, bytes);
                const Measurement d2h = measure_copy_chunked(
                    h_dst, d_buffer, bytes, hipMemcpyDeviceToHost, k);
                const bool valid = std::memcmp(h_src, h_dst, bytes) == 0;
                print_row(property, pci_bus_id, memory_mode, bytes, k, "D2H",
                          repetition, 2, d2h,
                          valid ? "PASS" : "FAIL");
                if (!valid) {
                    std::cerr << "verification=FAIL bytes=" << bytes
                              << " direction=D2H repetition=" << repetition << '\n';
                    return 4;
                }
            } else {
                // Par: D2H primeiro
                HIP_CHECK(hipDeviceSynchronize());
                std::memset(h_dst, 0x00, bytes);
                const Measurement d2h = measure_copy_chunked(
                    h_dst, d_buffer, bytes, hipMemcpyDeviceToHost, k);
                const bool valid = std::memcmp(h_src, h_dst, bytes) == 0;
                print_row(property, pci_bus_id, memory_mode, bytes, k, "D2H",
                          repetition, 1, d2h,
                          valid ? "PASS" : "FAIL");
                if (!valid) {
                    std::cerr << "verification=FAIL bytes=" << bytes
                              << " direction=D2H repetition=" << repetition << '\n';
                    return 4;
                }

                HIP_CHECK(hipDeviceSynchronize());
                const Measurement h2d = measure_copy_chunked(
                    d_buffer, h_src, bytes, hipMemcpyHostToDevice, k);
                print_row(property, pci_bus_id, memory_mode, bytes, k, "H2D",
                          repetition, 2, h2d,
                          "NOT_DIRECTLY_CHECKED");

                // Verifica H2D após medição, fora da janela
                if (verify_h2d_post() != 0) return 4;
            }

            HIP_CHECK(hipFree(d_buffer));
            if (pinned) {
                HIP_CHECK(hipHostFree(h_src));
                HIP_CHECK(hipHostFree(h_dst));
            } else {
                std::free(h_src);
                std::free(h_dst);
            }
        }
    }

    std::cerr << "benchmark_status=PASS\n";
    return 0;
}
