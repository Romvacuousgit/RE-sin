# Sin Campaign Mod

v0.1 standalone Sin faction campaign for S.T.A.L.K.E.R. Anomaly.

**Target:** Anomaly 1.5.3 with Modded Exes (DLTX / DXML). GAMMA-compatible. No GAMMA, Re:Done, or Expanded & Fixed Maps dependency.

## Standalone target

The mod is fully standalone on Anomaly 1.5.3 + Modded Exes.

It does **not** require GAMMA, Re:Done, or Expanded & Fixed Maps. It is written so it can still sit in a GAMMA load order without shipping copies of those mods' files.

Install the packaged zip through Mod Organizer 2. The archive contains `gamedata/` at the root.

## Core lore (locked)

Sin (`greh` / `actor_greh`) are **not** brainwashed by the C-Consciousness. Monolith are.

Sin are the pre-Zone office workers and engineers who created the Zone and the C-Consciousness. They understand the Zone completely and genuinely want to spread it. Because of that, Monolith reveres Sin as part of the structure they worship.

## v0.1 scope

1. **Sin-only story start and save/load.** Every callback returns immediately unless the actor is Sin. Story state lives in `mdata.sin_campaign` plus `sin_campaign_*` info portions.
2. **Sin–Monolith reverence hook.** Playing as Sin grants `sin_campaign_monolith_revered`. Charon, Rabbit, Eidolon, and standard Monolith task givers receive extra reverent dialog branches. Vanilla quests and maps stay the same. Non-Sin dialog paths stay untouched.
3. **Act 1 — Mission 1: The Beckoning.** A new or existing Sin save that has not started Act 1 hears a Wish-Granter-style cue, writes a personal PDA note, and is sent to Chernobog under the Generators.
4. **Act 1 — Mission 2: Among Brothers.** The player meets Stribog, Dazhbog, Lekobog, and Kormobog at the Hospital hub. After all four meetings, Act 1 ends and Stribog unlocks a placeholder Act 2 briefing.
5. **Static checks, packaging, and docs.** ENG/RUS string tables stay in sync. `tools/check_skeleton.py` remains the static-check entry point.

Placeholder dialogue and journal strings are marked `<!-- PLACEHOLDER: Astra creative pass -->` so the writer can replace the text without touching IDs.

## Reference bank

RE:Sin 1.0.66 is kept strictly as a **read-only reference bank**. Do not copy its quest logic, file overrides, or identifiers into this tree.

The old archive `RE_Sin_1.0.25_MO2.zip` is preserved in git history on `main`. It is removed from this branch's working tree. Do not restore it into the live mod layout.

## Containment rules

- Every custom file, section, info portion, save key, and string ID uses the unique prefix `sin_campaign`.
- Never override or ship copies of base Anomaly files.
- DLTX appends campaign files. It does not replace `system.ltx`.
- DXML uses exact filename matching and per-profile dialog list callbacks. No global wildcard gameplay XML hooks.
- No `level.ai` or `level.spawn` overrides.
- No `sim:release`, `destroy_object`, or per-update NPC position locking.
- Script callbacks return early unless the actor is Sin (`greh` / `actor_greh`).

## Verified Anomaly 1.5.3 IDs

