#pragma once

#include <cstddef>
#include <cstdint>
#include <vector>

namespace ps2::gs::gpu::texreplace {

// Maximum texture upload size (in bytes) eligible for hash-based dump/replacement.
// Covers all 2D HUD, font, and controller prompt icons without buffering full framebuffers.
inline constexpr std::size_t kMaxBytes = 256u * 1024u;

// Initializes dump/replacement directories from PS2_TEX_DUMP_DIR, PS2_TEX_REPLACE_DIR,
// and (if unset) <game_dir>/textures. Safe to call multiple times; runs once.
void init();

// Fast check: true only when dumping is enabled or at least one replacement texture is loaded.
bool active();

// Computes FNV-1a 64-bit hash of (psm, w, h, data), optionally dumps unique textures,
// and replaces `data` in-place when a matching replacement file is loaded.
void process(std::uint32_t psm, std::uint32_t w, std::uint32_t h, std::vector<std::uint8_t> &data);

}  // namespace ps2::gs::gpu::texreplace
