# Sin Campaign Mod

v0.1 standalone Sin faction campaign for S.T.A.L.K.E.R. Anomaly.

**Target:** Anomaly 1.5.3 with Modded Exes (DLTX / DXML). GAMMA-compatible. No GAMMA, Re:Done, or Expanded & Fixed Maps dependency.

## Standalone target

The mod is fully standalone on Anomaly 1.5.3 + Modded Exes.

It does **not** require GAMMA, Re:Done, or Expanded & Fixed Maps. It is written so it can still sit in a GAMMA load order without shipping copies of those mods' files.

Install the packaged zip through Mod Organizer 2. The archive contains `gamedata/` at the root.

## Requirements, load order, and conflicts

This build is meant to be packaged and shared. It should run on other players' Anomaly installs, not only one machine.

**Required**
- S.T.A.L.K.E.R. Anomaly 1.5.3
- Community Modded Exes with DLTX and DXML (themrdemonized / xray-monolith lineage), **2023.01.28 or newer**. That release added DLTX `@[section]` safe override, which this mod uses to create the underground Chernobog `[exclusive]` section when the vanilla lair has none.
- Mod Organizer 2, or an equivalent virtual `gamedata` overlay

**Not required**
- GAMMA, Re:Done, Expanded & Fixed Maps, ZTC, or any other addon

**Load order**
- Enable this mod after the base Anomaly `gamedata`.
- It only adds prefixed files and DLTX/DXML registrations. It does not replace vanilla files, so it can sit above or below most other additive addons.
- If another addon also appends the same `![dialogs]`, `![profiles]`, or `![info_portions]` lists, both appends should survive.

**Known conflicts and interactions**
- Any addon that ships a file with the same relative path as one of this mod's files will hide one of them in MO2. Keep this mod's filenames unique.
- `actor_on_before_hit` is shared. GAMMA Actor Damage Balancer and similar addons also scale `s_hit.power` on that callback. The shield still reduces bullet damage, but the final number depends on callback order. This mod does not wrap or replace those addons.
- Removing the mod from a save that already spawned campaign NPCs or granted `af_sin_campaign_shield` can leave that save referencing missing custom objects. Test on a throwaway save. Uninstalling the mod does not edit the game installation; leftover references live only in saves that used the mod.

## Hooks and uninstall safety

The mod does not write `user.ltx`, MCM, console settings, or any file outside its own package. It does not wrap native modules. Removing the MO2 mod removes its files. Nothing it does should keep the installation broken after uninstall.

Runtime hooks, all additive and gone when the mod is disabled:

| Hook | Purpose |
| --- | --- |
| DLTX `mod_system_sin_campaign.ltx` | Appends campaign dialog, profile, and info-portion files, and defines the five campaign NPC spawn sections in `system.ltx` |
| `items_sin_campaign.ltx`, `squad_descr_sin_campaign.ltx`, `tm_sin_campaign.ltx` | Auto-included new item, squad, and task files |
| `on_specific_character_dialog_list` | Adds campaign dialog IDs to listed profiles |
| `save_state` / `load_state` | Stores `mdata.sin_campaign` inside the save |
| `actor_on_first_update` / `actor_on_update` / `on_game_load` | Sin-only story start, spawn retry, shield recharge, psy-field reapply |
| `squad_on_first_update` | Sin-only deferred removal of the three Re:Done squads that occupy campaign posts |
| `on_try_respawn` | Sin-only disable of the three underground Generators lairs |
| `actor_on_before_hit` | Reduces bullet damage while the charged shield is on the belt. For Sin only, cancels fall damage inside the Abandoned Substation ladder shaft on `l13_generators` |
| `actor_on_before_death` | Sin-only survival guard if that shaft fall would otherwise kill the player |
| `ActorMenu_on_item_before_move` | Blocks trading or looting the quest shield |
| `task_functor` / `task_status_functor` keys | Adds campaign task functors without shipping vanilla task scripts |

## Core lore (locked)

