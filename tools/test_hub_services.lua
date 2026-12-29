-- Offline checks for hub trade and task wiring.
-- Stubs follow Anomaly 1.5.3 signatures. This is not in-game proof.

local root = arg[0]:match("^(.*)[/\\]tools[/\\]") or "."
local failures = 0

local function fail(msg)
    failures = failures + 1
    io.stderr:write(msg .. "\n")
end

-- CScriptIniFile:r_line returns result, key, value.
local function make_ini(sections)
    local ini = { sections = sections }
    function ini:section_exist(name)
        return self.sections[name] ~= nil
    end
    function ini:line_count(name)
        local rows = self.sections[name] or {}
        return #rows
    end
    function ini:line_exist(name, key)
        local rows = self.sections[name] or {}
        for i = 1, #rows do
            if rows[i][1] == key then
                return true
            end
        end
        return false
    end
    function ini:r_line(name, index, key_out, val_out)
        local rows = self.sections[name] or {}
        local row = rows[index + 1]
        if not row then
            return false, key_out, val_out
        end
        return true, row[1], row[2]
    end
    function ini:r_string_ex(name, key)
        local rows = self.sections[name] or {}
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

local sid = make_ini({
    trader = {
        { "buy_condition", "trade_generic_buy" },
        { "sell_condition", "trade_generic_sell" },
        { "buy_supplies", "{=actor_goodwill_ge(stalker:400)} supplies_2, supplies_1" },
        { "discounts", "discount_trasher" },
    },
    discount_trasher = {
        { "buy", "1" },
        { "sell", "1" },
    },
    trade_generic_buy = {
        { "bread", "0.5" },
        { "wpn_pm", "0.4" },
        { "cigarettes", "0.5" },
    },
    trade_generic_sell = {
        { "bread", "1.2" },
        { "wpn_pm", "1.5" },
        { "cigarettes", "1.2" },
        { "stalker_outfit", "2" },
    },
    supplies_1 = {
        { "wpn_pm", "1, 0.8" },
        { "bread", "2, 0.8" },
        { "cigarettes", "2, 0.8" },
        { "stalker_outfit", "1, 0.8" },
    },
    supplies_2 = {
        { "wpn_pm", "1, 0.8" },
        { "stalker_outfit", "1, 0.8" },
    },
})

local mech = make_ini({
    trader = {
        { "buy_condition", "trade_generic_buy" },
        { "sell_condition", "trade_generic_sell" },
        { "discounts", "discount_trasher" },
    },
    discount_trasher = { { "buy", "1" }, { "sell", "1" } },
    trade_generic_buy = { { "gun_oil", "0.5" } },
    trade_generic_sell = { { "gun_oil", "1.4" } },
    supplies_1 = { { "gun_oil", "1, 0.8" } },
})

local barman = make_ini({
    trader = {
        { "buy_condition", "trade_generic_buy" },
        { "sell_condition", "trade_generic_sell" },
        { "buy_supplies", "supplies_1" },
        { "discounts", "discount_barman" },
    },
    discount_barman = { { "buy", "1" }, { "sell", "1" } },
    trade_generic_buy = { { "bread", "0.5" }, { "medkit", "0.4" } },
    trade_generic_sell = { { "bread", "1.2" }, { "medkit", "1.5" }, { "wpn_pm", "2" } },
    supplies_1 = { { "bread", "3, 0.8" }, { "medkit", "1, 0.8" } },
})

local medic = make_ini({
    trader = {
        { "buy_condition", "trade_generic_buy" },
        { "sell_condition", "trade_generic_sell" },
        { "buy_supplies", "{=drugkit_task_done()} supplies_2, supplies_1" },
        { "discounts", "discount_medic" },
    },
    discount_medic = { { "buy", "1" }, { "sell", "1" } },
    trade_generic_buy = { { "medkit", "0.5" } },
    trade_generic_sell = { { "medkit", "1.4" } },
    supplies_1 = { { "bandage", "2, 0.8" } },
    supplies_2 = { { "medkit", "2, 0.8" } },
})

local files = {
    ["items\\trade\\trade_stalker_sidorovich.ltx"] = sid,
    ["items\\trade\\trade_generic_mechanic.ltx"] = mech,
    ["items\\trade\\trade_generic_barman.ltx"] = barman,
    ["items\\trade\\trade_generic_medic.ltx"] = medic,
    ["items\\trade\\trade_greh.ltx"] = make_ini({
        supplies_1 = { { "greh_outfit", "1, 0.8" } },
    }),
}

function ini_file(path)
    return files[path]
end

