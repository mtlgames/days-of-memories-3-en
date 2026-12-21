-- Debug warp & string viewer for Days of Memories 3 (NDS).
-- Built from $SKILL/assets/warp.lua.template. Lua 5.1 safe (DeSmuME).
--
-- Usage (single warp):
--   emu.py build/dom3_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='g7_debug'" --frames 900 --sheet
--
-- Optional --var flags:
--   EV=<num>          override scenario EV number (e.g. SCENE='g7_ev' EV=12 -> 7/snr/EV012.sbd)
--   UNLOCK=1          unlock CG / ending / BGM / Extra flags in RAM (0x022478C0)
--   FAST=1            fast message speed in RAM
--   VIEW_HEX='<hex>'  string viewer (pass --debugger): raw Shift-JIS/ASCII hex bytes swapped into the dialogue box
--   VIEW_ID='<label>' label logged as "VIEW_OK <label>" when VIEW_HEX is injected
--   STR_BUF=0x...     override scratch buffer for string viewer (default 0x023DF800)
--
-- scene_states.py regen passes SCENE, SCENE_FLAG and SCENE_VAL. This script logs SCENE_OK / SCENE_FAIL whenever
-- BOTH peek(SCENE_FLAG)==SCENE_VAL AND the scene's own live state check flip; the last line must be SCENE_OK.

local function peek(a) return memory.readbyte(a) end
local function peek32(a) return memory.readdword(a) end
local function poke(a, v) return memory.writebyte(a, v) end
local function poke32(a, v) return memory.writedword(a, v) end

-- PROJECT 1: verified static addresses (see docs/re/debug.md & docs/re/rom_map.md)
local APP_NEXT   = 0x02045330  -- top-level app next state (0=splash, 1=attract, 2=game_select, 3=GameSceneMgr)
local APP_STATE  = 0x02045338  -- top-level app current state
local GAME_ID    = 0x0204533C  -- 0=Game 7, 1=Game 8, 2=Game 9
local MGR_PTR    = 0x02045340  -- heap GameSceneMgr* (active when APP_STATE==3)
local SPECIAL    = 0x02045348  -- 0=normal, 1=Special Scenario (omake)
local SCEN_PTR   = 0x022461BC  -- heap ScenarioLoader* ([ptr]+0x1C = loaded EV number)
local SCEN_MODE  = 0x0224859C  -- 0=New, 1=Continue, 2=Load, 3=Special
local SYS_SAVE   = 0x022478C0  -- RAM mirror of EEPROM system block (0x48 bytes)
local SPEAKER_ID = 0x022461D8  -- current dialogue speaker ID
local SURNAME    = 0x02246398  -- player surname buffer (8 B)
local GIVEN      = 0x022463A0  -- player given name buffer (8 B)
local MSG_SPEED  = 0x022478C6  -- system block +0x06 (0=normal, 1=fast)

-- Safe screen for jumping into any app/game state: attract movie (1) or game select (2)
local SAFE_ADDR, SAFE_VAL = APP_STATE, 1

local function unlock_all()
  -- Fill CG / ending / BGM / clear bitfields (+0x0C..+0x43) in RAM only (does not touch .dsv on disk).
  for off = 0x0C, 0x43 do
    poke(SYS_SAVE + off, 0xFF)
  end
end

local function mgr_child()
  if peek32(APP_STATE) ~= 3 then return -1 end
  local mgr = peek32(MGR_PTR)
  if mgr == 0 then return -1 end
  return peek32(mgr + 0x38)
end

local function loaded_ev()
  local sc = peek32(SCEN_PTR)
  if sc == 0 then return -1 end
  return peek32(sc + 0x1C)
end

local function ev_to_id(game, ev)
  if game == 0 then
    local id = ev + 0x5B
    if ev >= 0xFA then id = id - 1 end
    if ev >= 0xF7 then id = id - 1 end
    if ev >= 0xEA then id = id - 1 end
    if ev >= 0xC5 then id = id - 1 end
    return id
  elseif game == 1 then
    local id = ev + 0x5B
    if ev >= 0xCB then id = id - 1 end
    return id
  elseif game == 2 then
    return ev + 0x47
  end
  return ev
end

