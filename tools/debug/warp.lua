-- Debug tool: from a cold boot, land on any scene of tools/debug/scenes.tsv, or page any string through the game's box.
--   emu.py ROM --out D --script tools/debug/warp.lua --var "SCENE='boss3'" --frames 9000 --smoke
--   options, each --var NAME=1: GOD (HP pinned), FAST (instant text); LEVEL=0..3; HOLD=N (run N frames past the scene); ROLL=0|1 (staff roll mode)
-- String viewer: scene "viewer" shows every string of docs/re/strings.tsv (columns id, box, pointer_sites) that has a
-- pointer, or only VIEW='B34D BA29', one shot per page: vw_<id>_<page>.png
--   emu.py ROM --out D --script tools/debug/warp.lua --var "SCENE='viewer'" --var "VIEW='B34D'" --frames 30000 --sheet
-- All steps hang on the game's own code (poll points, task starts), never on frame counts, so longer text can't break
-- them. A scene is reached when its `at` code has run; SCENE_OK also needs the RAM flag of scenes.tsv.
-- Addresses: docs/re/engine.md.
local wram = emu.memType.snesWorkRam
local function r16(a) return emu.read(a, wram) | emu.read(a + 1, wram) << 8 end
local function w16(a, v) emu.write(a, v & 0xFF, wram); emu.write(a + 1, v >> 8, wram) end
local START = 0x1000

