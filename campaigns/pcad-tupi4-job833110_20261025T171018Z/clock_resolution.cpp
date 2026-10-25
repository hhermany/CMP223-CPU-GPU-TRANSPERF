#include <chrono>
#include <time.h>
#include <algorithm>
#include <iostream>
#include <vector>
int main() {
    using Clock = std::chrono::steady_clock;
    timespec resolution{};
    if (clock_getres(CLOCK_MONOTONIC, &resolution) != 0) return 2;
    std::vector<long long> gaps;
    gaps.reserve(200000);
    long zero = 0, negative = 0;
    for (int i = 0; i < 200000; ++i) {
        auto begin = Clock::now();
        auto end = Clock::now();
        auto gap = std::chrono::duration_cast<std::chrono::nanoseconds>(end - begin).count();
        if (gap > 0) gaps.push_back(gap);
        else if (gap == 0) ++zero;
        else ++negative;
    }
    if (gaps.empty()) return 3;
    std::sort(gaps.begin(), gaps.end());
    std::cout << "is_steady=" << Clock::is_steady
              << " declared_resolution_ns=" << resolution.tv_sec * 1000000000LL + resolution.tv_nsec
              << " empty_pair_min_positive_ns=" << gaps.front()
              << " empty_pair_median_ns=" << gaps[gaps.size() / 2]
              << " empty_pair_p99_ns=" << gaps[gaps.size() * 99 / 100]
              << " zero=" << zero << " negative=" << negative << '\n';
    return negative ? 4 : 0;
}