Sin (`greh` / `actor_greh`) are **not** brainwashed by the C-Consciousness. Monolith are.

Sin are the pre-Zone office workers and engineers who created the Zone and the C-Consciousness. They understand the Zone completely and genuinely want to spread it. Because of that, Monolith reveres Sin as part of the structure they worship.

## v0.1 scope

1. **Sin-only story start and save/load.** Every callback returns immediately unless the actor is Sin. Story state lives in `mdata.sin_campaign` plus `sin_campaign_*` info portions.
2. **Sin–Monolith reverence hook.** Playing as Sin grants `sin_campaign_monolith_revered`. Charon, Rabbit, Eidolon, and standard Monolith task givers receive extra reverent dialog branches. Vanilla quests and maps stay the same. Non-Sin dialog paths stay untouched.
3. **Act 1 — The Beckoning.** After 3 seconds, a Sin character receives Chernobog's original news with icon `ui_inGame2_monolit_4`. The journal task uses the original title, text, and icon, and points at `gen_smart_terrain_lab_entrance_2`.
4. **Act 1 — Among Brothers.** After Chernobog gives the Cicatrix, Stribog and Dazhbog receive map markers until each is met. The task completes after those two meetings only. Lekobog and Kormobog keep their original service dialogs and are not part of the completion check.
5. **Cicatrix.** Chernobog grants `af_sin_campaign_shield` with the original name, description, empty starting charge, 70% bullet absorption, drain, and recharge tables. A full drain breaks the shield until it is fully charged again. The locked change from the original pack-only rule is that it recharges whenever the player owns it, including on the belt.
6. **Static checks, packaging, and docs.** ENG/RUS string tables stay in sync. `tools/check_skeleton.py` remains the static-check entry point.

Act 1 dialogue, quest text, and Cicatrix strings are Rom's original RE:Sin 1.0.66 wording. Credits: romthevacuous for the campaign text and quest design; ZTC for the original Cicatrix item, particles, and break sounds.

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
- No writes to `user.ltx`, MCM, console settings, or the filesystem.
- No wrapping or replacement of shared game scripts.

## Verified Anomaly 1.5.3 IDs

