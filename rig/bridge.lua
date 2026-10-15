-- Test-rig bridge for the official BizHawk build. PRACTICE TOOL ONLY: it reads
-- emulator memory, which is exactly what match code must never do. It exists
-- so the agent can be exercised against the real game without the 2018
-- emulator: each frame it sends the same RAM values the 2018 "Gyroscope Bot"
-- tool reads, and applies the pad states and rig commands it gets back.
--
-- Wire format (BizHawk's own socket API, length-prefixed by BizHawk):
--   out: comma-separated integers, see state() below
--   in:  "<p1 mask> <p2 mask>" then zero or more "|cmd arg"

local m = mainmemory
local BITS = { {"Up", 1}, {"Down", 2}, {"Left", 4}, {"Right", 8}, {"Y", 16}, {"B", 32},
               {"X", 64}, {"A", 128}, {"L", 256}, {"R", 512}, {"Start", 1024}, {"Select", 2048} }
local watch = {}

local function pad(mask)
  local t = {}
  for _, b in ipairs(BITS) do
    t[b[1]] = (math.floor(mask / b[2]) % 2) == 1
  end
  return t
end

-- Same addresses, widths and order as the 2018 tool's getters.
local function state()
  local t = {
    emu.framecount(), m.read_u8(0x18F3),
    m.read_u8(0x5D1), m.read_u8(0x530), m.read_u16_le(0x22), m.read_u8(0x50A),
    m.read_u8(0x5EA), m.read_u8(0x544), m.read_u8(0x5E9), m.read_u32_le(0x5E5),
    m.read_u8(0x7D1), m.read_u8(0x730), m.read_u16_le(0x26), m.read_u8(0x70A),
    m.read_u8(0x7EA), m.read_u8(0x744), m.read_u8(0x7E9), m.read_u32_le(0x7E5),
    m.read_u8(0x5ED), m.read_u8(0x7EB) }
  for _, a in ipairs(watch) do
    t[#t + 1] = m.read_u8(a)
  end
  return table.concat(t, ",")
end

local function run(cmd, arg)
  if cmd == "load" then
    savestate.load(arg, true)
  elseif cmd == "save" then
    savestate.save(arg, true)
  elseif cmd == "shot" then
    client.screenshot(arg)
  elseif cmd == "dump" then
    local f = io.open(arg, "wb")
    if f then
      local bytes = m.read_bytes_as_array(0, m.getcurrentmemorydomainsize())
      local parts = {}
      for i = 0, #bytes do
        if bytes[i] ~= nil then parts[#parts + 1] = string.char(bytes[i]) end
      end
      f:write(table.concat(parts))
      f:close()
    end
  elseif cmd == "watch" then
    watch = {}
    for a in string.gmatch(arg, "%d+") do
      watch[#watch + 1] = tonumber(a)
    end
  elseif cmd == "speed" then
    client.speedmode(tonumber(arg))
  elseif cmd == "throttle" then
    emu.limitframerate(arg == "1")
  elseif cmd == "skip" then
    client.frameskip(tonumber(arg))
  elseif cmd == "sound" then
    client.SetSoundOn(arg == "1")
  elseif cmd == "poke" then
    -- practice-only: write one byte of game memory (used to hurry through
    -- one-player mode when collecting a save state for every CPU opponent)
    local a, v = string.match(arg, "(%d+)%s+(%d+)")
    if a then m.write_u8(tonumber(a), tonumber(v)) end
  elseif cmd == "quit" then
    client.exit()
  end
end

client.SetSoundOn(false)
comm.socketServerSetTimeout(30000)
console.log("rig bridge: " .. emu.getsystemid() .. " " .. m.getname() .. " "
            .. m.getcurrentmemorydomainsize())

local silent = 0
while true do
  comm.socketServerSend(state())
  local r = comm.socketServerResponse()
  if r == nil or r == "" then
    silent = silent + 1
    if silent >= 3 then
      console.log("rig bridge: server gone, closing")
      client.exit()
    end
  else
    silent = 0
    local head = string.match(r, "^[^|]*")
    local m1, m2 = string.match(head, "(%d+)%s+(%d+)")
    if m1 then
      joypad.set(pad(tonumber(m1)), 1)
      joypad.set(pad(tonumber(m2)), 2)
    end
    for cmd, arg in string.gmatch(r, "|(%a+) ?([^|]*)") do
      run(cmd, arg)
    end
  end
  emu.frameadvance()
end