-- PROJECT 2: scene definitions
-- Fields:
--   app: top-level APP_NEXT target (0/1/2/3)
--   game: 0=G7, 1=G8, 2=G9 (when app==3)
--   special: 0/1 (when app==3)
--   child: GameSceneMgr child (0=title, 1=scenario, 2=extra, 3=saveload, 4=backlog, 5=debug)
--   mode: SCEN_MODE value for child==1 (0=new/name_entry, 3=special)
--   ev: expected EV file number (e.g. 0 -> EV000.sbd)
--   force_ev: if true (or when global EV is set), override .sbd loader r1 (pass --debugger for guaranteed hit)
--   skip_name: if true, taps OK through name entry to reach dialogue immediately
--   unlock: if true, unlocks CG/ending/BGM/Extra in RAM
--   wait_frames: frames to wait in child==0 before switching (defaults to 25)
local SCENES = {
  splash        = { app = 0, wait_at_safe = false },
  attract       = { app = 1 },
  game_select   = { app = 2 },

  g7_title      = { app = 3, game = 0, special = 0, child = 0 },
  g8_title      = { app = 3, game = 1, special = 0, child = 0 },
  g9_title      = { app = 3, game = 2, special = 0, child = 0 },

  g7_debug      = { app = 3, game = 0, special = 0, child = 5 },
  g8_debug      = { app = 3, game = 1, special = 0, child = 5 },
  g9_debug      = { app = 3, game = 2, special = 0, child = 5 },

  g7_saveload   = { app = 3, game = 0, special = 0, child = 3 },
  g8_saveload   = { app = 3, game = 1, special = 0, child = 3 },
  g9_saveload   = { app = 3, game = 2, special = 0, child = 3 },

  g7_backlog    = { app = 3, game = 0, special = 0, child = 4 },
  g8_backlog    = { app = 3, game = 1, special = 0, child = 4 },
  g9_backlog    = { app = 3, game = 2, special = 0, child = 4 },

  g7_extra      = { app = 3, game = 0, special = 0, child = 2, unlock = true },
  g8_extra      = { app = 3, game = 1, special = 0, child = 2, unlock = true },
  g9_extra      = { app = 3, game = 2, special = 0, child = 2, unlock = true },

  g7_name_entry = { app = 3, game = 0, special = 0, child = 1, mode = 0 },
  g8_name_entry = { app = 3, game = 1, special = 0, child = 1, mode = 0 },
  g9_name_entry = { app = 3, game = 2, special = 0, child = 1, mode = 0 },

  g7_ev         = { app = 3, game = 0, special = 0, child = 1, mode = 0, ev = EV or 0, force_ev = true, skip_name = true },
  g7_ev000      = { app = 3, game = 0, special = 0, child = 1, mode = 0, ev = 0, skip_name = true },
  g7_ev001      = { app = 3, game = 0, special = 0, child = 1, mode = 0, ev = 1, force_ev = true, skip_name = true },
  g8_ev         = { app = 3, game = 1, special = 0, child = 1, mode = 0, ev = EV or 0, force_ev = true, skip_name = true },
  g8_ev000      = { app = 3, game = 1, special = 0, child = 1, mode = 0, ev = 0, skip_name = true },
  g8_ev001      = { app = 3, game = 1, special = 0, child = 1, mode = 0, ev = 1, force_ev = true, skip_name = true },
  g9_ev         = { app = 3, game = 2, special = 0, child = 1, mode = 0, ev = EV or 0, force_ev = true, skip_name = true },
  g9_ev000      = { app = 3, game = 2, special = 0, child = 1, mode = 0, ev = 0, skip_name = true },
  g9_ev001      = { app = 3, game = 2, special = 0, child = 1, mode = 0, ev = 1, force_ev = true, skip_name = true },

  -- staff roll, "Thanks for playing", then the first-clear Extra popup: poked from the EV000 dialogue
  g7_credits    = { app = 3, game = 0, special = 0, child = 1, mode = 0, ev = 0, skip_name = true, credits = true },
  g8_credits    = { app = 3, game = 1, special = 0, child = 1, mode = 0, ev = 0, skip_name = true, credits = true },
  g9_credits    = { app = 3, game = 2, special = 0, child = 1, mode = 0, ev = 0, skip_name = true, credits = true },

  omake_special = { app = 3, game = 2, special = 1, child = 1, mode = 3, unlock = true },
}

