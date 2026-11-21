// Current prospective protocol v3. Historical v2 remains in benchmark/ unchanged.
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
//   D — direção: H2D e D2H (sempre ambas).
//   K — granularidade: em quantas chamadas de hipMemcpy o mesmo total de B
//       bytes é dividido (--k-levels). BW_eff é sempre B/T, nunca (K*B)/T.
//
// Randomização (2026-09-10, corrigida a partir de auditoria de Henrique):
// D agora é sorteada JUNTO com B, M e K, como uma condição só, em vez de
// alternar deterministicamente por paridade da repetição (esquema antigo,
// usado até a rodada 18). Antes, o "sorteio" só cobria (bytes, memory_mode,
// k) -- a ordem H2D/D2H dentro de cada repetição era fixa (ímpar: H2D
// primeiro; par: D2H primeiro), o que não é uma randomização de fato desse
// fator. Isso importa porque o projeto trata D como fator manipulado do
// desenho fatorial (a mesma categoria de B, M e K) -- um fator manipulado
// cuja ordem de apresentação segue um padrão fixo, e não um sorteio, é
// inconsistente com essa classificação. Agora cada uma das C = |B|*|M|*|K|*2
// condições (H2D e D2H tratadas como condições distintas, não como um par
// medido dentro da mesma alocação de buffers) é sorteada de forma
// independente a cada repetição, pelo mesmo gerador único (mt19937_64,
// semeado por SEED, reutilizado/avançado entre repetições -- mesmo
// mecanismo de antes, só que agora sorteando também a direção). Ver a mesma
// nota, com o mesmo texto, em gpu_transfer_benchmark.cu.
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
// Nenhuma outra decisão de desenho experimental (randomização das condições
// -- agora incluindo direção, ver nota acima --, janela cronometrada,
// verificação de integridade) foi alterada em relação ao benchmark CUDA —
// ver docs/metodologia.md.

#include <hip/hip_runtime.h>

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fstream>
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
    // Rodadas de aquecimento (protocolo v3.1, 21/11/2026): passadas completas pela grade
    // antes das repetições formais, fora dos dados formais. 0 = comportamento v3 original.
    int warmup_rounds = 0;
    std::string warmup_out;
    std::string pci_bus_id;  // v3.2: GPU escolhida pelo endereço PCI; vazio = device padrão
};

// Uma condição agora é a combinação completa (bytes, memory_mode, k,
// direction) -- D deixou de ser tratada à parte (ver nota de randomização no
// topo do arquivo). Cada condição mede UMA direção só.
struct Condition {
    std::size_t bytes;
    std::string memory_mode;
    int k;
    std::string direction;  // "H2D" ou "D2H"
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
              << " [--warmup-rounds R --warmup-out PATH]"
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
        if (token == "--warmup-rounds") {
            std::uint64_t rounds = 0;
            if (i + 1 >= argc || !parse_u64(argv[i + 1], rounds) ||
                rounds > 1000) {
                std::cerr << "--warmup-rounds requires an integer in [0, 1000]\n";
                return false;
            }
            options.warmup_rounds = static_cast<int>(rounds);
            i += 2;
            continue;
        }

        if (token == "--pci-bus-id") {
            if (i + 1 >= argc || is_flag(argv[i + 1])) {
                std::cerr << "--pci-bus-id requires an address (e.g. 0000:05:00.0)\n";
                return false;
            }
            options.pci_bus_id = argv[i + 1];
            i += 2;
            continue;
        }

