# Sin Campaign agent rules

This mod is meant to be packaged and shared with other players. It must work on other Anomaly 1.5.3 + Modded Exes installs, not only one machine.

## Community first

Before inventing an implementation, look for how the Anomaly modding community already solves the same problem. Prefer DLTX, DXML, standard script callbacks, `items_*.ltx`, `squad_descr_*.ltx`, `tm_*.ltx`, and `custom_data` NPC logic. Check that any API exists in the supported Anomaly 1.5.3 and Modded Exes releases. Degrade safely when an optional API is missing.

## Contained modding

Keep every change additive and inside this mod's own package.

- Do not write files, run console commands, or change `user.ltx`, MCM, or global settings.
- Do not replace or globally wrap native modules or shared game data.
- Do not ship files outside `gamedata/`, except the README.
- Do not ship executables or paths that overwrite base Anomaly files.
- Use the `sin_campaign` prefix for custom files, sections, info portions, save keys, and string IDs.
- Squad NPCs cannot use `custom_data`. Post them with exclusive smart-terrain jobs and DLTX `![exclusive]` patches.
- DLTX `mod_<file>_*.ltx` patches apply only to a root config that is loaded directly, such as `system.ltx` or a smart/logic file. Files pulled in with `#include`, including `creatures\spawn_sections.ltx` and `game_story_ids.ltx`, ignore those patches. Declare new NPC spawn sections in `mod_system_*.ltx`.
- Nothing should persist in the installation after the mod is removed. Saves that used the mod can still reference custom objects, so tests should use a throwaway save.

If a requested behavior needs an invasive global change, skip that part and explain it.

## Packaging

`python3 tools/check_skeleton.py` must pass. `python3 tools/package_mo2.py` runs that containment check and refuses to write a zip if it fails.

`SIMBOARD.squads` and `SIMBOARD.smarts[id].squads` map squad id to `true`. Resolve the squad with `alife_object(squad_id)` before reading fields. The packaging check rejects treating those map values as squad objects. `tools/test_runtime_harness.lua` exercises startup callbacks against that shape. The harness is not in-game proof.