These IDs were checked against [Tosox/STALKER-Anomaly-gamedata tag v1.5.3](https://github.com/Tosox/STALKER-Anomaly-gamedata/tree/v1.5.3):

| Role | ID |
| --- | --- |
| Sin actor community | `greh` / `actor_greh` |
| Hospital level / smart | `l11_hospital` / `katacomb_smart_terrain` |
| Generators level / warlab | `l13_generators` / `l13u_warlab` |
| Chernobog meeting smart | `gen_undeground_smart_mlr_giant` on `l13_generators` |
| Underground lairs cleared for Sin | `gen_undeground_smart_mlr_giant`, `gen_undeground_smart_mlr_burers`, `gen_undeground_smart_mlr_controller` |
| Generators psy fields disabled for Sin | `zone_field_psychic_strong_mlr1`, `mlr2`, `mlr3`, `mlr4` |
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

- `sin_campaign_chernobog` at `gen_undeground_smart_mlr_giant`, posted in the underground chamber beneath the Generators
- `sin_campaign_stribog`, `sin_campaign_dazhbog`, `sin_campaign_lekobog`, `sin_campaign_kormobog` at `katacomb_smart_terrain`, posted by exclusive smart-terrain jobs

The labyrinth under the Abandoned Substation ends in a chamber under the Generators on `l13_generators`. That chamber is not `l13u_warlab`. Campaign Chernobog waits there. For Sin players only, the three underground mutant lairs stop respawning, existing monster squads on those lairs are removed, and the four named strong psy fields on that floor are disabled. Non-Sin games keep the vanilla or GAMMA mutants and psy fields. Act 1 always targets this campaign Chernobog.

If Re:Done is also installed, it can spawn `gen_undeground_sabaoth_squad`, `kat_greh_trader_squad`, and `kat_greh_tech_squad` on the same posts. For a Sin player only, those three squads are removed with `remove_squad()` after the matching campaign NPC exists. Re:Done bodyguards, guards, guides, and every other squad stay. Non-Sin games are unchanged. This mod does not edit Re:Done files and does not require Re:Done.

Vanilla Hospital spawn files still describe Clear Sky / Monolith story NPCs. Lekobog and Kormobog do not exist as named vanilla Hospital NPCs, so v0.1 defines them as campaign profiles.

### IDs that still need in-game confirmation

- Campaign Chernobog, Stribog, Dazhbog, Lekobog, and Kormobog spawn from the sections in `mod_system_sin_campaign.ltx`.
- Confirm the Hospital post coordinates are walkable on a stock 1.5.3 Hospital.
- Confirm `l13u_warlab` remains locked at a fresh Sin start.
- Confirm the underground route to `gen_undeground_smart_mlr_giant` is walkable, mutants stay gone for Sin, and the four psy fields are inactive for Sin only.
- Confirm Chernobog stays at the underground post.
- Vanilla Stribog / Dazhbog remain at Red Forest (`red_smart_terrain_3_2`). Meeting them there does not count for *Among Brothers*.
- Rabbit's English display name in vanilla 1.5.3 is `Krolik`.
- Confirm the Wish Granter `.ogg` resolves from `characters_voice\scenario\sarcofag\monolith_call_1` in the local install.
- Confirm Kormobog's food trade opens and Dazhbog/Lekobog do not offer mechanic or medic services yet.
- If Re:Done is installed, confirm the three overlapping squads disappear for Sin only after the campaign NPCs exist.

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
    mod_system_sin_campaign.ltx                 DLTX registration and NPC spawn sections
    items/items/items_sin_campaign.ltx          Rechargeable Sin shield item
    scripts/sin_campaign/*.ltx                  Exclusive job logic
    scripts/katacomb_hospital/smart/mod_katacomb_smart_terrain_sin_campaign.ltx
    scripts/generators/smart/mod_gen_undeground_smart_mlr_giant_sin_campaign.ltx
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
    sin_campaign_generators.script
    sin_campaign_shield.script
    modxml_sin_campaign.script
  sounds/sin_campaign/                          Break sounds
tools/
  check_skeleton.py
  package_mo2.py
AGENTS.md
```

## Install (MO2, disposable test profile)

1. Use a disposable Mod Organizer 2 profile on Anomaly 1.5.3 + Modded Exes.
2. Build the archive:

```bash
python3 tools/package_mo2.py
```

3. In MO2: **Install a new mod from archive** and select `dist/sin_campaign_v0.1_MO2.zip`.
4. Enable the mod. Confirm the virtual tree shows `gamedata/scripts/sin_campaign_story.script`.
5. Start a **new Sin game**. Saves from the earlier build never spawned the campaign NPCs, so a new game is the reliable test. An existing Sin save can recover empty leftover squads, but a new game avoids that broken state.
6. Do not enable this build on a main save until the checklist below is done.

The `dist/` directory is gitignored.

## Static check

From the repository root:

```bash
python3 tools/check_skeleton.py
python3 tools/package_mo2.py
```

The script verifies Lua 5.1 syntax (`luac` when installed, plus Python structural checks), XML well-formedness, ENG/RUS string-ID sync and cross-references, LTX section sanity, `sin_campaign` prefixing, and the containment audit. It also fails if a `mod_*.ltx` DLTX patch targets an `#included` file such as `spawn_sections.ltx` or `game_story_ids.ltx`, and if a squad NPC section is not defined in a file that reaches `system.ltx`. Packaging runs the same check and refuses to write a zip if a script writes files, runs console commands, changes `user.ltx` / MCM / global settings, ships executables, leaves `gamedata/` except for the README, or overwrites a base Anomaly file.

## v0.1 in-game verification checklist

Static checks and packaging are not a substitute for an in-game pass. Confirm the following on a disposable profile:

- [ ] A non-Sin start shows no campaign tasks, PDA note, hub NPCs, or Monolith dialog changes.
- [ ] A new Sin game waits 3 seconds, then shows Chernobog's original Beckoning news with icon `ui_inGame2_monolit_4`.
- [ ] *The Beckoning* appears as a storyline task and points at `gen_smart_terrain_lab_entrance_2`.
- [ ] Talking to campaign Chernobog uses the original greeting and player-chosen options, grants the Cicatrix once, completes *The Beckoning*, and starts *Among Brothers*. If Re:Done is installed, the NPC at that post is campaign Chernobog, not `gen_greh_sabaoth_2`.
- [ ] As Sin, the route through the Abandoned Substation labyrinth is free of the three lair mutant squads and the four named psy fields. As any other faction those mutants and fields remain.
- [ ] As Sin, descending the Abandoned Substation ladder into the underground chamber does not kill the player. Other ladders and other damage types still apply. Non-Sin players still take the vanilla fall.
- [ ] With the shield on the belt, bullet hits are reduced and the item condition falls. The shield recharges on the belt without being moved to the backpack. A full drain stops blocking until the condition returns to full. Save/load keeps charge and broken state. The shield cannot be traded.
- [ ] Hospital hub NPCs appear at their posts, survive local fighting, and stay talkable without teleport locking.
- [ ] Until Stribog and Dazhbog are met, each shows only the original introduction. After that, Stribog offers trade and work, and Dazhbog offers mechanic service, assignment, and tools.
- [ ] Kormobog sells the original barman stock. Lekobog opens the original medic dialogs and medic trade.
- [ ] Meeting Stribog and Dazhbog completes *Among Brothers*.
- [ ] Monolith reverent dialogs stay hidden unless `sin_campaign_monolith_revered` is granted. The restored Act 1 flow does not grant it.
- [ ] Save, quit, and reload mid-Act 1: tasks, info portions, shield, and met flags persist and do not duplicate.
- [ ] Existing Sin saves that already started Act 1 do not replay the opening cue.

## Shield tuning

`sin_campaign_shield.script` keeps the original Cicatrix timing:

| Setting | Value |
| --- | --- |
| Bullet absorption | 70% (`s_hit.power` becomes 30% of incoming) |
| Drain | incoming power × `0.216` × difficulty multiplier |
| Drain multipliers | Easy 1.00, Medium 1.25, Hard 1.50, fourth setting 1.75 |
| Full recharge | 300 / 420 / 540 / 660 seconds of active time |
| Difficulty APIs | `game_difficulties.get_game_factor("type")`, with `alife_storage_manager.get_state().diff_game.type` as fallback. Both exist in Anomaly 1.5.3. If neither is available, Easy timing is used. |

The shield starts at charge 0 when Chernobog grants it. It recharges while the actor owns it, including while it stays on the belt. Partial drain keeps blocking. A full drain sets the broken state, and blocking returns only at full charge. The original description text still says the field recovers in the pack; that wording was kept verbatim.

Damage is intercepted with the Modded Exes callback `actor_on_before_hit(s_hit, bone_id, flags)`. The handler checks Sin, belt, charge, and bullet hits (`hit.fire_wound` only), then lowers `s_hit.power`. `hit.wound` is left alone because it also covers melee and mutant claws. It does not wrap GAMMA damage scripts or vanilla artefact code.

Hit visuals use the original ZTC particle effects, copied under `particles/sin_campaign_greh_shield/` with prefixed filenames. The particle files still reference vanilla `pfx\` textures. Break sounds are the original Cicatrix sounds, stored under `sounds/sin_campaign/`.

On base Anomaly, bullet hits are reduced in `actor_on_before_hit`. On GAMMA, the same reduction is registered on `perk_based_artefacts.artefact_on_before_hit_functions`, which Grok's damage balancer calls before it zeroes hit power. The item tooltip uses a narrow `ui_item.build_desc_header` wrapper that changes only this shield's header, because Anomaly has no item-description callback.

## Version

v0.1 — Sin-only original Act 1 dialogue and quest flow, Hospital services, Cicatrix shield, static checks, and MO2 packaging.