local created = {}
function create_ini_file(text)
    created[#created + 1] = text
    local sections = {}
    local current = nil
    for line in string.gmatch(text, "[^\n]+") do
        local name = string.match(line, "^%[([^%]]+)%]")
        if name then
            current = name
            sections[current] = sections[current] or {}
        elseif current then
            local key, value = string.match(line, "^([^=]+)=%s*(.*)$")
            if key then
                key = string.gsub(key, "%s+$", "")
                sections[current][#sections[current] + 1] = { key, value }
            elseif line ~= "" then
                sections[current][#sections[current] + 1] = { line, "" }
            end
        end
    end
    return make_ini(sections)
end

local kinds = {
    bread = { kind = "i_food", class = "II_FOOD" },
    cigarettes = { kind = "i_misc", class = "II_ATTCH" },
    wpn_pm = { kind = "w_pistol", class = "WP_PM" },
    stalker_outfit = { kind = "o_outfit", class = "EQU_STLK" },
    greh_outfit = { kind = "o_outfit", class = "EQU_STLK" },
    gun_oil = { kind = "i_repair", class = "II_ATTCH" },
    medkit = { kind = "i_medical", class = "II_MEDKI" },
    bandage = { kind = "i_medical", class = "II_BANDG" },
}

function system_ini()
    return {
        section_exist = function(_, section)
            return kinds[section] ~= nil
        end,
        r_string_ex = function(_, section, key)
            return kinds[section] and kinds[section][key] or nil
        end,
    }
end

local infos = { actor_greh = true }
function has_alife_info(id)
    return infos[id] == true
end

db = { actor = { id = function() return 0 end }, storage = {} }
AC_ID = 0
relation_registry = {
    community_goodwill = function()
        return 0
    end,
}
xr_conditions = {}
xr_logic = {
    parse_condlist = function(_, _, _, src)
        return src
    end,
    pick_section_from_condlist = function(_, _, cond)
        if type(cond) == "string" and string.find(cond, "supplies_2", 1, true) and string.find(cond, "greh:400", 1, true) then
            return "supplies_1"
        end
        if type(cond) == "string" and string.find(cond, "drugkit", 1, true) then
            return "supplies_1"
        end
        return "supplies_1"
    end,
}

local callbacks = {}
function RegisterScriptCallback(name, fn)
    callbacks[name] = fn
end

sin_campaign_story = {
    actor_is_sin = function()
        return true
    end,
}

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

if #created < 3 then
    fail("derived trade configs were not built from installed sources")
end

local dazhbog_text = created[1] or ""
if not string.find(dazhbog_text, "wpn_pm", 1, true) then
    fail("Dazhbog stock lost a Sidorovich weapon; r_line was probably read as key, value")
end
if string.find(dazhbog_text, "\nbread", 1, true) or string.find(dazhbog_text, "bread =", 1, true) then
    fail("Dazhbog stock still contains food")
end
if not string.find(dazhbog_text, "cigarettes", 1, true) then
    fail("Dazhbog stock dropped tobacco")
end
if string.find(dazhbog_text, "stalker_outfit", 1, true) then
    fail("Dazhbog stock kept Loner armor")
end
if not string.find(dazhbog_text, "greh_outfit", 1, true) then
    fail("Dazhbog stock did not substitute Sin armor where Sidorovich sold armor")
end
if not string.find(dazhbog_text, "actor_goodwill_ge(greh:400)", 1, true) then
    fail("Dazhbog goodwill condlist was not rewritten to Sin")
end
if not string.find(dazhbog_text, "gun_oil", 1, true) then
    fail("Dazhbog stock is missing mechanic supplies")
end

local kormobog_text = created[3] or created[2] or ""
-- rebuild order: dazhbog, lekobog, kormobog
kormobog_text = created[#created] or ""
if string.find(kormobog_text, "medkit", 1, true) or string.find(kormobog_text, "wpn_pm", 1, true) then
    fail("Kormobog stock is not limited to food and drink")
end
if not string.find(kormobog_text, "bread", 1, true) then
    fail("Kormobog stock lost barman food")
end

local medic_text = ""
for i = 1, #created do
    if string.find(created[i], "sin_campaign_lekobog_drugkit_ready", 1, true) then
        medic_text = created[i]
    end
end
if medic_text == "" then
    fail("Lekobog supplies condlist was not remapped to his own drugkit flag")
end

-- Task source parsing uses the installed fetch_func shape.
local task_sections = {
    red_greh_tech_task_1 = {
        { "fetch_func", "%=setup_generic_fetch_task(red_greh_tech_task_1_fetch:1:itm_basickit)%" },
        { "title", "red_greh_tech_task_1_name" },
    },
    bar_dolg_medic_task_1 = {
        { "fetch_func", "%=setup_generic_fetch_task(bar_dolg_medic_task_1_fetch:1:itm_drugkit)%" },
    },
}
task_manager = {
    task_ini = make_ini(task_sections),
}
kinds.itm_basickit = { inv_name = "basic_kit_name", kind = "i_repair" }
kinds.itm_drugkit = { inv_name = "drugkit_name", kind = "i_medical" }
game = {
    translate_string = function(id)
        return id
    end,
}

dofile(root .. "/gamedata/scripts/sin_campaign_tasks.script")
local tool = tool_item_name(1)
if tool ~= "basic_kit_name" then
    fail("tool fetch parser returned " .. tostring(tool) .. " instead of the item section")
end
local drug = drugkit_item_name()
if drug ~= "drugkit_name" then
    fail("drugkit fetch parser returned " .. tostring(drug) .. " instead of the item section")
end

-- Status functors set stage. A boolean return is not readiness.
local stage_seen = false
task_status_functor = {
    actor_has_fetch_item = function(tsk, task_id)
        stage_seen = true
        tsk.stage = 1
    end,
}
local live = {
    stage = 0,
    status_functor = "actor_has_fetch_item",
    t = {},
}
task_manager.get_task_manager = function()
    return {
        task_info = { sin_campaign_kormobog_artifact = live },
        give_task = function() end,
        set_task_completed = function() end,
        set_task_cancelled = function() end,
    }
end
if not ready_to_hand_in("kormobog") then
    fail("hand-in readiness ignored the stage set by the status functor")
end
if not stage_seen then
    fail("hand-in readiness did not call the status functor")
end

if failures > 0 then
    os.exit(1)
end
print("hub service harness passed (signature stubs only; not in-game proof)")
