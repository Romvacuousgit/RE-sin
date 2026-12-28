# Sin Campaign Mod

v0.0 clean-slate skeleton for a standalone Sin faction campaign.

**Target:** S.T.A.L.K.E.R. Anomaly 1.5.3 with Modded Exes (DLTX / DXML).

This tree is scaffolding only. No quest logic is implemented yet.

## Standalone target

The mod is fully standalone on Anomaly 1.5.3 + Modded Exes.

It does **not** require GAMMA, Re:Done, or Expanded & Fixed Maps. It is written so it can still sit in a GAMMA load order without shipping copies of those mods' files.

Install the packaged zip through Mod Organizer 2. The archive contains `gamedata/` at the root.

## Reference bank

RE:Sin 1.0.66 is kept strictly as a **read-only reference bank**. Do not copy its quest logic, file overrides, or identifiers into this skeleton.

The old archive `RE_Sin_1.0.25_MO2.zip` is preserved in git history on `main`. It is removed from this branch's working tree. Do not restore it into the live mod layout.

## Containment rules

- Every custom file, section, info portion, save key, and string ID uses the unique prefix `sin_campaign`.
- Never override or ship copies of base Anomaly files.
- DLTX (`mod_system_sin_campaign.ltx`) appends campaign files. It does not replace `system.ltx`.
- DXML uses exact filename matching and per-profile dialog list callbacks. No global wildcard gameplay XML hooks.
- No `level.ai` or `level.spawn` overrides.
- No `sim:release`, `destroy_object`, or per-update NPC position locking.
- Script callbacks return early unless the actor is Sin (`greh` / `actor_greh`).

## Hospital Slavic god NPC roster

Hospital hub: `l11_hospital` / `katacomb_smart_terrain`.

| NPC | Domain | Role |
| --- | --- | --- |
| **Stribog** | the dispersing god | Messenger / radio quest giver at the board |
| **Dazhbog** | the giving god | Mechanic; canonically helped assemble the Generators; Stage 2 basic tools gate |
| **Lekobog** | the healing god | Medic; Stage 2 medical tools gate |
| **Kormobog** | the feeding god | Chef; no gate quest |

Chernobog's Act 1 intro is stubbed as a booming Russian Wish-Granter-style voice cue plus a player-written PDA entry pointing under the Generators. Those strings exist; the intro does not run yet.

## Mod structure

```
gamedata/
  configs/
    mod_system_sin_campaign.ltx          DLTX registration (dialogs_sin_campaign)
    misc/task/tm_sin_campaign.ltx        Storyline task placeholder (auto-included as tm_*.ltx)
    gameplay/dialogs_sin_campaign.xml    Dialog XML scaffold with commented stubs
    text/eng/st_sin_campaign.xml         English string table
    text/rus/st_sin_campaign.xml         Russian string table
  scripts/
    sin_campaign_story.script            Sin gating, save/load scaffold, Act 1 stub
    sin_campaign_dialogue.script         Dialog precondition/action stubs
    modxml_sin_campaign.script           DXML exact-filename + per-profile hooks
    sin_campaign_hub.script              Hospital hub level-gated scaffold
  textures/.gitkeep                      Future standalone textures
  sounds/.gitkeep                        Future standalone / bundled sounds
tools/
  check_skeleton.py                      Static skeleton checks
  package_mo2.py                         MO2 zip packager
```

## Static check

From the repository root:

```bash
python3 tools/check_skeleton.py
```

The script verifies XML well-formedness, basic LTX structure, Lua syntax (`luac` when installed, otherwise delimiter checks), `sin_campaign` prefixing, and that no base Anomaly files are shipped.

## MO2 packager

```bash
python3 tools/package_mo2.py
```

Output: `dist/sin_campaign_v0.0_MO2.zip`. The `dist/` directory is gitignored.

## Version

v0.0 — empty, syntactically valid scaffolding. Quest logic comes later.