-- Scene fields
--   at       code address that proves the scene is reached; nth (default 1): on its nth run; wait: frames to stay on after it
--   page     instead of at: the nth text box since the warp started has filled its first page
--   attract  leave the title alone; menu: keys pressed in the main menu; secret: open the hidden options menu
--   opening  play the opening; round (0-6), level (default 1), clock (BCD)
--   start    { x, y }: start the round there on its map (HP pinned) and walk right, to camera X = walk if given
--   finish   "win", "die" or "over": end the round as soon as it starts; skip_cast, skip_staff: cut that roll
--   say      code address loading a boss speech: reached when that speech is complete; beat: steps of the last boss's defeat
local S = {
  title      = { attract = true, at = 0x1F804B, wait = 1 },
  story      = { attract = true, page = 1 },
  demo       = { attract = true, at = 0x1F8707, wait = 240 },
  menu       = { menu = "", at = 0x1EA97C, wait = 60 },
  config     = { menu = "down start", at = 0x1EA577, wait = 60 },
  cfg_sound  = { menu = "down start down down start", at = 0x1EA69B, wait = 60 },
  cfg_keys   = { menu = "down start down down down start", at = 0x1EA837, wait = 60 },
  cfg_monitor = { menu = "down start down down down down start", at = 0x1E8A96, wait = 60 },
  cfg_monitor2 = { menu = "down start down down down down start - start", at = 0x1E8AB0, wait = 60 },
  cfg_pad    = { menu = "down start down down down down down start", at = 0x1E8275, wait = 60 },
  secret     = { menu = "", secret = true, at = 0x1EAB2A, wait = 60 },
  ["continue"] = { round = 1, finish = "die", at = 0x1E9E3C, wait = 30 },
  gameover   = { round = 1, finish = "over", clock = 0x0800, at = 0x1E9DDE, wait = 60 },
  timeup     = { round = 1, finish = "over", clock = 0x1500, at = 0x1E9DDE, wait = 60 },
  timetable7 = { round = 6, clock = 0x0830, finish = "win", at = 0x1FA18E, wait = 240 },
  cast       = { round = 6, clock = 0x0830, finish = "win", at = 0x1EB010, wait = 60 },
  cast_end   = { round = 6, clock = 0x0830, finish = "win", at = 0x1EAFEB, wait = 0 },
  staff      = { round = 6, clock = 0x0830, finish = "win", skip_cast = true, at = 0x1E982E, wait = 300 },
  staff_end  = { round = 6, clock = 0x0830, finish = "win", skip_cast = true, at = 0x1FA24C, wait = 0 },
  after7     = { round = 6, clock = 0x0830, finish = "win", skip_cast = true, skip_staff = true, page = 2 },
  bus        = { round = 0, finish = "win", at = 0x1F9BA9, wait = 20 },
  -- Japanese signs in the maps (docs/re/graphics.tsv)
  sign_ikidomari = { round = 2, start = { 0x660, 0x2B0 }, walk = 0x680 },
  sign_station = { round = 4, start = { 0xC40, 0x698 }, walk = 0xD00 },
  sign_pillar = { round = 5, at = 0x1E9EE9, wait = 500 }, -- beside the start, once the train has left
  sign_soba  = { round = 6, start = { 0x400, 0xB8 }, walk = 0x4B0 },
  try_normal = { round = 6, clock = 0x0830, level = 0, finish = "win", at = 0x1EAEF8, wait = 120 },
}
for i = 1, 10 do S["open" .. i] = { opening = true, page = i } end
-- Boss speeches: start left of the boss's row in the spawn list (tools/spawns.py), walk right; say = the LDY of its speech
-- (round 5: the platform past the station sign, X = $DD0, starts the cutscene onto the boss's train)
local BOSS = {
  { round = 0, start = { 0x570, 0x4B8 }, say = 0x1FDEB4 }, { round = 1, start = { 0xE90, 0xB8 }, say = 0x1FDF52 },
  { round = 2, start = { 0x8A0, 0x2A8 }, say = 0x1FDFE8 }, { round = 3, start = { 0x990, 0x3B8 }, say = 0x1FE109 },
  { round = 4, start = { 0xC40, 0x698 }, say = 0x1FE192 }, { round = 5, start = { 0xC70, 0x1B8 }, say = 0x1FE224 },
  { round = 6, start = { 0xC98, 0xB8 }, say = 0x1FE2AF },
}
for i, b in ipairs(BOSS) do S["boss" .. i] = b end
S.boss7_beaten = { round = 6, start = { 0xC98, 0xB8 }, say = 0x1FE31A, beat = 0x0001 }
S.boss7_form2 = { round = 6, start = { 0xC98, 0xB8 }, say = 0x1FE36F, beat = 0xF801 }
for i, r in ipairs({ { 0xA0, 0x1FDEC6 }, { 0x290, 0x1FDF64 }, { 0x4A0, 0x1FDFFA }, { 0x690, 0x1FE11B }, { 0x8A0, 0x1FE1A4 },
                     { 0xAA0, 0x1FE236 } }) do
  S["rematch" .. i] = { round = 6, start = { r[1], 0xB8 }, say = r[2], level_view = i > 4 }
end
S.mai2 = { round = 1, say = 0x1EB627 }
S.mai3 = { round = 2, say = 0x1EB662 }
S.midboss4 = { round = 3, start = { 0x4A0, 0xB8 }, say = 0x1EB5EC }
for i = 1, 7 do
  S["card" .. i] = { round = i - 1, at = 0x1E9ECA, wait = 30 }
  S["round" .. i] = { round = i - 1, at = 0x1E9EE9, wait = 120 }
  S["clear" .. i] = { round = i - 1, finish = "win", at = 0x1F9B22, wait = 40 } -- "ROUND CLEAR"
  S["ippon" .. i] = { round = i - 1, finish = "win", at = 0x1F9AF2, wait = 20 }
  if i < 7 then
    S["after" .. i] = { round = i - 1, finish = "win", page = 1 }
    S["timetable" .. i] = { round = i - 1, finish = "win", at = 0x1FA3A0, wait = 240 }
  end
end
for name, clock in pairs({ good = 0x0830, safe = 0x0846, justlate = 0x0847, bad0 = 0x0904, bad1 = 0x0905,
                           bad2 = 0x0902, bad3 = 0x0903 }) do
  S["end_" .. name] = { round = 6, clock = clock, finish = "win", page = 1 }
end

S.viewer = { round = 0, finish = "win" }
S.speeches = { round = 0, start = BOSS[1].start } -- the first bubble there is round 1's boss

local s = S[SCENE]
if not s then error("warp.lua: no scene " .. tostring(SCENE)) end
local reached, hits, boxes, drawn, flag_was = false, 0, 0, false, nil

local function land(why)
  if reached then return end
  reached = L.frame
  L.log(string.format("REACHED %s f%d (%s)", SCENE or "viewer", L.frame, why))
end

-- Title and menus
if not s.attract then
  local titled = false
  L.on_exec(0x008C5D, 0x008C5D, function() if not titled then w16(0x0004, 0) end end) -- end the boot logos' task
  L.on_exec(0x008BD5, 0x008BD5, function() titled = true; w16(0x0090, START) end)
end
if s.menu then
  local queued = false
  L.on_exec(0x1EA97C, 0x1EA97C, function()
    if queued then return end
    queued = true
    L.press("-", 60)
    for key in s.menu:gmatch("%S+") do L.press(key, 5); L.press("-", key == "start" and 150 or 40) end
    if s.secret then L.press("start", 5) end
  end)
  -- the button code X Y A B X Y A B Start ends the task of slot $0008 (`$1E:AA8B`): same effect
  if s.secret then L.on_exec(0x1EA454, 0x1EA454, function() w16(0x0008, 0) end) end
elseif not s.attract then
  L.on_exec(0x1EA998, 0x1EA998, function() w16(0x0090, START) end)
end

-- Rounds
if not s.opening then L.on_exec(0x1FA4BF, 0x1FA4BF, function() w16(0x0090, START) end) end
L.on_exec(0x1F810A, 0x1F810A, function() w16(0x0CDC, s.round or 0); w16(0x0CD8, LEVEL or s.level or 1) end)
if s.finish then
  -- $1F:823E polls the round task's slot (0 = ended); $148A then says cleared (> 0) or died (0)
  local carded = false -- the round title card has come and gone
  L.on_exec(0x1E9EE9, 0x1E9EE9, function() carded = true end)
  -- the win pose waits for the camera to reach its target, which moves for ever on round 5's cable car
  L.on_exec(0x1F9AA3, 0x1F9AA3, function() w16(0x1335, r16(0x1333)); w16(0x133B, r16(0x1339)) end)
  L.on_exec(0x1F823E, 0x1F823E, function()
    if not carded or reached then return end -- with HOLD, the next round is played, not won
    if s.clock then w16(0x1317, s.clock) end
    w16(0x148A, s.finish == "win" and 0x40 or 0)
    if s.finish == "over" then w16(0x0CE6, 0) end
    w16(0x0010, 0)
  end)
end
if s.start then
  local x, y = s.start[1], s.start[2]
  L.on_exec(0x1EB878, 0x1EB878, function() -- the round's variables are set, its first screen not yet drawn
    local cx = math.max(0, math.min(x - 0x80, 0xF00))
    local cy = math.max(0, math.min(y + 8 - r16(0x125F), r16(0x1341)))
    for a, v in pairs({ [0x1333] = cx, [0x1335] = cx, [0x1337] = cx, [0x133F] = 0xF00, [0x1347] = 0,
                        [0x1339] = cy, [0x133B] = cy, [0x133D] = cy, [0xA8] = cx, [0xAA] = (cy - 1) & 0xFFFF }) do w16(a, v) end
  end)
  -- round 7's code scrolls the view down past X = $800 unless the fights before it have been played
  if s.round == 4 then -- off the cable car: $1279 makes camera and player follow it
    L.on_exec(0x1ED023, 0x1ED023, function() w16(0x1279, 0) end)
  end
  if s.level_view then L.on_exec(0x1ED07E, 0x1ED07E, function() w16(0x1347, 0) end) end
  local function place() w16(0x0509, x); w16(0x0506, -y & 0xFFFF) end
  L.on_exec(0x1F90C3, 0x1F90C3, place) -- the player is created
  local control = false
  L.on_exec(0x1F8739, 0x1F8739, function() -- the round's intro (which may walk the player in) is over
    if not control then place() end
    control = true
  end)
  -- an enemy row wakes when it scrolls in from a screen edge: hold right until the boss's row does
  -- (the first screen is only half drawn too: the map fills in as it scrolls)
  L.on_frame(function()
    if not control or reached then return end
    if s.walk and r16(0x1333) >= s.walk then land("camera at the sign")
    elseif L.route_done() then L.press("right", 8) end
  end)
end
if s.beat then
  local beaten = false
  L.on_exec(0x1FD893, 0x1FD893, function() -- the last boss's turn, X = its object: +$3A holds the steps of its defeat
    local x = emu.getState()["cpu.x"]
    if not beaten then w16(x + 0x3A, s.beat); w16(x + 0x0F, 0) end
    beaten = true
  end)
end
-- Speech bubbles ($1E:B709 prints one, one character per B750 delay; held A makes the delay one frame)
if s.say then
  local saying = false
  L.on_exec(s.say, s.say, function() saying = true end)
  L.on_exec(0x1EB750, 0x1EB750, function() w16(0x0086, 0x0080) end)
  L.on_exec(0x1EB726, 0x1EB726, function()
    if saying and not reached then L.shot("speech.png"); land("speech done") end -- Mai's bubbles close at once
  end)
end
if s.skip_cast then L.on_read(0x078E35, 0x078E38, function() return 0xFF end) end -- the roll's first row reads as its end mark
if s.skip_staff then L.on_exec(0x1FA247, 0x1FA247, function() w16(0x0018, 0) end) end

-- Text boxes: a page is full when a pause, a scroll or the end comes after drawn glyphs
local PAUSE, SCROLL, FINISH = 0x1E921F, 0x1E9261, 0x1E90B4
local on_page = function() if s.page and boxes == s.page then land("page of box " .. boxes) end end
local function strings(path)
  local list, head = {}, nil
  for line in (L.read_file(ROOT .. path) .. "\n"):gmatch("(.-)\r?\n") do
    local cells, row = {}, {}
    for cell in (line .. "\t"):gmatch("(.-)\t") do cells[#cells + 1] = cell end
    if not head then head = cells
    elseif line ~= "" then
      for i, name in ipairs(head) do row[name] = cells[i] end
      -- the address comes from the ROM being run, as the build moves strings; the two strings without a pointer are unused
      local bank, at = row.pointer_sites:match("(%x+):(%x+)")
      local site = bank and tonumber(bank .. at, 16)
      row.addr = site and (emu.read(site, emu.memType.snesMemory) | emu.read(site + 1, emu.memType.snesMemory) << 8)
      if not site then L.log("no pointer to " .. row.id .. ": skipped")
      elseif type(VIEW) ~= "string" or (" " .. VIEW .. " "):find(" " .. row.id .. " ", 1, true) then list[#list + 1] = row end
    end
  end
  if #list == 0 then error("viewer: no strings") end
  return list
end
local function show(row)
  L.log(string.format("VIEW %06X id %s f%d", row.addr, row.id, L.frame))
  return row.addr
end
if SCENE == "viewer" then
  local list = strings(STRINGS or "docs/re/strings.tsv")
  local k, base, pages, rows, scrolls, shoot = 0, nil, 0, 5, 0, false
  local function open()
    k, pages, scrolls, drawn = k + 1, 0, 0, false
    local small = list[k].box == "3line"
    rows = small and 3 or 5
    w16(0x0D9E, show(list[k])); w16(0x0DAE, small and 0x13 or 0x0F); w16(0x0DB0, rows * 2)
  end
  -- one cold boot: keep the state from the moment the box task starts and reload it for each string
  L.on_exec(0x1E8D8C, 0x1E8D8C, function()
    if base then return end
    base = OUT .. "box.mss"
    L.save_state(base, open)
  end)
  on_page = function(a)
    if a == FINISH then shoot = "end"
    elseif a == SCROLL then
      if scrolls % (rows * 2) == 0 then shoot = "page" end -- this code runs twice per scrolled line
      scrolls = scrolls + 1
    end
  end
  L.on_frame(function()
    w16(0x0DA4, 3) -- fast text, slow enough for each glyph to reach VRAM before a shot
    if not shoot then return end
    if drawn then
      pages, drawn = pages + 1, false
      L.shot(string.format("vw_%s_%d.png", list[k].id, pages))
    end
    if shoot == "end" then
      if pages == 0 then error("viewer: nothing drawn for " .. list[k].id) end
      if k < #list then L.load_state(base, open) else land(#list .. " strings") end
    end
    shoot = false
  end)
end
if SCENE == "speeches" then
  local list, k, base, done_at = strings(SPEECHES or "docs/re/speeches.tsv"), 0, nil, nil
  local function open()
    k, done_at = k + 1, nil
    emu.setState({ ["cpu.y"] = show(list[k]) })
  end
  L.on_exec(0x1EB70A, 0x1EB70A, function() -- $1E:B709 has saved X; Y = the string
    if base then return end
    base = OUT .. "bubble.mss"
    L.save_state(base, open)
  end)
  L.on_exec(0x1EB750, 0x1EB750, function() w16(0x0086, 0x0080) end)
  L.on_exec(0x1EB726, 0x1EB726, function() done_at = done_at or L.frame end)
  L.on_frame(function(n)
    if not done_at or n < done_at + 3 then return end -- the last line has reached VRAM
    done_at = nil
    L.shot("sp_" .. list[k].id .. ".png")
    if k < #list then L.load_state(base, open) else land(#list .. " speeches") end
  end)
end
if FAST or SCENE == "viewer" then L.on_exec(0x1E923E, 0x1E923E, function() w16(0x0DC6, 1) end) end -- skip pauses
L.on_exec(0x1E8D8C, 0x1E8D8C, function() -- a task starts one byte after the address given ($8D8B)
 boxes = boxes + 1; drawn = false end)
for _, a in ipairs({ 0x1E8FD1, 0x1EDEEB }) do L.on_exec(a, a, function() drawn = true end) end -- Japanese, English glyph
for _, a in ipairs({ PAUSE, SCROLL, FINISH }) do
  L.on_exec(a, a, function() if drawn or SCENE == "viewer" then on_page(a) end end)
end
-- Text the game itself opens, for textcover.py: box text at $0D9E, bubble text in Y (the viewers' own picks don't count)
if SCENE ~= "viewer" and SCENE ~= "speeches" then
  local function log_text(addr) L.log(string.format("TEXT %06X f%d", addr, L.frame)) end
  L.on_exec(0x1E8D8C, 0x1E8D8C, function() log_text(r16(0x0D9E)) end)
  L.on_exec(0x1EB70A, 0x1EB70A, function() log_text(emu.getState()["cpu.y"]) end)
end
-- ROLL=0 or 1: the staff roll scrolls, or goes page by page (the game alternates)
if ROLL then L.on_exec(0x1F810A, 0x1F810A, function() w16(0x0DD0, ROLL) end) end
-- TRAP="00E4B8-00FFBF 1EDEEB-1EFFFF": log every read of these CPU ranges (is the free space free?)
for lo, hi in (type(TRAP) == "string" and TRAP or ""):gmatch("(%x+)%-(%x+)") do
  L.on_read(tonumber(lo, 16), tonumber(hi, 16), function(a) L.log(string.format("TRAP read %06X f%d", a, L.frame)) end)
end
if s.at then
  L.on_exec(s.at, s.at, function()
    hits = hits + 1
    if hits == (s.nth or 1) then land(string.format("%06X", s.at)) end
  end)
end

L.on_frame(function(n)
  if (GOD or s.start) and r16(0x0010) ~= 0 and r16(0x0CDA) > 0 then w16(0x0CE2, r16(0x0CDA)) end
  if TRACE and n % 60 == 0 then
    L.log(string.format("f%d player %04X,%04X camera %04X,%04X max %04X,%04X boss slot %04X type %02X at %04X", n,
                        r16(0x0509), -r16(0x0506) & 0xFFFF, r16(0x1333), r16(0x1339), r16(0x133F), r16(0x1341),
                        r16(0x0580), r16(0x05AA), r16(0x0589)))
  end
  if FAST and not reached then w16(0x0DA4, 1) end
  if SCENE_FLAG and reached then
    local ok = emu.read(SCENE_FLAG & 0x1FFFF, wram) == SCENE_VAL
    if ok ~= flag_was then L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. SCENE .. " frame " .. n) end
    flag_was = ok
  end
  if reached and n - reached >= (HOLD or s.wait or 2) then L.stop() end
end)
