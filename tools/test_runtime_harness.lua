-- Offline shape harness for Sin Campaign startup callbacks.
-- This is not in-game proof. It only checks that campaign scripts survive
-- Anomaly 1.5.3 table shapes, especially SIMBOARD.squads[id] = true.

local root = arg[0]:match("^(.*)[/\\]tools[/\\]") or "."
local scripts = root .. "/gamedata/scripts/"

local failures = 0

local function fail(msg)
    failures = failures + 1
    io.stderr:write(msg .. "\n")
end

local function squad_object(id, section, player_id, member_id)
    local obj = {
        id = id,
        player_id = player_id,
        scripted_target = nil,
    }
    function obj:section_name()
        return section
    end
    function obj:squad_members()
        local done = false
        return function()
            if done then
                return nil
            end
            done = true
            return { id = member_id }
        end
    end
    function obj:remove_squad()
        self.removed = true
    end
    return obj
end

local objects = {
    [10] = squad_object(10, "stalker_sim_squad", "stalker", 11),
    [11] = {
        id = 11,
        section_name = function()
            return "sin_campaign_chernobog"
        end,
    },
    [20] = squad_object(20, "simulation_dog", "monster_predatory_day", 21),
}

local function alife_object(id)
    return objects[id]
end

local callbacks = {}
function RegisterScriptCallback(name, fn)
    callbacks[name] = callbacks[name] or {}
    callbacks[name][#callbacks[name] + 1] = fn
end

local created = {}
SIMBOARD = {
    -- Real Anomaly shape: id -> true, never the squad object.
    squads = {
        [10] = true,
        [20] = true,
    },
    smarts_by_names = {
        gen_undeground_smart_mlr_giant = { id = 100 },
        katacomb_smart_terrain = { id = 200 },
        gen_undeground_smart_mlr_burers = { id = 101 },
        gen_undeground_smart_mlr_controller = { id = 102 },
    },
    smarts = {
        [100] = { squads = { [20] = true } },
        [101] = { squads = {} },
        [102] = { squads = {} },
        [200] = { squads = {} },
    },
}

function SIMBOARD:create_squad(smart, section)
    local id = 1000 + #created
    local squad = squad_object(id, section, "greh", id + 1)
    objects[id] = squad
    self.squads[id] = true
    created[#created + 1] = squad
    return squad
end

utils_obj = {
    create_squad = function(section, smart_name)
        local smart = SIMBOARD.smarts_by_names[smart_name]
        if not smart then
            return nil
        end
        return SIMBOARD:create_squad(smart, section)
    end,
}

sin_campaign_story = {
    actor_is_sin = function()
        return true
    end,
    recalled_npc_id = function(key)
        -- A stale member id must not be accepted as a squad.
        if key == "sin_campaign_chernobog_squad" then
            return 11
        end
        return nil
    end,
    remember_npc_id = function() end,
}

db = {
    actor = {
        give_info_portion = function() end,
    },
}

has_alife_info = function()
    return false
end

is_squad_monster = {
    monster_predatory_day = true,
}

get_object_story_id = function()
    return nil
end

_G.alife_object = alife_object

local function load_script(name)
    local path = scripts .. name
    local chunk, err = loadfile(path)
    if not chunk then
        fail("failed to load " .. name .. ": " .. tostring(err))
        return false
    end
    -- Anomaly loads each script into its own namespace.
    local env = setmetatable({}, { __index = _G })
    setfenv(chunk, env)
    local ok, runtime_err = pcall(chunk)
    if not ok then
        fail("failed to run " .. name .. ": " .. tostring(runtime_err))
        return false
    end
    local module_name = name:gsub("%.script$", "")
    _G[module_name] = env
    return true
end

if not load_script("sin_campaign_generators.script") then
    os.exit(1)
end
if not load_script("sin_campaign_hub.script") then
    os.exit(1)
end
if not load_script("modxml_sin_campaign.script") then
    os.exit(1)
end

if modxml_sin_campaign and modxml_sin_campaign.on_xml_read then
    fail("modxml_sin_campaign still defines on_xml_read")
end

local ok, err = pcall(function()
    sin_campaign_hub.on_game_start()
    sin_campaign_generators.on_game_start()
    modxml_sin_campaign.on_game_start()
end)
if not ok then
    fail("on_game_start failed: " .. tostring(err))
end

local function fire(name, ...)
    local list = callbacks[name] or {}
    for i = 1, #list do
        local call_ok, call_err = pcall(list[i], ...)
        if not call_ok then
            fail(name .. " failed: " .. tostring(call_err))
        end
    end
end

fire("actor_on_first_update")

local found_chernobog = false
for i = 1, #created do
    if created[i]:section_name() == "sin_campaign_chernobog_squad" then
        found_chernobog = true
    end
end
if not found_chernobog then
    fail("startup did not spawn campaign Chernobog after ignoring id->true squad entries")
end

if objects[20] and not objects[20].removed then
    fail("monster squad on the underground giant smart was not removed")
end

local dialogs = { "actor_break_dialog" }
local dialog_list = {
    has = function(_, id)
        for i = 1, #dialogs do
            if dialogs[i] == id then
                return i
            end
        end
    end,
    add = function(_, id)
        dialogs[#dialogs + 1] = id
    end,
}
fire("on_specific_character_dialog_list", "sin_campaign_chernobog", dialog_list)
local saw_intro = false
for i = 1, #dialogs do
    if dialogs[i] == "sin_campaign_chernobog_act1_intro" then
        saw_intro = true
    end
end
if not saw_intro then
    fail("on_game_start did not attach campaign dialogs")
end

-- Shaft fall guard. Shape check only; not in-game proof.
hit = { strike = 5, fire_wound = 8 }
level = {
    name = function()
        return "l13_generators"
    end,
}
local actor_pos = { x = -172.5, y = 12.0, z = -291.5 }
db.actor.id = function()
    return 0
end
db.actor.position = function()
    return actor_pos
end
db.actor.health = 1
db.actor.set_health_ex = function(self, value)
    self.health = value
end
time_global = function()
    return 5000
end
zzz_player_injuries = {
    health = { leftleg = 5, rightleg = 5 },
}

local function fire_hit(s_hit)
    local flags = { ret_value = true }
    fire("actor_on_before_hit", s_hit, 0, flags)
    return flags
end

-- Snapshot while standing in the shaft, then simulate GAMMA applying the fall
-- before our handler runs.
fire("actor_on_update")
db.actor.health = 0.1
zzz_player_injuries.health.leftleg = 1
local fall = {
    type = hit.strike,
    power = 1.2,
    draftsman = db.actor,
}
local fall_flags = fire_hit(fall)
if fall.power ~= 0 or fall_flags.ret_value ~= false then
    fail("shaft fall was not cancelled")
end
if db.actor.health ~= 1 or zzz_player_injuries.health.leftleg ~= 5 then
    fail("shaft fall did not restore health and limbs after a GAMMA-first hit")
end

-- GAMMA-after order: our handler zeroes power, then a later handler must see 0.
db.actor.health = 1
zzz_player_injuries.health.leftleg = 5
fire("actor_on_update")
local ordered = {
    type = hit.strike,
    power = 1.2,
    draftsman = db.actor,
}
local ordered_flags = { ret_value = true }
local handlers = callbacks["actor_on_before_hit"] or {}
for i = 1, #handlers do
    handlers[i](ordered, 0, ordered_flags)
end
local gamma_damage = ordered.power
if gamma_damage ~= 0 then
    fail("shaft fall left power for a later GAMMA handler")
end

actor_pos = { x = -177.86, y = 8.37, z = -300.82 }
local other_ladder = {
    type = hit.strike,
    power = 0.8,
    draftsman = db.actor,
}
local other_flags = fire_hit(other_ladder)
if other_ladder.power ~= 0.8 or other_flags.ret_value ~= true then
    fail("fall damage outside the substation shaft was cancelled")
end

actor_pos = { x = -172.5, y = 12.0, z = -291.5 }
local bullet = {
    type = hit.fire_wound,
    power = 0.4,
    draftsman = { id = function() return 44 end },
}
local bullet_flags = fire_hit(bullet)
if bullet.power ~= 0.4 or bullet_flags.ret_value ~= true then
    fail("non-fall damage inside the shaft was cancelled")
end

sin_campaign_story.actor_is_sin = function()
    return false
end
local non_sin = {
    type = hit.strike,
    power = 0.9,
    draftsman = db.actor,
}
local non_sin_flags = fire_hit(non_sin)
if non_sin.power ~= 0.9 or non_sin_flags.ret_value ~= true then
    fail("non-Sin shaft fall was cancelled")
end

-- Quest lookup must ignore non-inventory objects in db.storage and resolve
-- the campaign squad member even when story ids were never registered.
if not load_script("sin_campaign_story.script") then
    os.exit(1)
end
local profile_calls = 0
local crate = {
    profile_name = function()
        profile_calls = profile_calls + 1
        error("ProfileName available only for InventoryOwner")
    end,
}
local chernobog = {
    is_stalker = function()
        return true
    end,
    is_trader = function()
        return false
    end,
    profile_name = function()
        profile_calls = profile_calls + 1
        return "sin_campaign_chernobog"
    end,
}
db.storage = {
    [7] = {},
    [11] = {},
}
level = level or {}
level.object_by_id = function(id)
    if id == 7 then
        return crate
    end
    if id == 11 then
        return chernobog
    end
    return nil
end
-- Existing harness member object 11 has no is_stalker. Replace the lookup target.
objects[11] = {
    id = 11,
    section_name = function()
        return "sin_campaign_chernobog"
    end,
}
-- The startup spawn stores the member. Lookup must return that member and must
-- not call profile_name on the crate.
local found = sin_campaign_story.find_chernobog_id()
if type(found) ~= "number" then
    fail("find_chernobog_id did not resolve the campaign Chernobog, got " .. tostring(found))
end
if profile_calls ~= 0 then
    fail("profile_name was called even though the squad member was available")
end

-- Online fallback must skip the crate and accept the stalker.
for squad_id, _ in pairs(SIMBOARD.squads) do
    local squad = objects[squad_id]
    if squad and squad.section_name and squad:section_name() == "sin_campaign_chernobog_squad" then
        SIMBOARD.squads[squad_id] = nil
    end
end
sin_campaign_story.load_state({})
local scanned = sin_campaign_story.find_chernobog_id()
if scanned ~= 11 then
    fail("online profile scan did not find Chernobog, got " .. tostring(scanned))
end
if profile_calls ~= 1 then
    fail("profile scan called profile_name on a non-stalker object")
end

if failures > 0 then
    os.exit(1)
end

print("runtime harness passed (shape check only; not in-game proof)")