-- PROJECT 3: trigger helpers
local sc_def = (SCENE and SCENE ~= "") and SCENES[SCENE] or nil
if SCENE and SCENE ~= "" and not sc_def then
  error("warp.lua: no scene " .. tostring(SCENE))
end
local want_ev = nil
local want_id = nil
local do_force_ev = false
if sc_def and sc_def.ev ~= nil then
  want_ev = EV ~= nil and EV or sc_def.ev
  want_id = ev_to_id(sc_def.game or 0, want_ev)
  do_force_ev = (sc_def.force_ev == true) or (EV ~= nil)
end

local app_warped = (sc_def == nil) or (sc_def.wait_at_safe == false)
local child_switched = (sc_def == nil) or (sc_def.app ~= 3) or (sc_def.child == 0) or (sc_def.special == 1 and sc_def.child == 1)
local ev_forced = false
local name_skip_queued = false
local game_entered_frame = nil
local credits_started = false

-- Switch GameSceneMgr child via BaseMgr::update (0x02013230: cmp r6, #0x64).
-- Setting [cur+0x0C] = child and r6 = 0x64 cleanly calls cur->exit() then child->enter().
if sc_def and sc_def.app == 3 and not child_switched then
  L.on_exec(0x02013230, function()
    if child_switched then return end
    if peek32(APP_STATE) ~= 3 then return end
    local mgr = peek32(MGR_PTR)
    if mgr == 0 then return end
    if memory.getregister("arm9.r4") ~= mgr then return end
    if game_entered_frame == nil or (L.frame - game_entered_frame) < (sc_def.wait_frames or 25) then return end
    local cur = peek32(mgr + 0x34)
    if cur == 0 then return end
    if sc_def.mode ~= nil then poke32(SCEN_MODE, sc_def.mode) end
    poke32(cur + 0x0C, sc_def.child)
    memory.setregister("arm9.r6", 0x64)
    child_switched = true
    L.log(string.format("WARP_CHILD %s child=%d frame %d", SCENE, sc_def.child, L.frame))
  end)
end

-- Override scenario .sbd loader logical ID (r1) once to warp straight to any EVxxx.sbd.
-- Use --debugger for guaranteed exec-hook hit on DeSmuME QA fork.
if do_force_ev and want_id ~= nil then
  local loader_addrs = { [0] = 0x0201A958, [1] = 0x0201B118, [2] = 0x0202C594 }
  local laddr = loader_addrs[sc_def.game or 0]
  if laddr then
    L.on_exec(laddr, function()
      if ev_forced then return end
      local orig = memory.getregister("arm9.r1")
      memory.setregister("arm9.r1", want_id)
      ev_forced = true
      L.log(string.format("WARP_EV %s id %d -> %d (EV%03d) frame %d", SCENE, orig, want_id, want_ev, L.frame))
    end)
  end
end

-- String viewer: swap any raw Shift-JIS/ASCII bytes into the dialogue text-preparation routine.
-- Run with --debugger so the exec hooks are guaranteed to fire.
-- Hooks right before `ldr rX, [obj, #0x1bc]` so the entire parser loop reads VIEW_BUF, then restores
-- the original .sbd buffer pointer at the function epilogue.
local VIEW_BUF = STR_BUF or 0x023DF800
local view_done = false
local saved_obj, saved_ptr = nil, nil
if VIEW_HEX and VIEW_HEX ~= "" then
  local bytes = {}
  for hx in VIEW_HEX:gmatch("%x%x") do
    bytes[#bytes + 1] = tonumber(hx, 16)
  end
  bytes[#bytes + 1] = 0
  local function inject_str(obj_reg)
    if view_done then return end
    for i = 1, #bytes do
      poke(VIEW_BUF + i - 1, bytes[i])
    end
    saved_obj = memory.getregister(obj_reg)
    saved_ptr = peek32(saved_obj + 0x1BC)
    poke32(saved_obj + 0x1BC, VIEW_BUF)
    memory.setregister("arm9.r1", 0)
    view_done = true
    L.log(string.format("VIEW_OK %s len=%d frame %d", VIEW_ID or "str", #bytes - 1, L.frame))
  end
  local function restore_str()
    if saved_obj and saved_ptr then
      poke32(saved_obj + 0x1BC, saved_ptr)
      saved_obj, saved_ptr = nil, nil
    end
  end
  L.on_exec(0x0202A65C, function() inject_str("arm9.r9") end)  -- Game 7 entry
  L.on_exec(0x0202AB3C, restore_str)                            -- Game 7 exit
  L.on_exec(0x0202AEA4, function() inject_str("arm9.r9") end)  -- Game 8 entry
  L.on_exec(0x0202B390, restore_str)                            -- Game 8 exit
  L.on_exec(0x0202B6FC, function() inject_str("arm9.r10") end) -- Game 9 entry
  L.on_exec(0x0202BB80, restore_str)                            -- Game 9 exit
end

-- PROJECT 4: opt-in cheats, applied every frame
local function cheats()
  if FAST then poke(MSG_SPEED, 1) end
  if UNLOCK then unlock_all() end
end

local function scene_ok()
  if not sc_def then
    return peek(SCENE_FLAG) == SCENE_VAL
  end
  if peek(SCENE_FLAG) ~= SCENE_VAL then return false end
  if sc_def.app ~= nil and peek32(APP_STATE) ~= sc_def.app then return false end
  if sc_def.game ~= nil and peek32(GAME_ID) ~= sc_def.game then return false end
  if sc_def.special ~= nil and peek32(SPECIAL) ~= sc_def.special then return false end
  if sc_def.child ~= nil and mgr_child() ~= sc_def.child then return false end
  if want_id ~= nil and loaded_ev() ~= want_id then return false end
  return true
end

local last_ok
L.on_frame(function(n)
  cheats()
  if sc_def and sc_def.unlock and peek32(APP_STATE) >= 1 then
    unlock_all()
  end

  if not app_warped then
    local st = peek32(APP_STATE)
    if st == SAFE_VAL or st == 2 then
      if sc_def.unlock then unlock_all() end
      if sc_def.game ~= nil then poke32(GAME_ID, sc_def.game) end
      if sc_def.special ~= nil then poke32(SPECIAL, sc_def.special) end
      if sc_def.mode ~= nil then poke32(SCEN_MODE, sc_def.mode) end
      poke32(APP_NEXT, sc_def.app)
      app_warped = true
      L.log(string.format("WARP %s app=%d frame %d", SCENE, sc_def.app, n))
    end
  end

  if app_warped and sc_def and sc_def.app == 3 and game_entered_frame == nil then
    if peek32(APP_STATE) == 3 and peek32(MGR_PTR) ~= 0 then
      game_entered_frame = n
    end
  end

  if sc_def and sc_def.skip_name and child_switched and not name_skip_queued and mgr_child() == 1 then
    name_skip_queued = true
    -- Tap OK (決定 at 38,180) through surname & given name prompts to enter EV dialogue
    L.press("-", 60)
    L.press("t38,180", 6)
    L.press("-", 80)
    L.press("t38,180", 6)
    L.press("-", 80)
    L.press("t38,180", 6)
    L.log(string.format("SKIP_NAME %s frame %d", SCENE, n))
  end

  -- [player+0x1CC] = 0x5A is what the ending opcode writes (state machine at 0x02024460)
  if sc_def and sc_def.credits and not credits_started and game_entered_frame and n > game_entered_frame + 800 then
    credits_started = true
    local player = peek32(peek32(MGR_PTR) + 0x20)
    poke32(player + 0x1C4, 3)     -- a VM sub is pending
    poke32(player + 0x1C8, 0x17)  -- the ending sub
    poke32(player + 0x1CC, 0x5A)
    poke32(player + 0x250, 0)
    memory.writeword(0x0500001C, 0x7FE0)  -- heading colour, set by the same sub (0x020243CC)
    memory.writeword(0x0500041C, 0x7FE0)
    L.log(string.format("CREDITS %s frame %d", SCENE, n))
  end

  if SCENE_FLAG then
    local ok = app_warped and scene_ok()
    if ok ~= last_ok then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last_ok = ok
    end
  end
end)
