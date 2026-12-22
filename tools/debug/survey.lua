-- Recon survey: start any stage from the title, survive, optionally set the clock (it picks the ending).
--   emu.py rom/<dump> --out D --route tools/routes/boot.txt.. --script tools/debug/survey.lua --var STAGE=0..6 [--var CLOCK=0x0800]
-- $0CDC start stage, $0CE4 stage, $0CE2 HP, $0CDA full HP, $0CE6 lives, $1317 clock (BCD HHMM). docs/re/engine.md
local wram = emu.memType.snesWorkRam
local function w16(a, v) emu.write(a, v & 0xFF, wram); emu.write(a + 1, v >> 8, wram) end
local function r16(a) return emu.read(a, wram) | emu.read(a + 1, wram) << 8 end
local started, last = false, -1
L.on_exec(0x1F810A, 0x1F810A, function() w16(0x0CDC, STAGE or 0); started = true end)
-- CLEAR=N: end the stage N frames after it starts, as a win (OVER=1: as game over). $1F:823E polls the stage task's slot
-- ($0010 = 0: finished), then $148A picks cleared (>0) or died (0); a clock of $1500 or later is always game over.
local t0
L.on_exec(0x1F823E, 0x1F823E, function()
  if not CLEAR then return end
  t0 = t0 or L.frame
  if L.frame - t0 < CLEAR then return end
  if CLOCK then w16(0x1317, CLOCK) end
  w16(0x148A, OVER and 0 or 0x40)
  if OVER then w16(0x1317, 0x1500) end
  w16(0x0010, 0)
  L.log(string.format("f%d stage %d forced to end", L.frame, r16(0x0CE4)))
  t0 = nil
end)
L.on_frame(function(n)
  if not started then return end
  if r16(0x0CDA) > 0 then w16(0x0CE2, r16(0x0CDA)) end
  if CLOCK then w16(0x1317, CLOCK) end
  local s = r16(0x0CE4)
  if s ~= last then L.log(string.format("f%d stage %d", n, s)); last = s end
end)
