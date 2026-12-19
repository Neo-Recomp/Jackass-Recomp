#include "texreplace.hpp"

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <mutex>
#include <string>
#include <unordered_map>
#include <unordered_set>

#include "ps2/os.hpp"

namespace ps2::gs::gpu::texreplace {

namespace {

namespace fs = std::filesystem;

constexpr std::uint32_t kPSMCT32 = 0x00u;
constexpr std::uint32_t kPSMCT24 = 0x01u;
constexpr std::uint32_t kPSMCT16 = 0x02u;
constexpr std::uint32_t kPSMCT16S = 0x0Au;
constexpr std::uint32_t kPSMT8 = 0x13u;
constexpr std::uint32_t kPSMT4 = 0x14u;

struct Replacement {
    bool is_tga = false;
    std::uint32_t w = 0;
    std::uint32_t h = 0;
    std::vector<std::uint8_t> bytes;  // raw PS2 bytes if !is_tga, else top-down BGRA32
};

bool g_inited = false;
bool g_active = false;
fs::path g_dump_dir;
std::unordered_set<std::uint64_t> g_dumped;
std::unordered_map<std::uint64_t, Replacement> g_replacements;
std::mutex g_mutex;

std::uint64_t hash_texture(std::uint32_t psm, std::uint32_t w, std::uint32_t h, const std::uint8_t *data, std::size_t size) {
    std::uint64_t h64 = 14695981039346656037ull;
    auto mix = [&](std::uint64_t v) {
        for (int i = 0; i < 8; ++i) {
            h64 ^= (v >> (i * 8)) & 0xFFu;
            h64 *= 1099511628211ull;
        }
    };
    mix(psm);
    mix(w);
    mix(h);
    for (std::size_t i = 0; i < size; ++i) {
        h64 ^= data[i];
        h64 *= 1099511628211ull;
    }
    return h64;
}

bool parse_hex_prefix(const std::string &stem, std::uint64_t &out_hash) {
    if (stem.size() < 16) return false;
    std::uint64_t v = 0;
    for (int i = 0; i < 16; ++i) {
        const char c = stem[i];
        std::uint64_t d = 0;
        if (c >= '0' && c <= '9') d = static_cast<std::uint64_t>(c - '0');
        else if (c >= 'a' && c <= 'f') d = static_cast<std::uint64_t>(10 + c - 'a');
        else if (c >= 'A' && c <= 'F') d = static_cast<std::uint64_t>(10 + c - 'A');
        else return false;
        v = (v << 4) | d;
    }
    if (stem.size() > 16 && stem[16] != '_') return false;
    out_hash = v;
    return true;
}

// Reads uncompressed 32-bit BGRA TGA (top-left or bottom-left origin) into top-down BGRA32.
bool load_tga_bgra32(const fs::path &path, std::uint32_t &out_w, std::uint32_t &out_h, std::vector<std::uint8_t> &out) {
    std::ifstream f(path, std::ios::binary);
    if (!f) return false;
    std::uint8_t hdr[18]{};
    f.read(reinterpret_cast<char *>(hdr), 18);
    if (f.gcount() != 18) return false;
    const std::uint8_t id_len = hdr[0];
    const std::uint8_t img_type = hdr[2];
    const std::uint16_t w = static_cast<std::uint16_t>(hdr[12] | (hdr[13] << 8));
    const std::uint16_t h = static_cast<std::uint16_t>(hdr[14] | (hdr[15] << 8));
    const std::uint8_t bpp = hdr[16];
    const std::uint8_t desc = hdr[17];
    if (img_type != 2 || bpp != 32 || w == 0 || h == 0) return false;
    if (id_len) f.seekg(id_len, std::ios::cur);
    const std::size_t n = static_cast<std::size_t>(w) * h * 4u;
    if (n > kMaxBytes * 4u) return false;
    std::vector<std::uint8_t> raw(n);
    f.read(reinterpret_cast<char *>(raw.data()), static_cast<std::streamsize>(n));
    if (static_cast<std::size_t>(f.gcount()) != n) return false;
    const bool top_origin = (desc & 0x20u) != 0;
    out.resize(n);
    const std::size_t row_bytes = static_cast<std::size_t>(w) * 4u;
    for (std::uint32_t y = 0; y < h; ++y) {
        const std::uint32_t sy = top_origin ? y : (h - 1u - y);
        std::memcpy(out.data() + static_cast<std::size_t>(y) * row_bytes,
                    raw.data() + static_cast<std::size_t>(sy) * row_bytes,
                    row_bytes);
    }
    out_w = w;
    out_h = h;
    return true;
}

bool encode_bgra32_for_psm(std::uint32_t psm, std::uint32_t w, std::uint32_t h,
                           const std::vector<std::uint8_t> &bgra, std::vector<std::uint8_t> &dst) {
    const std::size_t pixels = static_cast<std::size_t>(w) * h;
    if (bgra.size() < pixels * 4u) return false;
    if (psm == kPSMCT32 && dst.size() == pixels * 4u) {
        for (std::size_t i = 0; i < pixels; ++i) {
            dst[i * 4 + 0] = bgra[i * 4 + 2];  // R
            dst[i * 4 + 1] = bgra[i * 4 + 1];  // G
            dst[i * 4 + 2] = bgra[i * 4 + 0];  // B
            dst[i * 4 + 3] = static_cast<std::uint8_t>((static_cast<unsigned>(bgra[i * 4 + 3]) * 128u + 127u) / 255u);
        }
        return true;
    }
    if (psm == kPSMCT24 && dst.size() == pixels * 3u) {
        for (std::size_t i = 0; i < pixels; ++i) {
            dst[i * 3 + 0] = bgra[i * 4 + 2];
            dst[i * 3 + 1] = bgra[i * 4 + 1];
            dst[i * 3 + 2] = bgra[i * 4 + 0];
        }
        return true;
    }
    if ((psm == kPSMCT16 || psm == kPSMCT16S) && dst.size() == pixels * 2u) {
        for (std::size_t i = 0; i < pixels; ++i) {
            const std::uint16_t r = static_cast<std::uint16_t>(bgra[i * 4 + 2] >> 3);
            const std::uint16_t g = static_cast<std::uint16_t>(bgra[i * 4 + 1] >> 3);
            const std::uint16_t b = static_cast<std::uint16_t>(bgra[i * 4 + 0] >> 3);
            const std::uint16_t a = (bgra[i * 4 + 3] >= 128u) ? 0x8000u : 0x0000u;
            const std::uint16_t v = static_cast<std::uint16_t>(r | (g << 5) | (b << 10) | a);
            dst[i * 2 + 0] = static_cast<std::uint8_t>(v & 0xFFu);
            dst[i * 2 + 1] = static_cast<std::uint8_t>((v >> 8) & 0xFFu);
        }
        return true;
    }
    return false;
}

// Writes an uncompressed 32-bit BGRA top-down TGA preview so dumped textures are directly viewable.
void write_tga_preview(const fs::path &path, std::uint32_t psm, std::uint32_t w, std::uint32_t h, const std::vector<std::uint8_t> &data) {
    if (w == 0 || h == 0 || w > 2048 || h > 2048) return;
    std::vector<std::uint8_t> bgra(static_cast<std::size_t>(w) * h * 4u, 255u);
    const std::size_t pixels = static_cast<std::size_t>(w) * h;
    if (psm == kPSMCT32 && data.size() >= pixels * 4u) {
        for (std::size_t i = 0; i < pixels; ++i) {
            bgra[i * 4 + 0] = data[i * 4 + 2];
            bgra[i * 4 + 1] = data[i * 4 + 1];
            bgra[i * 4 + 2] = data[i * 4 + 0];
            const unsigned a = std::min<unsigned>(255u, static_cast<unsigned>(data[i * 4 + 3]) * 2u);
            bgra[i * 4 + 3] = static_cast<std::uint8_t>(a);
        }
    } else if (psm == kPSMCT24 && data.size() >= pixels * 3u) {
        for (std::size_t i = 0; i < pixels; ++i) {
            bgra[i * 4 + 0] = data[i * 3 + 2];
            bgra[i * 4 + 1] = data[i * 3 + 1];
            bgra[i * 4 + 2] = data[i * 3 + 0];
            bgra[i * 4 + 3] = 255u;
        }
    } else if ((psm == kPSMCT16 || psm == kPSMCT16S) && data.size() >= pixels * 2u) {
        for (std::size_t i = 0; i < pixels; ++i) {
            const std::uint16_t v = static_cast<std::uint16_t>(data[i * 2] | (data[i * 2 + 1] << 8));
            bgra[i * 4 + 2] = static_cast<std::uint8_t>((v & 31u) << 3);
            bgra[i * 4 + 1] = static_cast<std::uint8_t>(((v >> 5) & 31u) << 3);
            bgra[i * 4 + 0] = static_cast<std::uint8_t>(((v >> 10) & 31u) << 3);
            bgra[i * 4 + 3] = (v & 0x8000u) ? 255u : 0u;
        }
    } else if (psm == kPSMT8 && data.size() >= pixels) {
        for (std::size_t i = 0; i < pixels; ++i) {
            const std::uint8_t g = data[i];
            bgra[i * 4 + 0] = g;
            bgra[i * 4 + 1] = g;
            bgra[i * 4 + 2] = g;
            bgra[i * 4 + 3] = 255u;
        }
    } else if (psm == kPSMT4 && data.size() >= (pixels + 1u) / 2u) {
        for (std::size_t i = 0; i < pixels; ++i) {
            const std::uint8_t byte = data[i >> 1];
            const std::uint8_t nibble = (i & 1u) ? (byte >> 4) : (byte & 0xFu);
            const std::uint8_t g = static_cast<std::uint8_t>(nibble * 17u);
            bgra[i * 4 + 0] = g;
            bgra[i * 4 + 1] = g;
            bgra[i * 4 + 2] = g;
            bgra[i * 4 + 3] = 255u;
        }
    } else {
        return;
    }

    std::uint8_t hdr[18]{};
    hdr[2] = 2;  // uncompressed true-color
    hdr[12] = static_cast<std::uint8_t>(w & 0xFFu);
    hdr[13] = static_cast<std::uint8_t>((w >> 8) & 0xFFu);
    hdr[14] = static_cast<std::uint8_t>(h & 0xFFu);
    hdr[15] = static_cast<std::uint8_t>((h >> 8) & 0xFFu);
    hdr[16] = 32;
    hdr[17] = 0x28;  // top-left origin + 8-bit alpha
    std::ofstream out(path, std::ios::binary);
    if (!out) return;
    out.write(reinterpret_cast<const char *>(hdr), 18);
    out.write(reinterpret_cast<const char *>(bgra.data()), static_cast<std::streamsize>(bgra.size()));
}

void load_replacements(const fs::path &dir) {
    std::error_code ec;
    if (!fs::is_directory(dir, ec)) return;
    std::size_t loaded = 0;
    for (const auto &entry : fs::directory_iterator(dir, ec)) {
        if (!entry.is_regular_file(ec)) continue;
        const fs::path p = entry.path();
        std::string ext = p.extension().string();
        std::transform(ext.begin(), ext.end(), ext.begin(), [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
        std::uint64_t hash = 0;
        if (!parse_hex_prefix(p.stem().string(), hash)) continue;
        Replacement rep{};
        if (ext == ".raw") {
            std::ifstream f(p, std::ios::binary | std::ios::ate);
            if (!f) continue;
            const auto sz = f.tellg();
            if (sz <= 0 || static_cast<std::size_t>(sz) > kMaxBytes) continue;
            rep.bytes.resize(static_cast<std::size_t>(sz));
            f.seekg(0);
            f.read(reinterpret_cast<char *>(rep.bytes.data()), sz);
            rep.is_tga = false;
        } else if (ext == ".tga") {
            if (!load_tga_bgra32(p, rep.w, rep.h, rep.bytes)) continue;
            rep.is_tga = true;
        } else {
            continue;
        }
        g_replacements[hash] = std::move(rep);
        ++loaded;
    }
    if (loaded > 0) {
        std::fprintf(stderr, "[tex] loaded %zu replacement texture(s) from %s\n", loaded, dir.string().c_str());
    }
}

}  // namespace

void init() {
    std::lock_guard<std::mutex> lock(g_mutex);
    if (g_inited) return;
    g_inited = true;

    const std::string dump = os::env("PS2_TEX_DUMP_DIR");
    if (!dump.empty()) {
        g_dump_dir = os::path(dump);
        std::error_code ec;
        fs::create_directories(g_dump_dir, ec);
        std::fprintf(stderr, "[tex] dumping 2D textures to %s\n", dump.c_str());
    }

    if (os::env("PS2_TEX_REPLACE") != "0") {
        const std::string rep = os::env("PS2_TEX_REPLACE_DIR");
        if (!rep.empty()) {
            load_replacements(os::path(rep));
        }
    }

    g_active = !g_dump_dir.empty() || !g_replacements.empty();
}

bool active() {
    if (!g_inited) init();
    return g_active;
}

void process(std::uint32_t psm, std::uint32_t w, std::uint32_t h, std::vector<std::uint8_t> &data) {
    if (!g_active || data.empty() || data.size() > kMaxBytes || w == 0 || h == 0) return;
    const std::uint64_t h64 = hash_texture(psm, w, h, data.data(), data.size());

    if (!g_dump_dir.empty()) {
        // Skip vertical FMV/IPU video strips (e.g. 16x384 PSMCT32) so tex_dump stays clean and fast.
        const bool is_fmv_strip = (w == 16u && h >= 256u && psm == kPSMCT32);
        bool should_dump = false;
        if (!is_fmv_strip) {
            std::lock_guard<std::mutex> lock(g_mutex);
            should_dump = g_dumped.insert(h64).second;
        }
        if (should_dump) {
            char name[96];
            std::snprintf(name, sizeof(name), "%016llX_%ux%u_p%02X",
                          static_cast<unsigned long long>(h64), w, h, psm);
            const fs::path raw_path = g_dump_dir / (std::string(name) + ".raw");
            std::ofstream out(raw_path, std::ios::binary);
            if (out) out.write(reinterpret_cast<const char *>(data.data()), static_cast<std::streamsize>(data.size()));
            write_tga_preview(g_dump_dir / (std::string(name) + ".tga"), psm, w, h, data);
        }
    }

    auto it = g_replacements.find(h64);
    if (it != g_replacements.end()) {
        const Replacement &rep = it->second;
        if (!rep.is_tga) {
            if (rep.bytes.size() == data.size()) {
                data = rep.bytes;
            }
        } else if (rep.w == w && rep.h == h) {
            encode_bgra32_for_psm(psm, w, h, rep.bytes, data);
        }
    }
}

}  // namespace ps2::gs::gpu::texreplace
