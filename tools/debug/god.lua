-- Playtest cheat: rewrites health and lives on every frame of a round; nothing else is touched (no warp, real input only).
-- The gauge still drains from hits and Mai is knocked down at 0, but she gets up on the spot and no life is lost.
--   play.py SESSION --rom build/makendou_en.sfc --script tools/debug/god.lua [--state work/states/round3.mss]
local wram = emu.memType.snesWorkRam
local function r16(a) return emu.read(a, wram) | emu.read(a + 1, wram) << 8 end
local function w16(a, v) emu.write(a, v & 0xFF, wram); emu.write(a + 1, v >> 8, wram) end
L.on_frame(function()
  if r16(0x0010) ~= 0 and r16(0x0CDA) > 0 then -- the round's task runs (docs/re/engine.md)
    w16(0x0CE2, r16(0x0CDA))
    if r16(0x0CE6) < 2 then w16(0x0CE6, 2) end
  end
end)
