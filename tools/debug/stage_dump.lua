-- With survey.lua: at frame DUMP_AT dump PPU + WRAM as stage<STAGE>.* into --out (input for tools/stagemap.py).
L.on_frame(function(n)
  if n == DUMP_AT then L.dump_ppu("stage" .. STAGE); L.dump_ram("stage" .. STAGE .. ".ram.bin") end
end)
