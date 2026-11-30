#include <algorithm>
#include <array>
#include <bit>
#include <charconv>
#include <cstdint>
#include <iostream>
#include <string_view>
#include <vector>

using Mask = unsigned __int128;
constexpr int block = 12;
constexpr int limit = (1 << block) - 1;
std::array<int, 1 << block> local_capacity;

Mask bit(int i) { return Mask(1) << i; }
int index_of(Mask m) {
    auto low = std::uint64_t(m);
    return low ? std::countr_zero(low) : 64 + std::countr_zero(std::uint64_t(m >> 64));
}
int count(Mask m) {
    return std::popcount(std::uint64_t(m)) + std::popcount(std::uint64_t(m >> 64));
}
void local_bounds() {
    // Compute the largest ordinary progression-free submask of every 12-bit mask.
    for (int m = 0; m <= limit; ++m) {
        bool valid = true;
        for (int d = 1; d <= (block - 1) / 2; ++d)
            if (m & (m >> d) & (m >> (2 * d)))
                valid = false;
        local_capacity[m] = valid ? std::popcount(unsigned(m)) : 0;
    }
    for (int j = 0; j < block; ++j)
        for (int m = 0; m <= limit; ++m)
            if (m & (1 << j))
                local_capacity[m] =
                    std::max(local_capacity[m], local_capacity[m ^ (1 << j)]);
}
int bound(Mask candidates) {
    // Ignoring progressions between blocks gives an upper bound for their union.
    int cap = 0;
    while (candidates) {
        cap += local_capacity[int(candidates & limit)];
        candidates >>= block;
    }
    return cap;
}
struct Period {
    int p, target, w, quota, groups;
    std::vector<std::vector<Mask>> thirds;
    std::vector<Mask> pairs;
    std::vector<std::vector<std::array<Mask, 16>>> lut;
    Mask banned = 0;
    Mask witness = 0;
    std::uint64_t leaves = 0;
    std::uint64_t nodes = 0;
    Period(int period, int required)
        : p(period), target(required), w(std::min(28, p)), quota((w * target + p - 1) / p),
          groups((p + 3) / 4), thirds(p, std::vector<Mask>(p)), pairs(p),
          lut(p, std::vector<std::array<Mask, 16>>(groups)) {
        for (int start = 0; start < p; ++start)
            for (int d = 1; d <= 27; ++d) {
                int a = start, b = (start + d) % p, c = (start + 2 * d) % p;
                if (a == b && b == c) {
                    banned |= bit(a);
                    continue;
                }
                if (a == c) {
                    pairs[a] |= bit(b);
                    pairs[b] |= bit(a);
                    continue;
                }
                int v[3] = {a, b, c};
                for (int i = 0; i < 3; ++i)
                    for (int j = 0; j < 3; ++j)
                        if (i != j)
                            thirds[v[i]][v[j]] |= bit(v[3 - i - j]);
            }
        // Cache the conflicts created by each site paired with a four-site mask.
        for (int i = 0; i < p; ++i)
            for (int g = 0; g < groups; ++g)
                for (int s = 1; s < 16; ++s) {
                    int b = std::countr_zero(unsigned(s)), j = 4 * g + b;
                    lut[i][g][s] = lut[i][g][s ^ (1 << b)] | (j < p ? thirds[i][j] : 0);
                }
    }
    Mask conflicts(Mask picked, int i) const {
        Mask result = pairs[i];
        int g = 0;
        while (picked) {
            result |= lut[i][g++][int(picked & 15)];
            picked >>= 4;
        }
        return result;
    }
    bool right(Mask allowed, Mask picked, int need) {
        ++nodes;
        if (need == 0) {
            witness = picked;
            return true;
        }
        while (count(allowed) >= need) {
            if (bound(allowed) < need)
                return false;
            Mask b = allowed & -allowed;
            allowed ^= b;
            if (right(allowed & ~conflicts(picked, index_of(b)), picked | b, need - 1))
                return true;
        }
        return false;
    }
    bool left(Mask open, Mask remainder, Mask picked, int n) {
        // A qualifying prefix has a single suffix search, even if it has children.
        if (n >= quota) {
            ++leaves;
            if (right(remainder, picked, target - n))
                return true;
        }
        while (open && n < target && n + bound(open) >= quota) {
            Mask b = open & -open;
            open ^= b;
            Mask excluded = conflicts(picked, index_of(b));
            if (left(open & ~excluded, remainder & ~excluded, picked | b, n + 1))
                return true;
        }
        return false;
    }
    void run() {
        Mask first = bit(w) - 1, all = bit(p) - 1;
        bool found = left(first & ~banned, all & ~first & ~banned, 0, 0);
        std::cout << p << ',' << target << ',' << quota << ',' << leaves << ',' << nodes
                  << ',' << found << ',';
        for (int i = 0; i < p; ++i)
            if (witness & bit(i))
                std::cout << i << ' ';
        std::cout << std::endl;
    }
};

int parse_positive(std::string_view text) {
    int value = 0;
    const char *end = text.data() + text.size();
    auto result = std::from_chars(text.data(), end, value);
    return result.ec == std::errc{} && result.ptr == end && value > 0 ? value : 0;
}

int main(int argc, char **argv) {
    if (argc != 3 && argc != 4) {
        std::cerr << "Usage: bounded_period FIRST LAST [TARGET]\n";
        return 2;
    }
    int first = parse_positive(argv[1]), last = parse_positive(argv[2]);
    int fixed_target = argc == 4 ? parse_positive(argv[3]) : 0;
    if (first < 1 || first > last || last >= 128 ||
        (argc == 4 && (fixed_target == 0 || fixed_target > first))) {
        std::cerr << "Require 1 <= FIRST <= LAST <= 127 and, if supplied, 1 <= TARGET <= FIRST.\n";
        return 2;
    }
    local_bounds();
    std::cout << "period,target,quota,prefixes,right_nodes,found,witness" << std::endl;
    for (int p = first; p <= last; ++p) {
        int target = argc == 4 ? fixed_target : 2 * p / 7 + 1;
        Period(p, target).run();
    }
}
