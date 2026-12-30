-- Hub checks against Anomaly 1.5.3 task sections and trade configs.
-- Includes and section inheritance are resolved the way the loaded ini is read.
-- This is not in-game proof.

local root = arg[0]:match("^(.*)[/\\]tools[/\\]") or "."
local fixture = root .. "/tools/fixtures/anomaly_153"
local failures = 0

local function fail(msg)
    failures = failures + 1
    io.stderr:write(msg .. "\n")
end

local function read_file(path)
    local handle = io.open(path, "r")
    if not handle then
        return nil
    end
    local text = handle:read("*a")
    handle:close()
    return text
end

local function trim(text)
    return (string.gsub(text or "", "^%s+", ""):gsub("%s+$", ""))
end

local function parse_ltx(text, base_dir, seen)
    local sections = {}
    local order = {}
    seen = seen or {}
    for line in string.gmatch(text .. "\n", "(.-)\n") do
        local stripped = string.gsub(line, ";.*$", "")
        local include = string.match(stripped, '^#include%s+"([^"]+)"')
        if include then
            local path = base_dir .. "/" .. string.gsub(include, "\\", "/")
            if not seen[path] then
                seen[path] = true
                local included = read_file(path)
                if included then
                    local nested = parse_ltx(included, string.match(path, "^(.*)/[^/]+$") or base_dir, seen)
                    for name, rows in pairs(nested.sections) do
                        sections[name] = rows
                    end
                end
            end
        else
            local name, parents = string.match(stripped, "^%[([^%]]+)%]%s*:?%s*(.*)$")
            if name then
                current = name
                if not sections[current] then
                    sections[current] = { rows = {}, parents = {} }
                    order[#order + 1] = current
                end
                if parents and parents ~= "" then
                    for parent in string.gmatch(parents, "[^,]+") do
                        sections[current].parents[#sections[current].parents + 1] = trim(parent)
                    end
                end
            elseif current and trim(stripped) ~= "" then
                local key, value = string.match(stripped, "^([^=]+)=(.*)$")
                if key then
                    sections[current].rows[#sections[current].rows + 1] = { trim(key), trim(value) }
                else
                    sections[current].rows[#sections[current].rows + 1] = { trim(stripped), "" }
                end
            end
        end
    end
    return { sections = sections, order = order }
end

local function resolve(parsed)
    local resolved = {}
    local function rows_of(name, stack)
        if resolved[name] then
            return resolved[name]
        end
        local section = parsed.sections[name]
        if not section then
            return {}
        end
        stack = stack or {}
        if stack[name] then
            return {}
        end
        stack[name] = true
        local merged = {}
        local index = {}
        for i = 1, #section.parents do
            local parent_rows = rows_of(section.parents[i], stack)
            for j = 1, #parent_rows do
                local key = parent_rows[j][1]
                if not index[key] then
                    index[key] = #merged + 1
                    merged[#merged + 1] = { key, parent_rows[j][2] }
                end
            end
        end
        for i = 1, #section.rows do
            local key = section.rows[i][1]
            if index[key] then
                merged[index[key]][2] = section.rows[i][2]
            else
                index[key] = #merged + 1
                merged[#merged + 1] = { key, section.rows[i][2] }
            end
        end
        resolved[name] = merged
        return merged
    end
    for name, _ in pairs(parsed.sections) do
        rows_of(name)
    end
    return resolved
end

local function make_ini(resolved)
    local ini = { resolved = resolved }
    function ini:section_exist(name)
        return self.resolved[name] ~= nil
    end
    function ini:line_count(name)
        return #(self.resolved[name] or {})
    end
    function ini:line_exist(name, key)
        local rows = self.resolved[name] or {}
        for i = 1, #rows do
            if rows[i][1] == key then
                return true
            end
        end
        return false
    end
    function ini:r_line(name, index)
        local row = (self.resolved[name] or {})[index + 1]
        if not row then
            return false, "", ""
        end
        return true, row[1], row[2]
    end
    function ini:r_string_ex(name, key)
        local rows = self.resolved[name] or {}
        for i = 1, #rows do
            if rows[i][1] == key then
                return rows[i][2]
            end
        end
        return nil
    end
    function ini:r_string_to_condlist(name, key)
        return self:r_string_ex(name, key)
    end
    function ini:r_float_ex(name, key)
        return tonumber(self:r_string_ex(name, key))
    end
    return ini
end

local loaded = {}
local function load_fixture(rel)
    if loaded[rel] then
        return loaded[rel]
    end
    local path = fixture .. "/" .. rel
    local text = read_file(path)
    if not text then
        return nil
    end
    local dir = string.match(path, "^(.*)/[^/]+$")
    loaded[rel] = make_ini(resolve(parse_ltx(text, dir)))
    return loaded[rel]
end

function ini_file(path)
    local rel = string.gsub(path, "\\", "/")
    rel = string.gsub(rel, "^items/trade/", "items/trade/")
    return load_fixture(rel)
end

local created = {}
function create_ini_file(text)
    created[#created + 1] = text
    local parsed = parse_ltx(text, fixture)
    return make_ini(resolve(parsed))
end

function system_ini()
    return {
        section_exist = function()
            return true
        end,
        r_string_ex = function(_, section, key)
            if key == "kind" then
                if string.find(section, "wpn_", 1, true) then return "w_rifle" end
                if string.find(section, "outfit", 1, true) then return "o_outfit" end
                if section == "bread" or section == "kolbasa" then return "i_food" end
                if section == "vodka" or section == "beer" then return "i_drink" end
                if section == "medkit" or section == "bandage" then return "i_medical" end
                if string.find(section, "cigar", 1, true) or string.find(section, "tobacco", 1, true) then return "i_misc" end
                return "i_misc"
            end
            if key == "class" and string.find(section, "outfit", 1, true) then
                return "EQU_STLK"
            end
            if key == "inv_name" then
                return section
            end
            return nil
        end,
    }
end

function has_alife_info()
    return false
end

db = { actor = {}, storage = {} }
AC_ID = 0
relation_registry = { community_goodwill = function() return 0 end }
xr_conditions = {}
game = { translate_string = function(id) return id end }
function RegisterScriptCallback() end
sin_campaign_story = { actor_is_sin = function() return true end }
trade_manager = {
    trade_init = function() end,
    update = function() end,
    get_buy_discount = function() return 1 end,
    get_sell_discount = function() return 1 end,
    get_trade_profile = function() return nil end,
    setup_buy_sell_conditions = function() end,
}

dofile(root .. "/gamedata/scripts/sin_campaign_trade.script")
on_game_start()
refresh_hub_trade()

local function section_value(text, section, key)
    local inside = false
    for line in string.gmatch(text .. "\n", "(.-)\n") do
        local name = string.match(line, "^%[([^%]]+)%]")
        if name then
            inside = name == section
        elseif inside then
            local found, value = string.match(line, "^([%w_]+)%s*=%s*(.*)$")
            if found == key then
                return value, true
            end
            if trim(line) == key then
                return "", true
            end
        end
    end
    return nil, false
end

local dazhbog = created[1] or ""
local lekobog = created[2] or ""
local kormobog = created[3] or ""
if dazhbog == "" or kormobog == "" then
    fail("derived configs were not built from the vanilla fixtures")
end

-- Vanilla Sidorovich does not price weapons in trade_generic_sell. Unlisted
-- stock can still be sold. A blank entry is NO TRADE, so Dazhbog must not
-- inherit the mechanic weapon blacklist.
local weapon_price, weapon_listed = section_value(dazhbog, "trade_generic_sell", "wpn_pm")
if weapon_listed and (weapon_price == nil or weapon_price == "") then
    fail("Dazhbog sell conditions blanked Sidorovich weapon wpn_pm")
end
local supply_price = section_value(dazhbog, "supplies_1", "wpn_pm")
if not supply_price or supply_price == "" then
    fail("Dazhbog supplies lost Sidorovich weapon wpn_pm")
end
local _, food_listed = section_value(dazhbog, "trade_generic_sell", "bread")
if food_listed then
    local food_price = section_value(dazhbog, "trade_generic_sell", "bread")
    if food_price and food_price ~= "" then
        fail("Dazhbog still sells bread")
    end
end
local armor_price = section_value(dazhbog, "trade_generic_sell", "stalker_outfit")
if armor_price and armor_price ~= "" then
    fail("Dazhbog still sells Loner armor")
end
local sid = load_fixture("items/trade/trade_stalker_sidorovich.ltx")
local sid_armor = sid:r_string_ex("trade_generic_sell", "stalker_outfit")
local sin_price = nil
for line in string.gmatch(dazhbog, "[^\n]+") do
    local key, value = string.match(line, "^(greh_[%w_]*outfit)%s*=%s*(.*)$")
    if key and string.find(dazhbog, "[trade_generic_sell]", 1, true) then
        -- checked below against the sell block only
    end
end
local sell_block = string.match(dazhbog, "%[trade_generic_sell%](.-)\n%[") or ""
for line in string.gmatch(sell_block, "[^\n]+") do
    local key, value = string.match(line, "^(greh_[%w_]+)%s*=%s*(.*)$")
    if key then
        sin_price = value
        if sid_armor and value ~= sid_armor then
            fail("Sin armor sell price " .. tostring(value) .. " is not the replaced armor price " .. tostring(sid_armor))
        end
    end
end

local barman = load_fixture("items/trade/trade_generic_barman.ltx")
local blank_key = nil
local barman_sell = barman.resolved.trade_generic_sell or {}
for i = 1, #barman_sell do
    if barman_sell[i][2] == "" then
        blank_key = barman_sell[i][1]
        break
    end
end
if not blank_key then
    fail("vanilla barman sell list has no resolved no-trade blank")
else
    local value, listed = section_value(kormobog, "trade_generic_sell", blank_key)
    if not listed or (value and value ~= "") then
        fail("Kormobog dropped barman no-trade entry " .. blank_key)
    end
end
local _, k_weapon = section_value(kormobog, "trade_generic_sell", "wpn_pm")
if k_weapon then
    local price = section_value(kormobog, "trade_generic_sell", "wpn_pm")
    if price and price ~= "" then
        fail("Kormobog sells a weapon")
    end
end
local bread_price = section_value(kormobog, "supplies_1", "bread")
if not bread_price or bread_price == "" then
    fail("Kormobog lost barman bread")
end
local bread_sell, bread_listed = section_value(kormobog, "trade_generic_sell", "bread")
if bread_listed and (bread_sell == nil or bread_sell == "") then
    fail("Kormobog sell conditions blanked bread")
end

-- Task adaptation against the real vanilla sections.
local task_files = {
    "misc/task/tm_dynamic.ltx",
    "misc/task/tm_bar.ltx",
    "misc/task/tm_marsh.ltx",
    "misc/task/tm_red_forest.ltx",
}
local task_ini_sections = {}
for i = 1, #task_files do
    local ini = load_fixture(task_files[i])
    if ini then
        for name, rows in pairs(ini.resolved) do
            task_ini_sections[name] = rows
        end
    end
end
task_manager = { task_ini = make_ini(task_ini_sections) }

dofile(root .. "/gamedata/scripts/sin_campaign_tasks.script")

local jobs = {
    { hub = "sin_campaign_stribog_bounty", source = "simulation_task_63" },
    { hub = "sin_campaign_stribog_camp", source = "simulation_task_64" },
    { hub = "sin_campaign_stribog_docs", source = "simulation_task_46" },
    { hub = "sin_campaign_kormobog_artifact", source = "bar_visitors_barman_stalker_trader_task_1" },
    { hub = "sin_campaign_kormobog_bounty", source = "bar_visitors_barman_stalker_trader_task_2" },
    { hub = "sin_campaign_kormobog_lair", source = "bar_visitors_barman_stalker_trader_task_3" },
    { hub = "sin_campaign_kormobog_trophy", source = "bar_visitors_barman_stalker_trader_task_4" },
    { hub = "sin_campaign_kormobog_docs", source = "bar_visitors_barman_stalker_trader_task_5" },
    { hub = "sin_campaign_kormobog_meat", source = "mar_base_stalker_barmen_task_3" },
    { hub = "sin_campaign_kormobog_food", source = "simulation_task_53" },
    { hub = "sin_campaign_dazhbog_tools_1", source = "red_greh_tech_task_1" },
    { hub = "sin_campaign_lekobog_drugkit", source = "bar_dolg_medic_task_1" },
}

local function effects_of(text)
    local found = {}
    for name in string.gmatch(text or "", "([%w_]+)%(") do
        found[#found + 1] = name
    end
    for flag in string.gmatch(text or "", "([%+%-][%w_]+)") do
        found[#found + 1] = flag
    end
    return found
end

for i = 1, #jobs do
    local job = jobs[i]
    local ini = task_manager.task_ini
    if not ini:section_exist(job.source) then
        fail("vanilla fixture missing " .. job.source)
    else
        for _, field in ipairs({ "on_complete", "on_fail", "on_cancel" }) do
            local source = ini:r_string_ex(job.source, field)
            if source and source ~= "" then
                local adapted = adapt_task_condlist(source, job.source, job.hub)
                local original = effects_of(source)
                for e = 1, #original do
                    local effect = original[e]
                    local mapped = string.gsub(effect, job.source, job.hub)
                    mapped = string.gsub(mapped, "bar_dolg_medic_drugkit_done", "sin_campaign_lekobog_drugkit_done")
                    mapped = string.gsub(mapped, "red_greh_tech_upgrade_tier_", "sin_campaign_dazhbog_upgrade_tier_")
                    if not string.find(adapted, mapped, 1, true) and not string.find(effect, "goodwill", 1, true) then
                        fail(job.hub .. " " .. field .. " dropped " .. effect)
                    end
                end
                if string.find(source, "complete_task_inc_goodwill", 1, true) and not string.find(adapted, "complete_task_inc_goodwill", 1, true) then
                    fail(job.hub .. " lost completion goodwill")
                end
                if string.find(adapted, "complete_task_inc_goodwill%(%d+:greh%)") == nil and string.find(source, "goodwill", 1, true) and field == "on_complete" then
                    fail(job.hub .. " completion goodwill is not paid to Sin")
                end
                if string.find(source, "drx_sl_quest_item_task_1_started", 1, true) and not string.find(adapted, "-drx_sl_quest_item_task_1_started", 1, true) then
                    fail(job.hub .. " " .. field .. " dropped document-job cleanup")
                end
            end
        end
    end
end

-- Fresh Sin start after Among Brothers: at least one radiant job must be choosable.
-- Assault validation is allowed to fail; fetch and bounty sources have no such gate.
local info = {}
function has_alife_info(id)
    return info[id] == true
end
xr_conditions = xr_conditions or {}
xr_conditions.validate_assault_task = function()
    return false
end
xr_logic = {
    parse_condlist = function(_, _, _, src) return src end,
    pick_section_from_condlist = function(_, _, src)
        if type(src) ~= "string" then
            return src
        end
        if string.find(src, "validate_assault_task", 1, true) then
            return "false"
        end
        if string.find(src, "-drx_sl_quest_item_task_1_started", 1, true) then
            return "true"
        end
        return "true"
    end,
}
task_manager.get_task_manager = function()
    return { task_info = {}, give_task = function() end }
end
dofile(root .. "/gamedata/scripts/sin_campaign_tasks.script")

local sources = {
    { who = "stribog", hub = "sin_campaign_stribog_bounty", source = "simulation_task_63" },
    { who = "stribog", hub = "sin_campaign_stribog_camp", source = "simulation_task_64" },
    { who = "stribog", hub = "sin_campaign_stribog_docs", source = "simulation_task_46" },
    { who = "kormobog", hub = "sin_campaign_kormobog_artifact", source = "bar_visitors_barman_stalker_trader_task_1" },
    { who = "kormobog", hub = "sin_campaign_kormobog_bounty", source = "bar_visitors_barman_stalker_trader_task_2" },
    { who = "kormobog", hub = "sin_campaign_kormobog_lair", source = "bar_visitors_barman_stalker_trader_task_3" },
    { who = "kormobog", hub = "sin_campaign_kormobog_trophy", source = "bar_visitors_barman_stalker_trader_task_4" },
    { who = "kormobog", hub = "sin_campaign_kormobog_docs", source = "bar_visitors_barman_stalker_trader_task_5" },
    { who = "kormobog", hub = "sin_campaign_kormobog_meat", source = "mar_base_stalker_barmen_task_3" },
    { who = "kormobog", hub = "sin_campaign_kormobog_food", source = "simulation_task_53" },
}
local hub_tasks = read_file(root .. "/gamedata/configs/misc/task/tm_sin_campaign.ltx") or ""
for i = 1, #sources do
    local row = sources[i]
    local ini = task_manager.task_ini
    if not ini:section_exist(row.source) then
        fail(row.source .. " is missing from the base Anomaly task configs")
    else
        local precondition = ini:r_string_ex(row.source, "precondition")
        if precondition and string.find(precondition, "validate_assault_task", 1, true) then
            if not string.find(hub_tasks, "[" .. row.hub .. "]", 1, true) then
                fail(row.source .. " assault precondition can never pass: hub task " .. row.hub .. " is missing")
            end
        elseif precondition and string.find(precondition, "%+") then
            fail(row.source .. " precondition requires an info flag a fresh Sin start does not have: " .. precondition)
        end
    end
end

math.randomseed(1)
local stribog_job = choose_source("stribog")
local kormobog_job = choose_source("kormobog")
if not stribog_job then
    fail("choose_source returned no Stribog job on a fresh Sin start")
end
if not kormobog_job then
    fail("choose_source returned no Kormobog job on a fresh Sin start")
end

-- An active job must make can_offer false, so the unavailable reply is the only valid one.
task_manager.get_task_manager = function()
    return {
        task_info = {
            sin_campaign_kormobog_artifact = { t = {} },
            sin_campaign_stribog_bounty = { t = {} },
        },
        give_task = function() end,
    }
end
if can_offer("kormobog") then
    fail("can_offer stayed true while a Kormobog job was active")
end
if can_offer("stribog") then
    fail("can_offer stayed true while a Stribog job was active")
end
if not job_active("kormobog") or not job_active("stribog") then
    fail("job_active did not see the live hub jobs")
end

-- A repeatable job must be allowed to pay again after it is given again.
local payouts = 0
db.actor = {
    money = function() return 0 end,
}
xr_logic = {
    parse_condlist = function(_, _, _, src) return src end,
    pick_section_from_condlist = function()
        payouts = payouts + 1
    end,
}
sin_campaign_complete_job(db.actor, db.actor, { "sin_campaign_kormobog_artifact" })
sin_campaign_complete_job(db.actor, db.actor, { "sin_campaign_kormobog_artifact" })
if payouts ~= 1 then
    fail("the same acceptance paid " .. tostring(payouts) .. " times")
end
-- A later acceptance must be able to pay again. The guard is not a save flag.
dofile(root .. "/gamedata/scripts/sin_campaign_tasks.script")
sin_campaign_complete_job(db.actor, db.actor, { "sin_campaign_kormobog_artifact" })
if payouts ~= 2 then
    fail("a repeated job did not pay on its second run")
end

-- Stub buy_supplies must be evaluable. A forward local in the tier condition crashes restock.
local stub = read_file(root .. "/gamedata/configs/items/trade/trade_sin_campaign_sidorovich.ltx") or ""
local supplies = string.match(stub, "buy_supplies%s*=%s*([^%c]+)")
if not supplies or not string.find(supplies, "sin_campaign_supply_tier", 1, true) then
    fail("Dazhbog stub buy_supplies does not use the hub tier condition")
elseif not xr_conditions or not xr_conditions.sin_campaign_supply_tier then
    fail("hub tier condition was not registered")
else
    local npc = {
        is_stalker = function() return true end,
        profile_name = function() return "sin_campaign_dazhbog" end,
    }
    local ok, result = pcall(xr_conditions.sin_campaign_supply_tier, db.actor, npc, { "1" })
    if not ok then
        fail("stub buy_supplies tier condition crashed: " .. tostring(result))
    end
end

local bread_blank = section_value(created[1] or "", "trade_generic_sell", "bread")
if bread_blank ~= "" then
    fail("Dazhbog sell conditions did not blank bread")
end

if failures > 0 then
    os.exit(1)
end
print("hub service harness passed against Anomaly 1.5.3 fixtures; not in-game proof")
print("GAMMA trade files were not available to this test")