        if (token == "--warmup-out") {
            if (i + 1 >= argc || is_flag(argv[i + 1])) {
                std::cerr << "--warmup-out requires a path\n";
                return false;
            }
            options.warmup_out = argv[i + 1];
            i += 2;
            continue;
        }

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
    if (options.warmup_rounds > 0 && options.warmup_out.empty()) {
        std::cerr << "--warmup-rounds > 0 requires --warmup-out PATH "
                     "(warm-up rows never go to the formal CSV)\n";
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
// Diagnóstico explícito separado: timestamps por hip alteram o custo medido.
static bool trace_enabled() { return std::getenv("CMP223_TRACE") != nullptr; }
static bool trace_chunks() { const char* mode=std::getenv("CMP223_TRACE"); return mode && std::strcmp(mode,"chunks")==0; }
static long long trace_ns() {
 return std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
}
struct AggregateTraceEvent { const char* event; long long begin, end; int rep, order, chunks; std::size_t bytes; };
static std::vector<AggregateTraceEvent> aggregate_trace;
static void prepare_trace_buffer(std::size_t conditions, int repetitions) {
 if (!trace_enabled() || trace_chunks()) return;
 const std::size_t maximum_events=1000000;
 if (conditions>maximum_events/3/static_cast<std::size_t>(repetitions)) {
  std::cerr << "Aggregate trace exceeds bounded buffer capacity\n"; std::exit(2);
 }
 aggregate_trace.reserve(3*conditions*static_cast<std::size_t>(repetitions));
}
static void append_trace(AggregateTraceEvent event) {
 if(aggregate_trace.size()==aggregate_trace.capacity()) {
  std::cerr << "Aggregate trace buffer overflow; incomplete trace\n"; std::exit(2);
 }
 aggregate_trace.push_back(event);
}
static void trace_condition(const char* event, int rep, int order) {
 if (!trace_enabled()) return;
 if (trace_chunks()) std::cerr << "TRACE {\"event\":\"" << event << "\",\"repetition\":" << rep << ",\"condition_order\":" << order << ",\"monotonic_ns\":" << trace_ns() << "}\n";
 else append_trace({event,trace_ns(),0,rep,order,0,0});
}
static void flush_aggregate_trace() {
 for(const auto& e:aggregate_trace) {
  std::cerr << "TRACE {\"event\":\"" << e.event << "\"";
  if(std::strcmp(e.event,"transfer_complete")==0)
   std::cerr << ",\"chunks\":" << e.chunks << ",\"bytes\":" << e.bytes << ",\"begin_ns\":" << e.begin << ",\"end_ns\":" << e.end << ",\"status\":0";
  else std::cerr << ",\"repetition\":" << e.rep << ",\"condition_order\":" << e.order << ",\"monotonic_ns\":" << e.begin;
  std::cerr << "}\n";
 }
}
static void completion_sync() { const auto status=hipDeviceSynchronize(); if(status!=hipSuccess) { std::cerr << "Completion sync failed: " << hipGetErrorString(status) << "\n"; std::exit(1); } }
static Measurement measure_copy_trace(void* dst, const void* src, std::size_t bytes, hipMemcpyKind kind, int k) {
 struct Event { long long begin, end; int status; };
 std::vector<Event> events; events.reserve(k);
 completion_sync();
 auto begin=std::chrono::steady_clock::now();
 for(int i=0;i<k;++i) {
  auto b=trace_ns();
  hipError_t status=hipMemcpy(static_cast<char*>(dst)+i*(bytes/k),static_cast<const char*>(src)+i*(bytes/k),bytes/k,kind);
  auto e=trace_ns(); events.push_back({b,e,static_cast<int>(status)});
  if(status!=hipSuccess) std::exit(1);
 }
 completion_sync();
 auto end=std::chrono::steady_clock::now();
 for(int i=0;i<k;++i) std::cerr << "TRACE {\"event\":\"hipMemcpy\",\"chunk\":" << i+1 << ",\"chunk_bytes\":" << bytes/k << ",\"kind\":" << static_cast<int>(kind) << ",\"begin_ns\":" << events[i].begin << ",\"end_ns\":" << events[i].end << ",\"status\":" << events[i].status << "}\n";
 double ms=elapsed_ms(begin,end); return {ms,static_cast<double>(bytes)/(ms*1.0e6)};
}

static Measurement measure_copy_chunked(
    void* destination,
    const void* source,
    std::size_t bytes,
    hipMemcpyKind kind,
    int k) {
    if (trace_chunks()) return measure_copy_trace(destination, source, bytes, kind, k);
    const std::size_t chunk_bytes = bytes / static_cast<std::size_t>(k);
    char* dst_bytes = static_cast<char*>(destination);
    const char* src_bytes = static_cast<const char*>(source);

    completion_sync();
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
    completion_sync();
    const auto stop = std::chrono::steady_clock::now();

    // Aggregate event reuses measurement timestamps: no probes inside the copy loop.
    // Serialization happens after completion and outside the measured window.
    if (trace_enabled()) {
        const auto begin_ns=std::chrono::duration_cast<std::chrono::nanoseconds>(start.time_since_epoch()).count();
        const auto end_ns=std::chrono::duration_cast<std::chrono::nanoseconds>(stop.time_since_epoch()).count();
        append_trace({"transfer_complete",begin_ns,end_ns,0,0,k,bytes});
    }
    const double milliseconds = elapsed_ms(start, stop);
    const double seconds = milliseconds / 1000.0;
    const double gbps = seconds > 0.0
        ? static_cast<double>(bytes) / seconds / 1.0e9
        : 0.0;
    return {milliseconds, gbps};
}

// Protocol completion-sync-v3-integrity. Preparation is outside timing.
// Position/generation pattern and bytewise complementary sentinel are required.
static void prepare_pattern(void* expected_buffer, void* sentinel_buffer,
                            std::size_t bytes, std::uint64_t generation) {
    auto* expected = static_cast<unsigned char*>(expected_buffer);
    auto* sentinel = static_cast<unsigned char*>(sentinel_buffer);
    for (std::size_t pos = 0; pos < bytes; pos += sizeof(std::uint64_t)) {
        std::uint64_t z = pos / sizeof(std::uint64_t) +
            0x9e3779b97f4a7c15ULL * (generation + 1ULL);
        z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
        z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
        z ^= z >> 31;
        const std::size_t count = std::min(sizeof(z), bytes - pos);
        std::memcpy(expected + pos, &z, count);
    }
    for (std::size_t pos = 0; pos < bytes; ++pos)
        sentinel[pos] = expected[pos] ^ 0xff;
}

static const char* const kCsvHeader =
    "gpu_name,pci_bus_id,host_memory,bytes,k,direction,"
    "repetition,condition_order,elapsed_ms,GBps,"
    "operation_status,integrity_status\n";

static void print_row(
    std::ostream& out,
    const hipDeviceProp_t& property,
    const char* pci_bus_id,
    const std::string& host_memory,
    std::size_t bytes,
    int k,
    const char* direction,
    int repetition,
    int condition_order,
    const Measurement& measurement,
    const char* integrity_status) {
    out << '"' << property.name << "\","
              << '"' << pci_bus_id << "\","
              << host_memory << ',' << bytes << ',' << k << ',' << direction << ','
              << repetition << ',' << condition_order << ','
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
    if (!options.pci_bus_id.empty()) {
        HIP_CHECK(hipDeviceGetByPCIBusId(&device, options.pci_bus_id.c_str()));
        HIP_CHECK(hipSetDevice(device));
    }
    HIP_CHECK(hipGetDevice(&device));

    hipDeviceProp_t property{};
    HIP_CHECK(hipGetDeviceProperties(&property, device));

    char pci_bus_id[32] = {};
    HIP_CHECK(hipDeviceGetPCIBusId(
        pci_bus_id, static_cast<int>(sizeof(pci_bus_id)), device));

    // Inicializa o contexto fora das regiões medidas.
    HIP_CHECK(hipFree(nullptr));

    std::mt19937_64 engine(options.seed);

    // C = |sizes| * |memory_modes| * |k_levels| * 2 (H2D e D2H) --
    // ver docs/metricas.md, "Notação: níveis, condições e repetições".
    const std::size_t conditions_per_repetition =
        options.sizes.size() * options.memory_modes.size() *
        options.k_levels.size() * 2;

    std::cerr << "protocol=completion-sync-v3-integrity\n"
              << "integrity=position-generation-pattern; complementary-sentinel; post-check-before-row\n"
              << "warmup_semantics=full-B-pairs-H2D-D2H-before-v3-preparation\n"
              << "benchmark=cmp223_gpu_transfer\n"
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
              << "warmup_rounds=" << options.warmup_rounds << '\n'
              << "device_selection=" << (options.pci_bus_id.empty() ? std::string("default-device") : "pci-bus-id:" + options.pci_bus_id) << '\n'
              << "warmup_rounds_semantics=full-grid-rounds-before-formal-repetitions; "
                 "same per-condition procedure; separate RNG stream (formal order for a "
                 "seed is unchanged); rows only in warmup-out, repetition<=0\n"
              << "protocol_revision=v3.2-warmup-rounds-pci-bus-id\n"
              << "seed=" << options.seed << '\n'
              << "conditions_per_repetition=" << conditions_per_repetition << '\n'
              << "timer=std::chrono::steady_clock\n"
              << "timed_operation=K hipMemcpy plus final hipDeviceSynchronize; pre-sync excluded "
                 "(a single timer spans all k sub-calls of a condition)\n"
              << "condition_order=randomized_for_each_repetition_by_seed "
                 "(bytes x memory_mode x k x direction, jointly -- direction "
                 "included in the shuffle since 2026-09-10; before, it "
                 "alternated by repetition parity, not randomized)\n"
              << "pcie_metadata=collect_with_external_preflight\n";

    std::cout << kCsvHeader;

    // base_conditions agora é o cruzamento completo B x M x K x D -- cada
    // direção é uma condição própria, não mais um par medido dentro da
    // mesma alocação de buffers (ver nota de randomização no topo do
    // arquivo).
    std::vector<Condition> base_conditions;
    for (const std::size_t bytes : options.sizes) {
        for (const std::string& memory_mode : options.memory_modes) {
            for (const int k : options.k_levels) {
                base_conditions.push_back({bytes, memory_mode, k, "H2D"});
                base_conditions.push_back({bytes, memory_mode, k, "D2H"});
            }
        }
    }

    prepare_trace_buffer(base_conditions.size(), options.repetitions + options.warmup_rounds);

    // Uma condição completa: alocação, aquecimento por condição, preparação, janela
    // cronometrada, pós-check e linha no CSV `out`. Usada igual nas rodadas de
    // aquecimento e nas repetições formais (protocolo v3.1).
    auto run_condition = [&](const Condition& condition, int repetition,
                             int condition_order, std::uint64_t generation,
                             std::ostream& out, bool formal) -> int {
        if (formal) trace_condition("condition_begin", repetition, condition_order);
        const std::size_t bytes = condition.bytes;
        const std::string& memory_mode = condition.memory_mode;
        const int k = condition.k;
        const bool pinned = (memory_mode == "pinned");
        const bool is_h2d = (condition.direction == "H2D");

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

        // Aquecimento: não entra no CSV. Continua cobrindo as duas
        // direções mesmo quando a condição atual só mede uma -- o
        // objetivo do aquecimento é estabilizar o estado do driver/
        // alocador para este (bytes, memory_mode), não só para a
        // direção que será medida.
        for (int w = 0; w < options.warmup; ++w) {
            HIP_CHECK(hipMemcpy(
                d_buffer, h_src, bytes, hipMemcpyHostToDevice));
            HIP_CHECK(hipMemcpy(
                h_dst, d_buffer, bytes, hipMemcpyDeviceToHost));
        }
        HIP_CHECK(hipDeviceSynchronize());

        // v3: independent expected bytes and complementary destination.
        // The generation is computed by the caller (formal or warm-up stream).
        prepare_pattern(h_src, h_dst, bytes, generation);
        HIP_CHECK(hipMemcpy(d_buffer, is_h2d ? h_dst : h_src, bytes,
                              hipMemcpyHostToDevice));
        HIP_CHECK(hipDeviceSynchronize());

        if (is_h2d) {
            HIP_CHECK(hipDeviceSynchronize());
            const Measurement h2d = measure_copy_chunked(
                d_buffer, h_src, bytes, hipMemcpyHostToDevice, k);

            // Verificação pós-H2D, fora da janela cronometrada.
            HIP_CHECK(hipMemcpy(
                h_dst, d_buffer, bytes, hipMemcpyDeviceToHost));
            const bool h2d_integrity_ok =
                (std::memcmp(h_src, h_dst, bytes) == 0);
            if (!h2d_integrity_ok) {
                std::cerr << "verification=FAIL bytes=" << bytes
                          << " stage=H2D_post_check\n";
                return 4;
            }
            print_row(out, property, pci_bus_id, memory_mode, bytes, k, "H2D",
                      repetition, condition_order, h2d, "PASS");
        } else {
            HIP_CHECK(hipDeviceSynchronize());
            const Measurement d2h = measure_copy_chunked(
                h_dst, d_buffer, bytes, hipMemcpyDeviceToHost, k);
            const bool valid = std::memcmp(h_src, h_dst, bytes) == 0;
            print_row(out, property, pci_bus_id, memory_mode, bytes, k, "D2H",
                      repetition, condition_order, d2h,
                      valid ? "PASS" : "FAIL");
            if (!valid) {
                std::cerr << "verification=FAIL bytes=" << bytes
                          << " direction=D2H repetition=" << repetition << '\n';
                return 4;
            }
        }

        HIP_CHECK(hipFree(d_buffer));
        if (pinned) {
            HIP_CHECK(hipHostFree(h_src));
            HIP_CHECK(hipHostFree(h_dst));
        } else {
            std::free(h_src);
            std::free(h_dst);
        }
        if (formal) trace_condition("condition_end", repetition, condition_order);
        return 0;
    };

    // Rodadas de aquecimento: passadas completas pela grade, em ordem sorteada por
    // um gerador próprio, ANTES das repetições formais. As linhas vão só para
    // --warmup-out (repetição <= 0). A ordem formal para uma semente não muda.
    if (options.warmup_rounds > 0) {
        std::ofstream warm(options.warmup_out);
        if (!warm) {
            std::cerr << "cannot open --warmup-out " << options.warmup_out << '\n';
            return 2;
        }
        warm << kCsvHeader;
        const std::uint64_t warm_seed = options.seed ^ 0x5741524D55505244ULL;
        std::mt19937_64 warm_engine(warm_seed);
        for (int round = 1; round <= options.warmup_rounds; ++round) {
            std::vector<Condition> ordered_conditions = base_conditions;
            std::shuffle(ordered_conditions.begin(), ordered_conditions.end(), warm_engine);
            int condition_order = 0;
            for (const Condition& condition : ordered_conditions) {
                ++condition_order;
                const std::uint64_t generation = warm_seed +
                    (static_cast<std::uint64_t>(round) - 1ULL) * conditions_per_repetition +
                    static_cast<std::uint64_t>(condition_order);
                const int status = run_condition(condition, round - options.warmup_rounds,
                                                 condition_order, generation, warm, false);
                if (status != 0) return status;
            }
        }
        warm.flush();
        if (!warm) {
            std::cerr << "write error on --warmup-out\n";
            return 2;
        }
        std::cerr << "warmup_rounds_completed=" << options.warmup_rounds << '\n';
    }

    for (int repetition = 1;
         repetition <= options.repetitions;
         ++repetition) {
        std::vector<Condition> ordered_conditions = base_conditions;
        std::shuffle(ordered_conditions.begin(), ordered_conditions.end(), engine);

        int condition_order = 0;
        for (const Condition& condition : ordered_conditions) {
            ++condition_order;
            const std::uint64_t generation = options.seed ^
                ((static_cast<std::uint64_t>(repetition) - 1ULL) *
                 conditions_per_repetition + static_cast<std::uint64_t>(condition_order));
            const int status = run_condition(condition, repetition, condition_order,
                                             generation, std::cout, true);
            if (status != 0) return status;
        }
    }

    flush_aggregate_trace();
    std::cerr << "benchmark_status=PASS\n";
    return 0;
}