These IDs were checked against [Tosox/STALKER-Anomaly-gamedata tag v1.5.3](https://github.com/Tosox/STALKER-Anomaly-gamedata/tree/v1.5.3):

| Role | ID |
| --- | --- |
| Sin actor community | `greh` / `actor_greh` |
| Hospital level / smart | `l11_hospital` / `katacomb_smart_terrain` |
| Generators level / warlab | `l13_generators` / `l13u_warlab` |
| Chernobog meeting smart | `gen_smart_terrain_lab_entrance` on `l13_generators` |
| Underground warlab | `l13u_warlab` exists, but its door stays locked at a fresh start |
| Vanilla Chernobog profiles | `kat_greh_sabaoth`, `gen_greh_sabaoth`, `sar_greh_sabaoth` |
| Vanilla Stribog (Red Forest trader) | `red_greh_trader` |
| Vanilla Dazhbog (Red Forest mechanic) | `red_greh_tech` |
| Charon | `lider_monolith_haron` |
| Rabbit | `pri_monolith_monolith_trader_stalker` (ENG display name `Krolik`) |
| Red Forest Monolith trader | `monolith_bridge_trader_mlr` |
| Eidolon | `monolith_eidolon` |
| Cleric | `pri_monolith_monolith_mechanic_stalker` |
| Standard Monolith task givers | `sim_default_monolith_trader`, `sim_default_monolith_mechanic`, `sim_default_monolith_medic`, `sim_default_monolith_barman` |
| Wish Granter cue | `characters_voice\scenario\sarcofag\monolith_call_1` |

Campaign-owned profiles spawned once through A-Life:

- `sin_campaign_chernobog` at `gen_smart_terrain_lab_entrance`, posted at the vanilla Generators lab-entrance meeting point
- `sin_campaign_stribog`, `sin_campaign_dazhbog`, `sin_campaign_lekobog`, `sin_campaign_kormobog` at `katacomb_smart_terrain`, posted by `custom_data` logic

`l13u_warlab` is the underground laboratory beneath the Generators, but a fresh Sin start cannot open its codelock without story password progression or a level/script override. Campaign Chernobog therefore stays at the reachable Generators lab entrance. Act 1 always targets this campaign Chernobog, even if a vanilla Chernobog is online with a forced Mortal Sin `meet_dialog`.

Vanilla Hospital spawn files still describe Clear Sky / Monolith story NPCs. Lekobog and Kormobog do not exist as named vanilla Hospital NPCs, so v0.1 defines them as campaign profiles.

### IDs that still need in-game confirmation

- Story ID range `64110`–`64119` is reserved for campaign NPCs and squads. Confirm no other addon occupies that range.
- Campaign Chernobog always spawns, even if a vanilla Chernobog is online.
- Confirm the Hospital post coordinates are walkable on a stock 1.5.3 Hospital.
- Confirm `l13u_warlab` remains locked at a fresh Sin start.
- Vanilla Stribog / Dazhbog remain at Red Forest (`red_smart_terrain_3_2`). Meeting them there also counts for *Among Brothers*.
- Rabbit's English display name in vanilla 1.5.3 is `Krolik`.
- Confirm the Wish Granter `.ogg` resolves from `characters_voice\scenario\sarcofag\monolith_call_1` in the local install.
- Confirm Kormobog's food trade opens and Dazhbog/Lekobog do not offer mechanic or medic services yet.

## Hospital Slavic god NPC roster

Hospital hub: `l11_hospital` / `katacomb_smart_terrain`.

| NPC | Domain | Role |
| --- | --- | --- |
| **Stribog** | the dispersing god | Messenger / radio quest giver at the board |
| **Dazhbog** | the giving god | Mechanic; helped assemble the Generators |
| **Lekobog** | the healing god | Medic |
| **Kormobog** | the feeding god | Chef |

## Mod structure

```
gamedata/
  configs/
    mod_system_sin_campaign.ltx                 DLTX registration + Sin shield artifact
    mod_game_story_ids_sin_campaign.ltx         DLTX story IDs
    creatures/mod_spawn_sections_sin_campaign.ltx
    scripts/sin_campaign/*.ltx                  Hub and Chernobog post logic
    items/trade/trade_sin_campaign_kormobog.ltx
    misc/squad_descr/squad_descr_sin_campaign.ltx
    misc/task/tm_sin_campaign.ltx               Act 1 storyline tasks
    gameplay/dialogs_sin_campaign.xml
    gameplay/info_sin_campaign.xml
    gameplay/npc_profile_sin_campaign.xml
    gameplay/character_desc_sin_campaign.xml
    text/eng/st_sin_campaign.xml
    text/rus/st_sin_campaign.xml                 windows-1251
  scripts/
    sin_campaign_story.script
    sin_campaign_dialogue.script
    sin_campaign_hub.script
    modxml_sin_campaign.script
tools/
  check_skeleton.py
  package_mo2.py
```

## Install (MO2, disposable test profile)

1. Use a disposable Mod Organizer 2 profile on Anomaly 1.5.3 + Modded Exes.
2. Build the archive:

```bash
python3 tools/package_mo2.py
```

3. In MO2: **Install a new mod from archive** and select `dist/sin_campaign_v0.1_MO2.zip`.
4. Enable the mod. Confirm the virtual tree shows `gamedata/scripts/sin_campaign_story.script`.
5. Start a **new Sin game**, or load an existing Sin save that has not started Act 1.
6. Do not enable this build on a main save until the checklist below is done.

The `dist/` directory is gitignored.

## Static check

From the repository root:

```bash
python3 tools/check_skeleton.py
```

The script verifies Lua 5.1 syntax (`luac` when installed, plus Python structural checks), XML well-formedness, ENG/RUS string-ID sync and cross-references, LTX section sanity, `sin_campaign` prefixing, and the containment audit.

## v0.1 in-game verification checklist

Static checks and packaging are not a substitute for an in-game pass. Confirm the following on a disposable profile:

- [ ] A non-Sin start shows no campaign tasks, PDA note, hub NPCs, or Monolith dialog changes.
- [ ] A new Sin game waits briefly, plays the Wish Granter cue, and writes a **player** PDA note about a voice under the Generators. The PDA header is translated text, not a raw string key.
- [ ] *The Beckoning* appears as a storyline task and points at campaign Chernobog, including while he is offline.
- [ ] Talking to campaign Chernobog at the Generators lab entrance explains Sin lore, grants `af_sin_campaign_shield` once, completes *The Beckoning*, and starts *Among Brothers*.
- [ ] Hospital hub NPCs appear at their posts, survive local fighting, and stay talkable without teleport locking.
- [ ] Kormobog can sell food. Dazhbog and Lekobog do not open mechanic or medic services.
- [ ] Meeting Stribog, Dazhbog, Lekobog, and Kormobog updates the task text and completes Act 1.
- [ ] After Act 1, Stribog offers the placeholder Act 2 briefing.
- [ ] As Sin, Charon / Rabbit / Eidolon / Monolith task givers show the extra reverent dialog. As any other faction they do not.
- [ ] Save, quit, and reload mid-Act 1: tasks, info portions, shield, and met flags persist and do not duplicate.
- [ ] Existing Sin saves that already started Act 1 do not replay the opening cue.

## Version

v0.1 — Sin-only Act 1 opening, Monolith reverence hook, Hospital hub, static checks, and MO2 packaging.
