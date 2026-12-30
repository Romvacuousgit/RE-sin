#!/usr/bin/env python3
"""Static checks for the Sin Campaign mod.

The filename is kept from v0.0 so existing commands still work.
v0.1 expands the same entry point with Lua 5.1 syntax, string-ID
cross-references, LTX sanity, and a containment audit.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = Path(__file__).resolve().parent
GAMEDATA = ROOT / "gamedata"
PREFIX = "sin_campaign"

REQUIRED_FILES = [
    GAMEDATA / "configs" / "mod_system_sin_campaign.ltx",
    GAMEDATA / "configs" / "items" / "items" / "items_sin_campaign.ltx",
    GAMEDATA / "configs" / "misc" / "task" / "tm_sin_campaign.ltx",
    GAMEDATA / "configs" / "misc" / "squad_descr" / "squad_descr_sin_campaign.ltx",
    GAMEDATA / "configs" / "scripts" / "sin_campaign" / "sin_campaign_chernobog.ltx",
    GAMEDATA / "configs" / "scripts" / "sin_campaign" / "sin_campaign_stribog.ltx",
    GAMEDATA / "configs" / "scripts" / "sin_campaign" / "sin_campaign_dazhbog.ltx",
    GAMEDATA / "configs" / "scripts" / "sin_campaign" / "sin_campaign_lekobog.ltx",
    GAMEDATA / "configs" / "scripts" / "sin_campaign" / "sin_campaign_kormobog.ltx",
    GAMEDATA / "configs" / "scripts" / "katacomb_hospital" / "smart" / "mod_katacomb_smart_terrain_sin_campaign.ltx",
    GAMEDATA / "configs" / "scripts" / "generators" / "smart" / "mod_gen_undeground_smart_mlr_giant_sin_campaign.ltx",
    GAMEDATA / "configs" / "items" / "trade" / "trade_sin_campaign_trade_generic_barman.ltx",
    GAMEDATA / "configs" / "gameplay" / "dialogs_sin_campaign.xml",
    GAMEDATA / "configs" / "gameplay" / "info_sin_campaign.xml",
    GAMEDATA / "configs" / "gameplay" / "npc_profile_sin_campaign.xml",
    GAMEDATA / "configs" / "gameplay" / "character_desc_sin_campaign.xml",
    GAMEDATA / "configs" / "text" / "eng" / "st_sin_campaign.xml",
    GAMEDATA / "configs" / "text" / "rus" / "st_sin_campaign.xml",
    GAMEDATA / "scripts" / "sin_campaign_story.script",
    GAMEDATA / "scripts" / "sin_campaign_dialogue.script",
    GAMEDATA / "scripts" / "modxml_sin_campaign.script",
    GAMEDATA / "scripts" / "sin_campaign_hub.script",
    GAMEDATA / "scripts" / "sin_campaign_generators.script",
    GAMEDATA / "scripts" / "sin_campaign_shield.script",
    GAMEDATA / "scripts" / "sin_campaign_trade.script",
    GAMEDATA / "scripts" / "sin_campaign_tasks.script",
    GAMEDATA / "configs" / "items" / "trade" / "trade_sin_campaign_sidorovich.ltx",
    GAMEDATA / "configs" / "items" / "trade" / "trade_sin_campaign_trade_generic_medic.ltx",
    GAMEDATA / "sounds" / "sin_campaign" / "sin_campaign_broken_shield1.ogg",
    GAMEDATA / "sounds" / "sin_campaign" / "sin_campaign_broken_shield2.ogg",
    GAMEDATA / "sounds" / "sin_campaign" / "sin_campaign_broken_shield3.ogg",
    GAMEDATA / "sounds" / "sin_campaign" / "sin_campaign_broken_shield4.ogg",
    GAMEDATA / "textures" / ".gitkeep",
    GAMEDATA / "sounds" / ".gitkeep",
    ROOT / "tools" / "check_skeleton.py",
    ROOT / "tools" / "package_mo2.py",
    ROOT / ".gitignore",
    ROOT / "README.md",
    ROOT / "AGENTS.md",
]

FORBIDDEN_BASENAMES = {
    "system.ltx",
    "dialogs.xml",
    "dialogs_katacomb.xml",
    "dialogs_pripyat.xml",
    "dialogs_redforest.xml",
    "dialogs_lostzone_ms.xml",
    "character_desc_general.xml",
    "character_desc_katacomb.xml",
    "character_desc_pripyat.xml",
    "character_desc_red_forest.xml",
    "character_desc_lostzone_ms.xml",
    "npc_profile.xml",
    "npc_profile_mlr.xml",
    "npc_profile_lostzone.xml",
    "task_manager.ltx",
    "game_relations.ltx",
    "game_story_ids.ltx",
    "spawn_sections.ltx",
    "axr_main.script",
    "bind_stalker.script",
    "task_functor.script",
    "task_status_functor.script",
    "level.ai",
    "level.spawn",
    "alife.ltx",
    "gameplay.ltx",
}

ALLOWED_DLTX_SECTIONS = {
    "dialogs",
    "info_portions",
    "profiles",
    "encyclopedia",
    "texture_desc",
    "story_ids",
    "exclusive",
}

# Engine logic/trade section names that cannot carry the campaign prefix.
ALLOWED_ENGINE_SECTIONS = {
    "logic",
    "trader",
    "trade_generic_buy",
    "trade_generic_sell",
    "supplies_1",
    "supplies_2",
    "supplies_3",
    "supplies_4",
    "supplies_5",
}

LTX_SECTION_RE = re.compile(r"^([!@]{0,2})\[([^\]:]+)\](?::.*)?\s*$")
LTX_ASSIGN_RE = re.compile(r"^([<>!@]{0,2})(\$?[A-Za-z0-9_]+)\s*=")
LTX_BARE_RE = re.compile(r"^[A-Za-z0-9_]+$")
STRING_ID_RE = re.compile(r'\bid\s*=\s*"([^"]+)"')
SAVE_KEY_RE = re.compile(r"""(?:SAVE_KEY|SAVE)\s*=\s*['"]([^'"]+)['"]""")
INFO_CALL_RE = re.compile(
    r"""(?:give_info_portion|disable_info_portion|has_alife_info)\(\s*['"]([^'"]+)['"]"""
)
INFO_LITERAL_RE = re.compile(r"""['"](sin_campaign_[A-Za-z0-9_]+)['"]""")
TEXT_TAG_RE = re.compile(r"<text>\s*([A-Za-z0-9_]+)\s*</text>")
LTX_STRING_FIELD_RE = re.compile(
    r"^(?:title|descr|description|inv_name|inv_name_short)\s*=\s*([A-Za-z0-9_]+)\s*$"
)

FORBIDDEN_SCRIPT_PATTERNS = [
    (re.compile(r"sim:release"), "sim:release is forbidden"),
    (re.compile(r"\bdestroy_object\b"), "destroy_object is forbidden"),
    (re.compile(r"set_npc_position"), "NPC position locking is forbidden"),
    (re.compile(r"force_set_position"), "NPC position locking is forbidden"),
    (re.compile(r"\*gameplay\*"), "wildcard gameplay DXML hooks are forbidden"),
    (
        re.compile(r"""find\(\s*['"]gameplay['"]"""),
        "wildcard gameplay filename matching is forbidden",
    ),
    (
        re.compile(r"""find\(\s*['"]\*gameplay"""),
        "wildcard gameplay filename matching is forbidden",
    ),
    (re.compile(r"\bio\.open\b"), "filesystem writes via io.open are forbidden"),
    (re.compile(r"\bio\.output\b"), "filesystem writes via io.output are forbidden"),
    (re.compile(r"\bio\.write\b"), "filesystem writes via io.write are forbidden"),
    (re.compile(r"\bos\.execute\b"), "os.execute is forbidden"),
    (re.compile(r"\bos\.remove\b"), "os.remove is forbidden"),
    (re.compile(r"\bos\.rename\b"), "os.rename is forbidden"),
    (re.compile(r"\bexec_console_cmd\b"), "console commands that change settings are forbidden"),
    (re.compile(r"\bget_console\b"), "console access is forbidden"),
    (re.compile(r"user\.ltx"), "user.ltx writes are forbidden"),
    (re.compile(r"\bgetFS\b"), "filesystem API writes are forbidden"),
    (re.compile(r"\blfs\."), "filesystem API writes are forbidden"),
    (re.compile(r"ui_mcm|axr_options"), "MCM / options writes are forbidden"),
    (re.compile(r"\bset_game_factor\b"), "global gameplay setting writes are forbidden"),
    (re.compile(r"\bset_eco_factor\b"), "global economy setting writes are forbidden"),
    (re.compile(r"grok_actor_damage_balancer"), "GAMMA damage-balancer wrapping is forbidden"),
    (re.compile(r"ui_item\.build_desc_header\s*="), "global tooltip wrapping is forbidden"),
]

EXECUTABLE_SUFFIXES = {
    ".exe",
    ".dll",
    ".bat",
    ".cmd",
    ".com",
    ".msi",
    ".ps1",
    ".scr",
    ".sh",
    ".vbs",
}

ALLOWED_PACKAGE_ROOT_FILES = {"README.md"}


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def iter_gamedata_files() -> list[Path]:
    if not GAMEDATA.is_dir():
        return []
    return [path for path in GAMEDATA.rglob("*") if path.is_file()]


def check_required_files(errors: list[str]) -> None:
    for path in REQUIRED_FILES:
        if not path.exists():
            fail(errors, f"missing required file: {path.relative_to(ROOT)}")
    zip_path = ROOT / "RE_Sin_1.0.25_MO2.zip"
    if zip_path.exists():
        fail(
            errors,
            "RE_Sin_1.0.25_MO2.zip must be removed from the working tree "
            "(git history keeps the archive)",
        )


def check_no_base_overrides(errors: list[str]) -> None:
    for path in iter_gamedata_files():
        rel = path.relative_to(GAMEDATA).as_posix()
        name = path.name
        if name in FORBIDDEN_BASENAMES:
            fail(errors, f"base-file override is forbidden: gamedata/{rel}")
        if name in {"level.ai", "level.spawn"}:
            fail(errors, f"level override is forbidden: gamedata/{rel}")
        if "/levels/" in f"/{rel}/":
            fail(errors, f"level folder content is forbidden: gamedata/{rel}")


def check_prefix_filenames(errors: list[str]) -> None:
    for path in iter_gamedata_files():
        if path.name == ".gitkeep":
            continue
        rel = path.relative_to(GAMEDATA).as_posix()
        if PREFIX not in path.name:
            fail(
                errors,
                f"custom file must include '{PREFIX}' in its name: gamedata/{rel}",
            )


def parse_xml(path: Path, errors: list[str]) -> ET.Element | None:
    try:
        tree = ET.parse(path)
        return tree.getroot()
    except ET.ParseError as exc:
        fail(errors, f"XML is not well-formed: {path.relative_to(ROOT)} ({exc})")
        return None


def load_string_ids(path: Path, errors: list[str]) -> set[str]:
    root = parse_xml(path, errors)
    ids: set[str] = set()
    if root is None:
        return ids
    rel = path.relative_to(ROOT).as_posix()
    if root.tag != "string_table":
        fail(errors, f"{rel}: string table root must be <string_table>")
        return ids
    for node in root.findall("string"):
        string_id = node.get("id")
        if not string_id or not string_id.startswith(PREFIX):
            fail(errors, f"{rel}: string id must start with '{PREFIX}': {string_id}")
            continue
        if string_id in ids:
            fail(errors, f"{rel}: duplicate string id: {string_id}")
        ids.add(string_id)
        text_node = node.find("text")
        if text_node is None or text_node.text is None or not text_node.text.strip():
            fail(errors, f"{rel}: string '{string_id}' has empty text")
    if not ids:
        fail(errors, f"{rel}: string table has no entries")
    return ids


def collect_referenced_string_ids() -> set[str]:
    refs: set[str] = set()
    for path in iter_gamedata_files():
        if path.suffix.lower() not in {".xml", ".ltx", ".script"}:
            continue
        if path.name.startswith("st_"):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix.lower() == ".xml":
            for match in TEXT_TAG_RE.finditer(text):
                refs.add(match.group(1))
            for match in re.finditer(
                r"<(?:name|bio)>\s*([A-Za-z0-9_]+)\s*</(?:name|bio)>", text
            ):
                refs.add(match.group(1))
        if path.suffix.lower() == ".ltx":
            for raw in text.splitlines():
                line = strip_ltx_comment(raw).strip()
                field = LTX_STRING_FIELD_RE.match(line)
                if field:
                    refs.add(field.group(1))
        if path.suffix.lower() == ".script":
            for match in INFO_LITERAL_RE.finditer(text):
                value = match.group(1)
                if value.startswith("sin_campaign_"):
                    refs.add(value)
    return {item for item in refs if item.startswith(PREFIX) or item.startswith("sin_campaign_")}


def check_xml_files(errors: list[str]) -> tuple[set[str], set[str]]:
    xml_files = [
        path for path in iter_gamedata_files() if path.suffix.lower() == ".xml"
    ]
    if not xml_files:
        fail(errors, "no XML files found under gamedata/")
        return set(), set()

    eng_ids: set[str] = set()
    rus_ids: set[str] = set()

    for path in xml_files:
        root = parse_xml(path, errors)
        if root is None:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if path.name.startswith("st_"):
            ids = load_string_ids(path, errors)
            if "text/eng/" in rel.replace("\\", "/"):
                eng_ids = ids
            elif "text/rus/" in rel.replace("\\", "/"):
                rus_ids = ids
        if path.name.startswith("dialogs_"):
            if root.tag != "game_dialogs":
                fail(errors, f"{rel}: dialogs root must be <game_dialogs>")
            for dialog in root.findall("dialog"):
                dialog_id = dialog.get("id")
                if not dialog_id or not dialog_id.startswith(PREFIX):
                    fail(
                        errors,
                        f"{rel}: dialog id must start with '{PREFIX}': {dialog_id}",
                    )
        if path.name.startswith("info_"):
            if root.tag != "game_information_portions":
                fail(errors, f"{rel}: info root must be <game_information_portions>")
            for portion in root.findall("info_portion"):
                info_id = portion.get("id")
                if not info_id or not info_id.startswith(PREFIX):
                    fail(
                        errors,
                        f"{rel}: info portion must start with '{PREFIX}': {info_id}",
                    )
        if path.name.startswith("npc_profile_"):
            for character in root.findall("character"):
                char_id = character.get("id")
                if not char_id or not char_id.startswith(PREFIX):
                    fail(
                        errors,
                        f"{rel}: profile id must start with '{PREFIX}': {char_id}",
                    )
        if path.name.startswith("character_desc_"):
            for character in root.findall("specific_character"):
                char_id = character.get("id")
                if not char_id or not char_id.startswith(PREFIX):
                    fail(
                        errors,
                        f"{rel}: character id must start with '{PREFIX}': {char_id}",
                    )

    rus_path = GAMEDATA / "configs" / "text" / "rus" / "st_sin_campaign.xml"
    if rus_path.exists():
        rus_head = rus_path.read_bytes()[:80].decode("ascii", errors="replace").lower()
        if "windows-1251" not in rus_head:
            fail(errors, "RUS st_sin_campaign.xml must declare encoding windows-1251")

    if eng_ids and rus_ids:
        missing_rus = sorted(eng_ids - rus_ids)
        missing_eng = sorted(rus_ids - eng_ids)
        for string_id in missing_rus:
            fail(errors, f"RUS string table missing id present in ENG: {string_id}")
        for string_id in missing_eng:
            fail(errors, f"ENG string table missing id present in RUS: {string_id}")

        refs = collect_referenced_string_ids()
        # Info portions and task IDs are not string-table keys.
        non_strings = {
            "sin_campaign_started",
            "sin_campaign_monolith_revered",
            "sin_campaign_act1_beckoning",
            "sin_campaign_act1_beckoning_started",
            "sin_campaign_act1_beckoning_done",
            "sin_campaign_pda_beckoning_sent",
            "sin_campaign_chernobog_spawned",
            "sin_campaign_met_chernobog",
            "sin_campaign_shield_granted",
            "sin_campaign_act1_hospital",
            "sin_campaign_act1_hospital_started",
            "sin_campaign_act1_hospital_done",
            "sin_campaign_hub_spawned",
            "sin_campaign_met_stribog",
            "sin_campaign_met_dazhbog",
            "sin_campaign_met_lekobog",
            "sin_campaign_met_kormobog",
            "sin_campaign_act1_done",
            "sin_campaign_act2_briefing_unlocked",
            "sin_campaign_act2_briefing_heard",
            "sin_campaign_chernobog",
            "sin_campaign_stribog",
            "sin_campaign_dazhbog",
            "sin_campaign_lekobog",
            "sin_campaign_kormobog",
            "sin_campaign_chernobog_squad",
            "sin_campaign_stribog_squad",
            "sin_campaign_dazhbog_squad",
            "sin_campaign_lekobog_squad",
            "sin_campaign_kormobog_squad",
            "sin_campaign_service_done",
            "sin_campaign_shield_postponed",
            "sin_campaign_dazhbog_upgrade_tier_1",
            "sin_campaign_dazhbog_upgrade_tier_2",
            "sin_campaign_dazhbog_upgrade_tier_3",
            "sin_campaign_lekobog_drugkit_done",
            "sin_campaign_lekobog_about_done",
            "sin_campaign_chernobog_greet_open",
            "sin_campaign_chernobog_greet_ready",
            "sin_campaign_chernobog_greet_shield",
            "sin_campaign_chernobog_greet_service",
            "sin_campaign_chernobog_greet_done",
            "sin_campaign_chernobog_service",
            "sin_campaign_chernobog_gift",
            "sin_campaign_chernobog_not_ready",
            "sin_campaign_stribog_greet",
            "sin_campaign_stribog_intro",
            "sin_campaign_stribog_serve",
            "sin_campaign_stribog_radio",
            "sin_campaign_stribog_handin",
            "sin_campaign_stribog_strelok",
            "sin_campaign_stribog_monolith",
            "sin_campaign_stribog_farewell",
            "sin_campaign_dazhbog_greet",
            "sin_campaign_dazhbog_intro",
            "sin_campaign_dazhbog_generators",
            "sin_campaign_dazhbog_work",
            "sin_campaign_dazhbog_trade",
            "sin_campaign_dazhbog_repair",
            "sin_campaign_dazhbog_tutorial",
            "sin_campaign_dazhbog_repair_collect",
            "sin_campaign_dazhbog_pda",
            "sin_campaign_dazhbog_tools_basic",
            "sin_campaign_dazhbog_tools_advanced",
            "sin_campaign_dazhbog_tools_expert",
            "sin_campaign_dazhbog_farewell",
            "sin_campaign_lekobog_greet_first",
            "sin_campaign_lekobog_greet",
            "sin_campaign_lekobog_trade",
            "sin_campaign_lekobog_treat",
            "sin_campaign_lekobog_work",
            "sin_campaign_lekobog_handin",
            "sin_campaign_lekobog_about",
            "sin_campaign_lekobog_farewell",
            "sin_campaign_kormobog_greet_first",
            "sin_campaign_kormobog_greet",
            "sin_campaign_kormobog_trade",
            "sin_campaign_kormobog_info",
            "sin_campaign_kormobog_routes",
            "sin_campaign_kormobog_pda",
            "sin_campaign_kormobog_task",
            "sin_campaign_kormobog_handin",
            "sin_campaign_kormobog_cancel",
            "sin_campaign_kormobog_loan",
            "sin_campaign_kormobog_debt",
            "sin_campaign_kormobog_farewell",
            "sin_campaign_stribog_job",
            "sin_campaign_kormobog_job",
            "sin_campaign_dazhbog_tools",
            "sin_campaign_lekobog_drugkit",
            "sin_campaign_stribog_bounty",
            "sin_campaign_stribog_camp",
            "sin_campaign_stribog_docs",
            "sin_campaign_kormobog_artifact",
            "sin_campaign_kormobog_bounty",
            "sin_campaign_kormobog_lair",
            "sin_campaign_kormobog_trophy",
            "sin_campaign_kormobog_docs",
            "sin_campaign_kormobog_meat",
            "sin_campaign_kormobog_food",
            "sin_campaign_dazhbog_tools_1",
            "sin_campaign_dazhbog_tools_2",
            "sin_campaign_dazhbog_tools_3",
            "sin_campaign_task",
            "sin_campaign_job_title",
            "sin_campaign_job_descr",
            "sin_campaign_job_target",
            "sin_campaign_trade",
            "sin_campaign_tasks",
            "sin_campaign_monolith_charon_revered",
            "sin_campaign_monolith_rabbit_revered",
            "sin_campaign_monolith_eidolon_revered",
            "sin_campaign_monolith_taskgiver_revered",
            "sin_campaign_act1_delay",
            "sin_campaign_spawn_retry",
            "sin_campaign_redone_remove",
            "sin_campaign_beckoning_title",
            "sin_campaign_beckoning_descr",
            "sin_campaign_beckoning_target",
            "sin_campaign_beckoning_status",
            "sin_campaign_hospital_title",
            "sin_campaign_hospital_descr",
            "sin_campaign_hospital_target",
            "sin_campaign_hospital_status",
        }
        for string_id in sorted(refs):
            if string_id in non_strings or string_id.endswith("_"):
                continue
            if string_id not in eng_ids:
                fail(errors, f"ENG string table missing referenced id: {string_id}")
            if string_id not in rus_ids:
                fail(errors, f"RUS string table missing referenced id: {string_id}")

    return eng_ids, rus_ids


def strip_ltx_comment(line: str) -> str:
    in_quote = False
    for index, char in enumerate(line):
        if char == '"':
            in_quote = not in_quote
        elif char == ";" and not in_quote:
            return line[:index]
    return line


def check_ltx_file(path: Path, errors: list[str]) -> None:
    rel = path.relative_to(ROOT).as_posix()
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        fail(errors, f"{rel}: LTX file is not valid UTF-8")
        return

    current_section: str | None = None
    seen_sections: set[str] = set()

    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = strip_ltx_comment(raw).strip()
        if not line:
            continue
        if line.startswith("#include"):
            continue

        section_match = LTX_SECTION_RE.match(line)
        if section_match:
            marks, section = section_match.group(1), section_match.group(2).strip()
            current_section = section
            current_is_dltx_patch = marks.startswith("!") or marks.startswith("@")
            if current_is_dltx_patch:
                if section not in ALLOWED_DLTX_SECTIONS and not section.startswith(PREFIX):
                    fail(
                        errors,
                        f"{rel}:{lineno}: DLTX section '{section}' is not an allowed "
                        f"registration target and is not prefixed with '{PREFIX}'",
                    )
            elif PREFIX not in section and section not in ALLOWED_ENGINE_SECTIONS:
                fail(
                    errors,
                    f"{rel}:{lineno}: section '[{section}]' must include '{PREFIX}'",
                )
            if section in seen_sections and not current_is_dltx_patch:
                fail(errors, f"{rel}:{lineno}: duplicate LTX section '[{section}]'")
            seen_sections.add(section)
            continue

        if current_section is None:
            fail(errors, f"{rel}:{lineno}: LTX content appears before any section: {line}")
            continue

        if LTX_ASSIGN_RE.match(line) or LTX_BARE_RE.match(line):
            continue

        fail(errors, f"{rel}:{lineno}: unrecognized LTX line: {line}")


def check_ltx_files(errors: list[str]) -> None:
    ltx_files = [
        path for path in iter_gamedata_files() if path.suffix.lower() == ".ltx"
    ]
    if not ltx_files:
        fail(errors, "no LTX files found under gamedata/")
        return
    for path in ltx_files:
        check_ltx_file(path, errors)

    mod_system = GAMEDATA / "configs" / "mod_system_sin_campaign.ltx"
    if mod_system.exists():
        text = mod_system.read_text(encoding="utf-8")
        if "dialogs_sin_campaign" not in text:
            fail(errors, "mod_system_sin_campaign.ltx must register dialogs_sin_campaign")
        if "![dialogs]" not in text:
            fail(errors, "mod_system_sin_campaign.ltx must register dialogs via DLTX ![dialogs]")
        if "![profiles]" not in text:
            fail(errors, "mod_system_sin_campaign.ltx must register profiles via DLTX ![profiles]")
        if "info_sin_campaign" not in text:
            fail(errors, "mod_system_sin_campaign.ltx must register info_sin_campaign")
        if "[af_sin_campaign_shield]" in text:
            fail(errors, "mod_system_sin_campaign.ltx must not define the shield item; use items_sin_campaign.ltx")
        for npc_section in (
            "sin_campaign_chernobog",
            "sin_campaign_stribog",
            "sin_campaign_dazhbog",
            "sin_campaign_lekobog",
            "sin_campaign_kormobog",
        ):
            if f"[{npc_section}]:stalker" not in text:
                fail(
                    errors,
                    f"mod_system_sin_campaign.ltx must define [{npc_section}]:stalker so the section reaches system.ltx",
                )
        if re.search(r"(?m)^\s*custom_data\s*=", text):
            fail(errors, "mod_system_sin_campaign.ltx must not set custom_data on squad NPCs")

    items = GAMEDATA / "configs" / "items" / "items" / "items_sin_campaign.ltx"
    if items.exists():
        text = items.read_text(encoding="utf-8")
        if "[af_sin_campaign_shield]" not in text:
            fail(errors, "items_sin_campaign.ltx must define [af_sin_campaign_shield]")
        if "quest_item" not in text or "can_trade" not in text:
            fail(errors, "items_sin_campaign.ltx shield must be a non-tradable quest item")
        if "use_condition" not in text:
            fail(errors, "items_sin_campaign.ltx shield must show charge through item condition")

    tasks = GAMEDATA / "configs" / "misc" / "task" / "tm_sin_campaign.ltx"
    if tasks.exists():
        text = tasks.read_text(encoding="utf-8")
        if "[sin_campaign_act1_beckoning]" not in text:
            fail(errors, "tm_sin_campaign.ltx must define sin_campaign_act1_beckoning")
        if "[sin_campaign_act1_hospital]" not in text:
            fail(errors, "tm_sin_campaign.ltx must define sin_campaign_act1_hospital")
        if "storyline" not in text:
            fail(errors, "tm_sin_campaign.ltx tasks must set storyline")

    ignored_spawn = GAMEDATA / "configs" / "creatures" / "mod_spawn_sections_sin_campaign.ltx"
    if ignored_spawn.exists():
        fail(
            errors,
            "mod_spawn_sections_sin_campaign.ltx is ignored because spawn_sections.ltx is #included; "
            "define NPC sections in mod_system_sin_campaign.ltx",
        )
    ignored_story_ids = GAMEDATA / "configs" / "mod_game_story_ids_sin_campaign.ltx"
    if ignored_story_ids.exists():
        fail(
            errors,
            "mod_game_story_ids_sin_campaign.ltx is ignored because game_story_ids.ltx is #included; "
            "story_objects reads story_id from ini_sys",
        )

    hospital_jobs = (
        GAMEDATA / "configs" / "scripts" / "katacomb_hospital" / "smart"
        / "mod_katacomb_smart_terrain_sin_campaign.ltx"
    )
    if hospital_jobs.exists():
        text = hospital_jobs.read_text(encoding="utf-8")
        if "![exclusive]" not in text:
            fail(errors, "Hospital smart DLTX patch must add jobs through ![exclusive]")
        for name in (
            "sin_campaign_stribog",
            "sin_campaign_dazhbog",
            "sin_campaign_lekobog",
            "sin_campaign_kormobog",
        ):
            if f"{name} " not in text and f"{name}=" not in text:
                fail(errors, f"Hospital smart DLTX patch must register exclusive job {name}")

    generators_jobs = (
        GAMEDATA / "configs" / "scripts" / "generators" / "smart"
        / "mod_gen_undeground_smart_mlr_giant_sin_campaign.ltx"
    )
    if generators_jobs.exists():
        text = generators_jobs.read_text(encoding="utf-8")
        if "@[exclusive]" not in text or "sin_campaign_chernobog" not in text:
            fail(errors, "Generators smart DLTX patch must register exclusive job sin_campaign_chernobog with @[exclusive]")

    old_lab_patch = (
        GAMEDATA / "configs" / "scripts" / "generators" / "smart"
        / "mod_gen_smart_terrain_lab_entrance_sin_campaign.ltx"
    )
    if old_lab_patch.exists():
        fail(errors, "lab-entrance Chernobog DLTX patch must be removed")

    squads = GAMEDATA / "configs" / "misc" / "squad_descr" / "squad_descr_sin_campaign.ltx"
    if squads.exists():
        text = squads.read_text(encoding="utf-8")
        if "gen_undeground_smart_mlr_giant" not in text:
            fail(errors, "Chernobog squad must target gen_undeground_smart_mlr_giant")
        if "gen_smart_terrain_lab_entrance" in text:
            fail(errors, "Chernobog squad must not target the lab-entrance smart")

    for logic_name in (
        "sin_campaign_chernobog",
        "sin_campaign_stribog",
        "sin_campaign_dazhbog",
        "sin_campaign_lekobog",
        "sin_campaign_kormobog",
    ):
        logic_path = GAMEDATA / "configs" / "scripts" / "sin_campaign" / f"{logic_name}.ltx"
        if not logic_path.exists():
            continue
        text = logic_path.read_text(encoding="utf-8")
        if f"[logic@{logic_name}]" not in text:
            fail(errors, f"{logic_name}.ltx must use [logic@{logic_name}] for the exclusive job")
        if f"check_npc_name({logic_name})" not in text:
            fail(errors, f"{logic_name}.ltx must gate the exclusive job with check_npc_name")
        if "prior" not in text:
            fail(errors, f"{logic_name}.ltx must set exclusive job prior")

    trade = GAMEDATA / "configs" / "items" / "trade" / "trade_sin_campaign_trade_generic_barman.ltx"
    if trade.exists():
        text = trade.read_text(encoding="utf-8")
        if "[trade_generic_buy]:barman" not in text or "[trade_generic_sell]:barman" not in text:
            fail(errors, "trade_sin_campaign_trade_generic_barman.ltx must inherit the vanilla :barman preset")


def find_luac() -> str | None:
    for name in ("luac", "luac5.1", "luac5.2", "luac5.3"):
        path = shutil.which(name)
        if path:
            return path
    return None


def basic_lua_check(path: Path, text: str, errors: list[str]) -> None:
    rel = path.relative_to(ROOT).as_posix()
    pairs = {"(": ")", "[": "]", "{": "}"}
    stack: list[str] = []
    i = 0
    in_string: str | None = None
    while i < len(text):
        char = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if in_string:
            if char == "\\" and in_string != "]]":
                i += 2
                continue
            if in_string == "]]" and text.startswith("]]", i):
                in_string = None
                i += 2
                continue
            if char == in_string:
                in_string = None
            i += 1
            continue
        if char == "-" and nxt == "-":
            if text.startswith("--[[", i):
                end = text.find("]]", i + 4)
                i = len(text) if end < 0 else end + 2
                continue
            newline = text.find("\n", i)
            i = len(text) if newline < 0 else newline + 1
            continue
        if char in {'"', "'"}:
            in_string = char
            i += 1
            continue
        if text.startswith("[[", i):
            in_string = "]]"
            i += 2
            continue
        if char in pairs:
            stack.append(pairs[char])
        elif char in pairs.values():
            if not stack or stack[-1] != char:
                fail(errors, f"{rel}: unbalanced Lua delimiter '{char}'")
                return
            stack.pop()
        i += 1
    if in_string:
        fail(errors, f"{rel}: unterminated Lua string")
    if stack:
        fail(errors, f"{rel}: unbalanced Lua delimiters")


def check_lua_structure(path: Path, text: str, errors: list[str]) -> None:
    rel = path.relative_to(ROOT).as_posix()
    # Lua 5.1 structural checks that luac -p does not always emphasize.
    if re.search(r"\bgoto\b", text):
        fail(errors, f"{rel}: Lua 5.1 does not support goto")
    if re.search(r"::[A-Za-z_][A-Za-z0-9_]*::", text):
        fail(errors, f"{rel}: Lua 5.1 does not support labels")
    opens = len(re.findall(r"\bfunction\b", text))
    ends = len(re.findall(r"\bend\b", text))
    if opens > ends:
        fail(errors, f"{rel}: more 'function' keywords than 'end' keywords")


def check_lua_files(errors: list[str]) -> None:
    scripts = [
        path for path in iter_gamedata_files() if path.suffix.lower() == ".script"
    ]
    if not scripts:
        fail(errors, "no .script files found under gamedata/scripts/")
        return

    luac = find_luac()
    for path in scripts:
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        if luac:
            result = subprocess.run(
                [luac, "-p", str(path)],
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                detail = (result.stderr or result.stdout).strip()
                fail(errors, f"{rel}: Lua syntax error ({detail})")
        basic_lua_check(path, text, errors)
        check_lua_structure(path, text, errors)

        for pattern, message in FORBIDDEN_SCRIPT_PATTERNS:
            if pattern.search(text):
                fail(errors, f"{rel}: {message}")

        for match in SAVE_KEY_RE.finditer(text):
            key = match.group(1)
            if not key.startswith(PREFIX):
                fail(errors, f"{rel}: save key must start with '{PREFIX}': {key}")

        for match in INFO_CALL_RE.finditer(text):
            info_id = match.group(1)
            if info_id in {"actor_greh", "drx_sl_quest_item_task_1_started"}:
                continue
            if not info_id.startswith(PREFIX):
                fail(
                    errors,
                    f"{rel}: info portion must start with '{PREFIX}': {info_id}",
                )

        if "RegisterScriptCallback" in text and "actor_is_sin" not in text:
            if path.name != "modxml_sin_campaign.script":
                fail(
                    errors,
                    f"{rel}: scripts that register callbacks must gate on actor_is_sin",
                )

        if path.name != "modxml_sin_campaign.script" and "on_game_start" in text:
            if "actor_is_sin" not in text and path.name != "sin_campaign_dialogue.script":
                fail(errors, f"{rel}: campaign scripts must gate on actor_is_sin")

    dxml = GAMEDATA / "scripts" / "modxml_sin_campaign.script"
    if dxml.exists():
        text = dxml.read_text(encoding="utf-8")
        if "on_specific_character_dialog_list" not in text:
            fail(errors, "modxml_sin_campaign.script must use per-profile dialog list callbacks")
        if "function on_xml_read" not in text or "note_mechanic_dialog" not in text:
            fail(errors, "modxml_sin_campaign.script must inspect installed mechanic dialogs without rewriting them")
        if "RegisterScriptCallback(\"on_xml_read\"" not in text:
            fail(errors, "modxml_sin_campaign.script must register the DXML on_xml_read callback")
        if "sin_campaign_chernobog_greet" in text:
            fail(errors, "modxml_sin_campaign.script must not attach greeting dialogs as actor topics")
        if "function on_game_start" not in text:
            fail(errors, "modxml_sin_campaign.script must register dialog callbacks from on_game_start")
        if re.search(r"gameplay\s*\*", text) or "*gameplay*" in text:
            fail(errors, "modxml_sin_campaign.script must not use wildcard gameplay hooks")
        if "dialog_list:add" not in text and "dialog_list.add" not in text:
            fail(errors, "modxml_sin_campaign.script must add dialogs through the DXML dialog_list API")
        for vanilla_profile in (
            "kat_greh_sabaoth",
            "gen_greh_sabaoth",
            "sar_greh_sabaoth",
            "red_greh_trader",
            "red_greh_tech",
        ):
            if vanilla_profile in text:
                fail(
                    errors,
                    f"modxml_sin_campaign.script must not attach Act 1 dialogs to {vanilla_profile}",
                )
        if "lider_monolith_haron" not in text:
            fail(errors, "modxml_sin_campaign.script must keep the Monolith reverent dialog hooks")
        callback = re.search(
            r"local function on_specific_character_dialog_list\(profile, dialog_list\)(.*?)\nend",
            text,
            re.S,
        )
        if callback and "actor_is_sin" in callback.group(1):
            fail(
                errors,
                "modxml_sin_campaign.script must not gate dialog-list attachment on actor_is_sin; "
                "PreloadAll runs before db.actor exists",
            )

    story = GAMEDATA / "scripts" / "sin_campaign_story.script"
    if story.exists():
        text = story.read_text(encoding="utf-8")
        if "mdata" not in text and "SAVE_KEY" not in text:
            fail(errors, "sin_campaign_story.script must persist namespaced save state")
        if "give_task" not in text:
            fail(errors, "sin_campaign_story.script must guard story task grants")
        if "sin_campaign_monolith_revered" not in text:
            fail(errors, "sin_campaign_story.script must grant sin_campaign_monolith_revered")
        if "monolith_call_1" not in text:
            fail(errors, "sin_campaign_story.script must use the vanilla Wish Granter sound path")
        if "dynamic_news_helper" not in text or "news_manager" not in text:
            fail(errors, "sin_campaign_story.script must send a PDA tip with a news_manager fallback")
        if "game.translate_string" not in text:
            fail(errors, "sin_campaign_story.script must translate the PDA header before send_tip")
        if "get_story_object_id" not in text and "get_story_se_object" not in text:
            fail(errors, "sin_campaign_story.script must resolve offline story objects for quest targets")
        if "is_stalker" not in text or "is_trader" not in text:
            fail(errors, "sin_campaign_story.script must call profile_name only on stalkers or traders")
        if re.search(r"npc\.profile_name", text) and "profile_of_online_npc" not in text:
            fail(errors, "sin_campaign_story.script must not call profile_name on every db.storage object")
        if "FALLBACK_SCAN_MS" not in text or "last_fallback_scan" not in text:
            fail(errors, "sin_campaign_story.script must throttle uncached db.storage fallback scans")
        if "red_greh_trader" in text or "red_greh_tech" in text:
            fail(errors, "sin_campaign_story.script must not fall back to vanilla or Re:Done Stribog/Dazhbog")

    hub = GAMEDATA / "scripts" / "sin_campaign_hub.script"
    if hub.exists():
        text = hub.read_text(encoding="utf-8")
        if "scripted_target" not in text:
            fail(errors, "sin_campaign_hub.script must pin squads with scripted_target")
        if "actor_on_update" in text:
            fail(errors, "sin_campaign_hub.script must not run hub work on actor_on_update")
        if "gen_undeground_smart_mlr_giant" not in text:
            fail(errors, "sin_campaign_hub.script must spawn Chernobog at gen_undeground_smart_mlr_giant")
        if "section_exist" not in text:
            fail(errors, "sin_campaign_hub.script must check ini_sys:section_exist before creating a squad")
        if "SPAWN_RETRY_LIMIT" not in text:
            fail(errors, "sin_campaign_hub.script must cap spawn retries")
        if "squad_on_first_update" not in text or "CreateTimeEvent" not in text:
            fail(errors, "sin_campaign_hub.script must defer Re:Done squad removal through CreateTimeEvent")
        for squad_section in (
            "gen_undeground_sabaoth_squad",
            "kat_greh_trader_squad",
            "kat_greh_tech_squad",
        ):
            if squad_section not in text:
                fail(errors, f"sin_campaign_hub.script must remove overlapping Re:Done squad {squad_section}")
        if "remove_squad" not in text:
            fail(errors, "sin_campaign_hub.script must recover empty campaign squads with remove_squad")

    generators = GAMEDATA / "scripts" / "sin_campaign_generators.script"
    if generators.exists():
        text = generators.read_text(encoding="utf-8")
        if "on_try_respawn" not in text or "flags.disabled" not in text:
            fail(errors, "sin_campaign_generators.script must disable Sin-only lair respawns through on_try_respawn")
        if "remove_squad" not in text:
            fail(errors, "sin_campaign_generators.script must remove existing underground monster squads")
        if "zone_field_psychic_strong_mlr1" not in text or "set_enable" not in text:
            fail(errors, "sin_campaign_generators.script must disable the four named Generators psy fields")
        if re.search(r"spawn_num\s*=", text):
            fail(errors, "sin_campaign_generators.script must not override spawn_num")
        if "actor_on_before_hit" not in text or "hit.strike" not in text:
            fail(errors, "sin_campaign_generators.script must cancel substation shaft fall damage")
        if "clmbl#" in text:
            fail(errors, "sin_campaign_generators.script must not key the shaft guard off climable names")
        if "ph_crash_speed" in text or "actor.ltx" in text:
            fail(errors, "sin_campaign_generators.script must not change global fall-damage settings")

    shield = GAMEDATA / "scripts" / "sin_campaign_shield.script"
    if shield.exists():
        text = shield.read_text(encoding="utf-8")
        if "actor_on_before_hit" not in text:
            fail(errors, "sin_campaign_shield.script must intercept damage with actor_on_before_hit")
        if "af_sin_campaign_shield" not in text:
            fail(errors, "sin_campaign_shield.script must target af_sin_campaign_shield")
        if "get_game_factor" not in text:
            fail(errors, "sin_campaign_shield.script must read difficulty through game_difficulties.get_game_factor")
        if "0.70" not in text and "0.7" not in text:
            fail(errors, "sin_campaign_shield.script must absorb about 70% of bullet damage")
        if "placeholder_hit_visual" not in text or "placeholder_break_visual" not in text:
            fail(errors, "sin_campaign_shield.script must keep hit and break visuals behind placeholder hooks")
        if "particles_object" in text:
            fail(errors, "sin_campaign_shield.script must not ship the old shield particles in v0.1")
        if "hit.wound" in text:
            fail(errors, "sin_campaign_shield.script must block bullets with hit.fire_wound only")
        if "hit.fire_wound" not in text:
            fail(errors, "sin_campaign_shield.script must intercept hit.fire_wound")
        if "shield.charge = 0" not in text or "shield.broken = true" not in text:
            fail(errors, "sin_campaign_shield.script must grant the Cicatrix uncharged and broken")
        if "on_belt()" not in text:
            fail(errors, "sin_campaign_shield.script must recharge only while the shield is on the belt")


def vanilla_gamedata_roots() -> list[Path]:
    roots: list[Path] = []
    env_root = Path("/tmp/anomaly-ref/gamedata")
    if env_root.is_dir():
        roots.append(env_root)
    return roots


INCLUDE_RE = re.compile(r'^\s*#include\s+"([^"]+)"', re.I | re.M)
INI_FILE_RE = re.compile(r"""ini_file\(\s*["']([^"']+)["']""")
KNOWN_INCLUDED_ONLY = {
    "spawn_sections.ltx",
    "game_story_ids.ltx",
    "game_spawn_story_ids.ltx",
    "stalkers.ltx",
    "monsters.ltx",
    "squad_descr.ltx",
    "item_base.ltx",
}


def normalize_config_rel(path_text: str) -> str:
    cleaned = path_text.replace("\\", "/").lstrip("/")
    if cleaned.lower().startswith("configs/"):
        return cleaned
    return "configs/" + cleaned


def expand_include(base_file: Path, include_name: str) -> list[Path]:
    include_rel = include_name.replace("\\", "/")
    target = (base_file.parent / include_rel).resolve()
    if "*" not in include_rel:
        return [target] if target.is_file() else []
    pattern = Path(include_rel).name
    folder = target.parent
    if not folder.is_dir():
        return []
    return sorted(folder.glob(pattern))


def collect_included_files(start: Path, seen: set[Path] | None = None) -> set[Path]:
    seen = seen if seen is not None else set()
    if not start.is_file() or start in seen:
        return seen
    seen.add(start)
    try:
        text = start.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return seen
    for match in INCLUDE_RE.finditer(text):
        for child in expand_include(start, match.group(1)):
            collect_included_files(child, seen)
    return seen


def vanilla_root_config_rels(vanilla_root: Path) -> set[str]:
    roots = {"configs/system.ltx", "configs/game.ltx"}
    scripts_dir = vanilla_root / "scripts"
    if scripts_dir.is_dir():
        for script in scripts_dir.glob("*.script"):
            text = script.read_text(encoding="utf-8", errors="replace")
            for match in INI_FILE_RE.finditer(text):
                roots.add(normalize_config_rel(match.group(1)).lower())
    # Smart terrain and NPC logic files are loaded directly with ini_file.
    scripts_cfg = vanilla_root / "configs" / "scripts"
    if scripts_cfg.is_dir():
        for ltx in scripts_cfg.rglob("*.ltx"):
            roots.add(ltx.relative_to(vanilla_root).as_posix().lower())
    return roots


def vanilla_included_only_rels(vanilla_root: Path) -> set[str]:
    roots = vanilla_root_config_rels(vanilla_root)
    included: set[str] = set()
    for root_rel in ("configs/system.ltx", "configs/game.ltx"):
        start = vanilla_root / root_rel
        for path in collect_included_files(start):
            rel = path.relative_to(vanilla_root).as_posix().lower()
            if rel not in roots:
                included.add(rel)
    return included


def resolve_dltx_target(path: Path) -> Path | None:
    name = path.name
    if not name.lower().startswith("mod_") or path.suffix.lower() != ".ltx":
        return None
    stem = name[4:-4]
    suffix = "_" + PREFIX
    if stem.endswith(suffix):
        target_name = stem[: -len(suffix)] + ".ltx"
        return path.parent / target_name
    parts = stem.split("_")
    for index in range(len(parts) - 1, 0, -1):
        candidate = path.parent / ("_".join(parts[:index]) + ".ltx")
        if candidate.exists():
            return candidate
        for vanilla_root in vanilla_gamedata_roots():
            vanilla_candidate = vanilla_root / candidate.relative_to(GAMEDATA)
            if vanilla_candidate.is_file():
                return candidate
    return None


def check_dltx_root_targets(errors: list[str]) -> None:
    """DLTX mod_*.ltx patches apply only to files loaded as root configs."""
    vanilla_roots = vanilla_gamedata_roots()
    included_only: set[str] = set()
    root_rels: set[str] = set()
    for vanilla_root in vanilla_roots:
        included_only |= vanilla_included_only_rels(vanilla_root)
        root_rels |= vanilla_root_config_rels(vanilla_root)

    for path in iter_gamedata_files():
        if path.suffix.lower() != ".ltx" or not path.name.lower().startswith("mod_"):
            continue
        rel = path.relative_to(ROOT).as_posix()
        target = resolve_dltx_target(path)
        if target is None:
            fail(errors, f"{rel}: cannot resolve the DLTX root file this patch targets")
            continue
        target_name = target.name.lower()
        try:
            target_rel = target.relative_to(GAMEDATA).as_posix().lower()
        except ValueError:
            target_rel = target_name

        if target_name in KNOWN_INCLUDED_ONLY or target_rel in included_only:
            fail(
                errors,
                f"{rel}: DLTX patch targets #included file {target_rel}, which Anomaly never loads as a root config",
            )
            continue

        if vanilla_roots:
            vanilla_target = None
            for vanilla_root in vanilla_roots:
                candidate = vanilla_root / target.relative_to(GAMEDATA)
                if candidate.is_file():
                    vanilla_target = candidate
                    break
            if vanilla_target is None:
                fail(errors, f"{rel}: DLTX target {target_rel} is not a vanilla Anomaly 1.5.3 config")
                continue
            if target_rel not in root_rels and target_rel != "configs/misc/stalkers_upgrade_info.ltx":
                fail(
                    errors,
                    f"{rel}: DLTX patch must target a root config loaded directly "
                    f"(system.ltx or a smart/logic config), not {target_rel}",
                )
            continue

        under_scripts = "/configs/scripts/" in f"/{target_rel}"
        # inventory_upgrades loads misc/stalkers_upgrade_info.ltx directly.
        upgrade_info = target_rel == "configs/misc/stalkers_upgrade_info.ltx"
        if target_name not in {"system.ltx", "game.ltx"} and not under_scripts and not upgrade_info:
            fail(
                errors,
                f"{rel}: DLTX patch must target system.ltx or a directly loaded smart/logic config",
            )


def campaign_files_reaching_system() -> list[Path]:
    reaching: list[Path] = []
    configs = GAMEDATA / "configs"
    for path in iter_gamedata_files():
        if path.suffix.lower() != ".ltx":
            continue
        name = path.name.lower()
        if name.startswith("mod_system_") and name.endswith(".ltx"):
            reaching.append(path)
            for included in collect_included_files(path):
                if included != path and included.is_file():
                    reaching.append(included)
            continue
        # These wildcard includes are pulled into system.ltx.
        if name.startswith("squad_descr_") or name.startswith("items_"):
            reaching.append(path)
    return reaching


def defined_ltx_sections(path: Path) -> set[str]:
    sections: set[str] = set()
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return sections
    for raw in text.splitlines():
        line = strip_ltx_comment(raw).strip()
        match = LTX_SECTION_RE.match(line)
        if not match:
            continue
        marks, section = match.group(1), match.group(2).strip()
        if marks:
            continue
        sections.add(section)
    return sections


def check_squad_npc_sections(errors: list[str]) -> None:
    squads = GAMEDATA / "configs" / "misc" / "squad_descr" / "squad_descr_sin_campaign.ltx"
    if not squads.exists():
        return
    npc_sections: list[str] = []
    for raw in squads.read_text(encoding="utf-8").splitlines():
        line = strip_ltx_comment(raw).strip()
        if re.match(r"^npc\s*=", line):
            value = line.split("=", 1)[1].strip()
            for item in value.split(","):
                section = item.strip()
                if section:
                    npc_sections.append(section)
    if not npc_sections:
        fail(errors, "squad_descr_sin_campaign.ltx lists no npc sections")
        return

    defined_in: dict[str, list[Path]] = {}
    for path in iter_gamedata_files():
        if path.suffix.lower() != ".ltx":
            continue
        for section in defined_ltx_sections(path):
            defined_in.setdefault(section, []).append(path)

    reaching = {path.resolve() for path in campaign_files_reaching_system()}
    for section in npc_sections:
        homes = defined_in.get(section) or []
        if not homes:
            fail(errors, f"squad npc section [{section}] is not defined in any campaign LTX file")
            continue
        if not any(path.resolve() in reaching for path in homes):
            locations = ", ".join(path.relative_to(ROOT).as_posix() for path in homes)
            fail(
                errors,
                f"squad npc section [{section}] is defined in {locations}, which does not reach system.ltx",
            )


def check_install_containment(errors: list[str]) -> None:
    """Fail if the mod could alter a player's installation or package unsafe files."""
    for path in iter_gamedata_files():
        rel = path.relative_to(GAMEDATA).as_posix()
        suffix = path.suffix.lower()
        if suffix in EXECUTABLE_SUFFIXES:
            fail(errors, f"executable is forbidden in the package: gamedata/{rel}")
        if path.name.lower() in {"user.ltx", "fsgame.ltx"}:
            fail(errors, f"install/settings file is forbidden: gamedata/{rel}")
        if suffix == ".script":
            text = path.read_text(encoding="utf-8", errors="replace")
            for pattern, message in FORBIDDEN_SCRIPT_PATTERNS:
                if pattern.search(text):
                    fail(errors, f"gamedata/{rel}: {message}")

    vanilla_roots = vanilla_gamedata_roots()
    if vanilla_roots:
        for path in iter_gamedata_files():
            rel = path.relative_to(GAMEDATA).as_posix()
            if path.name == ".gitkeep":
                continue
            for vanilla_root in vanilla_roots:
                if (vanilla_root / rel).is_file():
                    fail(
                        errors,
                        f"package path overwrites a base Anomaly file: gamedata/{rel}",
                    )


def check_package_members(members: list[str], errors: list[str]) -> None:
    for name in members:
        normalized = name.replace("\\", "/").lstrip("/")
        if not normalized or normalized.endswith("/"):
            continue
        suffix = Path(normalized).suffix.lower()
        if suffix in EXECUTABLE_SUFFIXES:
            fail(errors, f"package contains an executable: {normalized}")
            continue
        if normalized in ALLOWED_PACKAGE_ROOT_FILES:
            continue
        if not normalized.startswith("gamedata/"):
            fail(
                errors,
                f"package contains a file outside gamedata/ apart from README: {normalized}",
            )


SIMBOARD_SQUADS_PAIR_RE = re.compile(
    r"for\s+(\w+)\s*,\s*(\w+)\s+in\s+pairs\(\s*SIMBOARD\.squads\s*\)"
)


def check_runtime_shapes(errors: list[str]) -> None:
    """Catch SIMBOARD id->true maps being treated as squad objects."""
    for path in iter_gamedata_files():
        if path.suffix.lower() != ".script":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(ROOT).as_posix()
        for match in SIMBOARD_SQUADS_PAIR_RE.finditer(text):
            value_name = match.group(2)
            if value_name == "_":
                continue
            fail(
                errors,
                f"{rel}: SIMBOARD.squads maps id -> true; do not use the pairs value "
                f"'{value_name}' as a squad. Resolve with alife_object(squad_id).",
            )
        if re.search(r"section_name_of\(\s*squad\s*\)", text) and "SIMBOARD.squads" in text:
            fail(
                errors,
                f"{rel}: section_name_of must not receive a SIMBOARD.squads value",
            )
        if re.search(r"\bsquad\.story_id\b", text):
            fail(
                errors,
                f"{rel}: squad.story_id is not an Anomaly squad field; use get_object_story_id(squad.id)",
            )


LOCAL_DECL_RE = re.compile(
    r"^\s*local\s+(?:function\s+)?([A-Za-z_][A-Za-z0-9_]*)"
)
LOCAL_LIST_RE = re.compile(r"^\s*local\s+([A-Za-z_][A-Za-z0-9_,\s]*?)(?:\s*=|$)")


def check_forward_locals(errors: list[str]) -> None:
    """Flag a local that is referenced before its declaration in the same script."""
    for path in iter_gamedata_files():
        if path.suffix.lower() != ".script":
            continue
        rel = path.relative_to(ROOT).as_posix()
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        declared_at: dict[str, int] = {}
        for index, raw in enumerate(lines, start=1):
            if raw[:1] in {" ", "\t"}:
                continue
            line = raw.split("--", 1)[0]
            match = LOCAL_DECL_RE.match(line)
            if match and match.group(1) not in declared_at:
                declared_at[match.group(1)] = index
            list_match = LOCAL_LIST_RE.match(line)
            if list_match and not line.lstrip().startswith("local function"):
                for name in list_match.group(1).split(","):
                    name = name.strip()
                    if name and name not in declared_at:
                        declared_at[name] = index
        for name, decl_line in declared_at.items():
            pattern = re.compile(rf"\b{name}\b")
            for index, raw in enumerate(lines, start=1):
                if index >= decl_line:
                    break
                line = raw.split("--", 1)[0]
                if re.search(rf"\bfunction\b.*\b{name}\b", line) or re.search(rf"\bfor\b.*\b{name}\b", line):
                    continue
                if re.search(rf"\blocal\b.*\b{name}\b", line):
                    continue
                if pattern.search(line):
                    fail(
                        errors,
                        f"{rel}:{index}: local '{name}' is used before its declaration on line {decl_line}",
                    )
                    break


def run_runtime_harness(errors: list[str]) -> None:
    harness = TOOLS / "test_runtime_harness.lua"
    if not harness.is_file():
        fail(errors, "missing tools/test_runtime_harness.lua")
        return
    lua = shutil.which("lua5.1") or shutil.which("lua")
    if not lua:
        fail(errors, "lua5.1 is required to run the runtime shape harness")
        return
    result = subprocess.run(
        [lua, str(harness)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = (result.stdout + result.stderr).strip() or "harness failed"
        fail(errors, f"runtime harness failed: {detail}")

    hub = TOOLS / "test_hub_services.lua"
    if not hub.is_file():
        fail(errors, "missing tools/test_hub_services.lua")
        return
    hub_result = subprocess.run(
        [lua, str(hub)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if hub_result.returncode != 0:
        detail = (hub_result.stdout + hub_result.stderr).strip() or "hub harness failed"
        fail(errors, f"hub service harness failed: {detail}")


def check_dxml_and_containment(errors: list[str]) -> None:
    for path in iter_gamedata_files():
        if path.suffix.lower() not in {".script", ".ltx", ".xml"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(ROOT).as_posix()
        if "*gameplay*" in text:
            fail(errors, f"{rel}: wildcard *gameplay* hooks are forbidden")
        if re.search(r"sim:release", text):
            fail(errors, f"{rel}: sim:release is forbidden")
        if re.search(r"\bdestroy_object\b", text):
            fail(errors, f"{rel}: destroy_object is forbidden")
        if "level.ai" in text or "level.spawn" in text:
            fail(errors, f"{rel}: level.ai / level.spawn references are forbidden")

    story = GAMEDATA / "scripts" / "sin_campaign_story.script"
    if story.exists():
        text = story.read_text(encoding="utf-8")
        update_fn = re.search(
            r"local function on_actor_update\(\)(.*?)(?:\nlocal function |\nfunction )",
            text,
            re.S,
        )
        if update_fn:
            body = update_fn.group(1)
            for banned in ("set_npc_position", "force_set_position", "set_actor_position"):
                if banned in body:
                    fail(errors, f"sin_campaign_story.script: {banned} in actor_on_update is forbidden")


KNOWN_REPLY_GROUPS = (
    frozenset({
        "sin_campaign_dialogue.stribog_job_available",
        "sin_campaign_dialogue.stribog_job_unavailable",
    }),
    frozenset({
        "sin_campaign_dialogue.dazhbog_offer_basic",
        "sin_campaign_dialogue.dazhbog_offer_advanced",
        "sin_campaign_dialogue.dazhbog_offer_expert",
        "sin_campaign_dialogue.dazhbog_no_work",
    }),
    frozenset({
        "sin_campaign_dialogue.repair_not_ready",
        "sin_campaign_dialogue.repair_ready",
    }),
    frozenset({
        "dialogs.is_actor_not_healthy",
        "dialogs.is_actor_healthy",
    }),
    frozenset({
        "sin_campaign_dialogue.kormobog_no_debt",
        "sin_campaign_dialogue.kormobog_has_debt",
    }),
    frozenset({
        "sin_campaign_dialogue.kormobog_job_available",
        "sin_campaign_dialogue.kormobog_job_unavailable",
    }),
    frozenset({
        "sin_campaign_dialogue.lekobog_job_available",
        "sin_campaign_dialogue.lekobog_job_unavailable",
    }),
    frozenset({
        "sin_campaign_dialogue.kormobog_can_lend",
        "sin_campaign_dialogue.kormobog_cannot_lend",
    }),
)


def start_dialog_ids() -> set[str]:
    path = GAMEDATA / "configs" / "gameplay" / "character_desc_sin_campaign.xml"
    if not path.exists():
        return set()
    text = path.read_text(encoding="utf-8")
    return set(re.findall(r"<start_dialog>([^<]+)</start_dialog>", text))


def check_npc_reply_sets(root: ET.Element, errors: list[str]) -> None:
    """NPC reply sets must not mix fallbacks, and known pairs must cover every state."""
    starts = start_dialog_ids()
    for dialog in root.findall("dialog"):
        dialog_id = dialog.get("id") or ""
        phrases = dialog.find("phrase_list")
        if phrases is None:
            continue
        by_id = {node.get("id"): node for node in phrases.findall("phrase")}
        # start_dialog phrase 0 is the NPC. actor_dialog phrase 0 is the actor.
        speaker = {"0": "npc" if dialog_id in starts else "actor"}
        queue = ["0"]
        seen = set()
        while queue:
            pid = queue.pop(0)
            if pid in seen or pid not in by_id:
                continue
            seen.add(pid)
            phrase = by_id[pid]
            nexts = [node.text for node in phrase.findall("next") if node.text]
            reply_speaker = "actor" if speaker.get(pid) == "npc" else "npc"
            if reply_speaker == "npc" and len(nexts) > 1:
                preds = []
                unconditional = []
                for nxt in nexts:
                    target = by_id.get(nxt)
                    if target is None:
                        continue
                    found = [node.text for node in target.findall("precondition") if node.text]
                    if not found:
                        unconditional.append(nxt)
                    else:
                        preds.extend(found)
                if unconditional and preds:
                    fail(
                        errors,
                        f"{dialog_id} phrase {pid}: NPC replies mix conditioned and unconditional phrases {', '.join(unconditional)}",
                    )
                pred_set = frozenset(preds)
                for group in KNOWN_REPLY_GROUPS:
                    if pred_set & group:
                        if pred_set != group or len(preds) != len(group) or unconditional:
                            fail(
                                errors,
                                f"{dialog_id} phrase {pid}: NPC replies are not a mutually exclusive exhaustive set for {', '.join(sorted(group))}",
                            )
                        break
                if not unconditional and not preds:
                    fail(errors, f"{dialog_id} phrase {pid}: NPC reply set has no valid reply")
            for nxt in nexts:
                speaker.setdefault(nxt, reply_speaker)
                queue.append(nxt)


def check_dialog_structure(errors: list[str]) -> None:
    path = GAMEDATA / "configs" / "gameplay" / "dialogs_sin_campaign.xml"
    if not path.exists():
        return
    root = parse_xml(path, errors)
    if root is None:
        return
    required = {
        "sin_campaign_chernobog_service",
        "sin_campaign_chernobog_gift",
        "sin_campaign_stribog_serve",
        "sin_campaign_dazhbog_work",
        "sin_campaign_dazhbog_trade",
        "sin_campaign_lekobog_treat",
        "sin_campaign_kormobog_trade",
        "sin_campaign_kormobog_loan",
        "sin_campaign_kormobog_routes",
    }
    found = set()
    for dialog in root.findall("dialog"):
        dialog_id = dialog.get("id") or ""
        found.add(dialog_id)
        phrases = dialog.find("phrase_list")
        if phrases is None:
            fail(errors, f"{dialog_id}: missing phrase_list")
            continue
        ids = set()
        phrase_nodes = phrases.findall("phrase")
        for phrase in phrase_nodes:
            pid = phrase.get("id")
            if pid:
                ids.add(pid)
            if phrase.find("text") is None and phrase.find("script_text") is None:
                fail(errors, f"{dialog_id} phrase {pid}: needs text or script_text")
        if "0" not in ids:
            fail(errors, f"{dialog_id}: missing phrase 0")
        for phrase in phrase_nodes:
            nexts = [node.text for node in phrase.findall("next") if node.text]
            for nxt in nexts:
                if nxt not in ids:
                    fail(errors, f"{dialog_id} phrase {phrase.get('id')}: next {nxt} does not exist")
    check_npc_reply_sets(root, errors)
    for dialog_id in sorted(required - found):
        fail(errors, f"dialogs_sin_campaign.xml missing {dialog_id}")

    # Job topics stay available after acceptance. The unavailable reply covers an active job.
    job_topics = {
        "sin_campaign_stribog_serve": "sin_campaign_dialogue.can_stribog_hub",
        "sin_campaign_kormobog_task": "sin_campaign_dialogue.can_kormobog_task",
        "sin_campaign_dazhbog_work": "sin_campaign_dialogue.can_dazhbog_hub",
        "sin_campaign_lekobog_work": "sin_campaign_dialogue.can_lekobog_work",
    }
    by_dialog = {dialog.get("id"): dialog for dialog in root.findall("dialog")}
    for dialog_id, precondition in job_topics.items():
        dialog = by_dialog.get(dialog_id)
        if dialog is None:
            continue
        found_pre = [node.text for node in dialog.findall("precondition")]
        if found_pre != [precondition]:
            fail(errors, f"{dialog_id} must stay available through {precondition}")
    dialogue = GAMEDATA / "scripts" / "sin_campaign_dialogue.script"
    if dialogue.exists():
        text = dialogue.read_text(encoding="utf-8")
        task_fn = re.search(r"function can_kormobog_task\b.*?^end", text, re.S | re.M)
        work_fn = re.search(r"function can_lekobog_work\b.*?^end", text, re.S | re.M)
        if task_fn and "job_active" in task_fn.group(0):
            fail(errors, "can_kormobog_task must not hide the work topic while a job is active")
        if work_fn and "lekobog_job_active" in work_fn.group(0):
            fail(errors, "can_lekobog_work must not hide the work topic while the drugkit job is active")

    chars = GAMEDATA / "configs" / "gameplay" / "character_desc_sin_campaign.xml"
    if chars.exists():
        text = chars.read_text(encoding="utf-8")
        if "<start_dialog>" not in text:
            fail(errors, "character_desc_sin_campaign.xml must use start_dialog greetings")
        if "dm_init_batender" in text or "dm_init_mechanic" in text:
            fail(errors, "hub characters must not attach shared debt-checking trade dialogs")
        if "actor_break_dialog" not in text:
            fail(errors, "hub characters must keep the normal leave option")


def check_task_and_trade_wiring(errors: list[str]) -> None:
    tasks = GAMEDATA / "configs" / "misc" / "task" / "tm_sin_campaign.ltx"
    if tasks.exists():
        text = tasks.read_text(encoding="utf-8")
        for task_id in (
            "sin_campaign_stribog_job",
            "sin_campaign_kormobog_job",
            "sin_campaign_dazhbog_tools",
            "sin_campaign_lekobog_drugkit",
        ):
            if f"[{task_id}]" not in text:
                fail(errors, f"tm_sin_campaign.ltx must define {task_id}")
    trade_script = GAMEDATA / "scripts" / "sin_campaign_trade.script"
    if trade_script.exists():
        text = trade_script.read_text(encoding="utf-8")
        for needle in (
            "trade_stalker_sidorovich.ltx",
            "trade_generic_mechanic.ltx",
            "trade_generic_barman.ltx",
            "trade_generic_medic.ltx",
            "create_ini_file",
            "actor_goodwill_ge(greh:",
        ):
            if needle not in text:
                fail(errors, f"sin_campaign_trade.script must reference {needle}")
        if "trade_sin_campaign_trade_generic_barman.ltx" not in (
            (GAMEDATA / "configs" / "scripts" / "sin_campaign" / "sin_campaign_kormobog.ltx").read_text(encoding="utf-8")
        ):
            fail(errors, "Kormobog logic must use the hub barman trade file")
    tasks_script = GAMEDATA / "scripts" / "sin_campaign_tasks.script"
    if tasks_script.exists():
        text = tasks_script.read_text(encoding="utf-8")
        for needle in (
            "simulation_task_63",
            "simulation_task_64",
            "simulation_task_46",
            "red_greh_tech_task_1",
            "bar_dolg_medic_task_1",
            "bar_visitors_barman_stalker_trader_task_1",
            "simulation_task_106",
        ):
            if needle not in text:
                fail(errors, f"sin_campaign_tasks.script must reference installed source {needle}")
    korm = GAMEDATA / "configs" / "items" / "trade" / "trade_sin_campaign_trade_generic_barman.ltx"
    if korm.exists() and "bread" in korm.read_text(encoding="utf-8"):
        fail(errors, "Kormobog trade stub must not ship a fixed food inventory")
    sid = GAMEDATA / "configs" / "items" / "trade" / "trade_sin_campaign_sidorovich.ltx"
    if sid.exists() and "wpn_" in sid.read_text(encoding="utf-8"):
        fail(errors, "Dazhbog trade stub must not ship a fixed weapon inventory")


def main() -> int:
    errors: list[str] = []
    check_required_files(errors)
    if not GAMEDATA.is_dir():
        fail(errors, "missing gamedata/ directory")
    else:
        check_no_base_overrides(errors)
        check_prefix_filenames(errors)
        check_xml_files(errors)
        check_ltx_files(errors)
        check_dltx_root_targets(errors)
        check_squad_npc_sections(errors)
        check_lua_files(errors)
        check_dxml_and_containment(errors)
        check_runtime_shapes(errors)
        check_forward_locals(errors)
        check_dialog_structure(errors)
        check_task_and_trade_wiring(errors)
        check_install_containment(errors)
        if not errors:
            run_runtime_harness(errors)

    if errors:
        print("Sin Campaign static check FAILED:")
        seen: set[str] = set()
        for item in errors:
            if item in seen:
                continue
            seen.add(item)
            print(f"  - {item}")
        return 1

    luac = find_luac()
    lua_mode = f"luac ({luac})" if luac else "basic delimiter checks"
    print("Sin Campaign static check passed.")
    print("  XML well-formedness: ok")
    print("  ENG/RUS string-ID sync: ok")
    print("  String-ID cross-reference: ok")
    print("  LTX structure: ok")
    print(f"  Lua 5.1 syntax: ok ({lua_mode})")
    print(f"  Prefix '{PREFIX}': ok")
    print("  Containment audit: ok")
    print("  Install-safety audit: ok")
    print("  Base-file overrides: none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
