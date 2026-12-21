# Dungeon Craft Revival

**Dungeon Craft Revival (DCR)** is an independently maintained continuation of the original open-source [Dungeon Craft](https://uaf.sourceforge.net/) project. Use the Windows editor to paint a map, preview it from the party’s square, add dialogue and tactical encounters, and export a standalone first-person dungeon RPG.

![Dungeon Craft Revival Editor showing Galactic Expedition’s space map and cell details](docs/screenshots/editor.png)

## Get the editor or play the demo

**[Download Dungeon Craft Revival v1.0.2 for Windows](https://github.com/bonebrah/DungeonCraft-Revival/releases/download/v1.0.2/DungeonCraftRevival-1.0.2-Portable.zip)**

**Galactic Expedition** is the official DCR demonstration adventure. The portable kit includes the editable game, its player and a separate starter for new designs. To play without the editor, [download the standalone game](https://github.com/bonebrah/DungeonCraft-Revival/releases/download/v1.0.2/DungeonCraftRevival-1.0.2-Player.zip).

[All v1.0.2 downloads](https://github.com/bonebrah/DungeonCraft-Revival/releases/tag/v1.0.2) · [Checksums](https://github.com/bonebrah/DungeonCraft-Revival/releases/download/v1.0.2/DungeonCraftRevival-1.0.2-SHA256SUMS.txt) · [Complete corresponding source](https://github.com/bonebrah/DungeonCraft-Revival/releases/download/v1.0.2/DungeonCraftRevival-1.0.2-Corresponding-Source.zip)

1. In Windows File Explorer, right-click the ZIP, select **Extract All…**, then open the extracted folder. Choose a location where Windows allows you to save changes.
2. In the portable editor kit, double-click **Open Editor.cmd** to open the editable *Galactic Expedition* design. Choose **File → New** to create your own adventure from the starter.
3. In either kit, double-click **Play Galactic Expedition.cmd**. Press Enter at the title, create your crew, add them to the party and begin the adventure.

Keep the launchers, `README.txt` and supporting folders together. The portable kit launches the same design you edit, so make a backup before changing it.

## Explore and author

Integer display scaling keeps pixel artwork crisp. The player’s **Display** menu offers automatic fit, smoothing and borderless fullscreen. **Alt+Enter** switches display mode.

| Explore a planetary cave | Fight a tactical encounter |
| --- | --- |
| ![First-person cave view and crew roster in Galactic Expedition](docs/screenshots/exploration.png) | ![Four crew members in a tactical space encounter](docs/screenshots/combat.png) |

The editor supports linked events and dialogue, monster, item and spell databases, zone editing, artwork and audio, animated spell effects and a perspective wall atlas generator. Whole-game validation checks a design before standalone export. [Make your first adventure](docs/AUTHORING.md) · [Screenshot credits](docs/SCREENSHOTS.md)

## DCR applications

- **Dungeon Craft Revival Editor** (`DungeonCraftRevivalEditor.exe`) opens and saves designs, validates them and exports games.
- **Dungeon Craft Revival Engine** runs adventure data, scripts, exploration and combat.
- **Dungeon Craft Revival Player** (`DungeonCraftRevival.exe`) runs the engine without the editor. Exported games keep the author’s title in the gameplay window and can use a game-specific executable name.

## Release and development

DCR **1.0.2** corrects combat frames, map graphics and music transitions. The design and save formats retain the **5.29** compatibility value. [Release notes](docs/RELEASE-NOTES.md)

Validate your design in the editor, then export to a new folder. Test the exported game independently and keep its notices with it. [Report an issue](https://github.com/bonebrah/DungeonCraft-Revival/issues) with the package name, Windows version and steps to reproduce the problem.

[Historical v1.0.0 release notes](docs/RELEASE-NOTES-v1.0.0.md) preserve the earlier filenames and test history.

| For | Read |
| --- | --- |
| Build the editor, player and SDL runtime | [Build instructions and binary hashes](docs/BUILD.md) |
| Understand what an exported game contains | [Commercial distribution guidance](docs/DISTRIBUTION.md) |
| Review dependencies, verification and attribution | [Licensing audit and reproducible checks](docs/LICENSING-AUDIT.md) · [DCR software bills of materials](https://github.com/bonebrah/DungeonCraft-Revival/releases/download/v1.0.2/DungeonCraftRevival-1.0.2-SBOMs.zip) |
| Report a bug or submit a change | [Contributor guide](CONTRIBUTING.md) |

## Project and credits

The original Dungeon Craft project was first known as Unlimited Adventures Forever (UAF). Richard Turner founded the project, Paul R. Stevens led development, and manikus managed the project and led scripting. The UAF Development Team and individual contributors are credited in the source. DCR derives from upstream revision `4a4f3a29ba1e80f8548e4268d35592d4e23e5bda`. [Original project](https://uaf.sourceforge.net/) · [Upstream source](https://github.com/grannypron/uaf)

DCR contributors maintain this fork independently, including its native Windows editor, SDL3 player and packaging. The fork makes no claim of upstream endorsement.

Dungeon Craft Revival is generally licensed under GPL version 2 or later. The component notices identify other grants and exceptions. The adventure, its databases and its media have separate terms. [GPL](LICENSE) · [Editor notices](docs/foss/EDITOR_NOTICES.md) · [Player notices](docs/foss/OPEN_PLAYER_NOTICES.md) · [Additional licenses](docs/license-audit/notices) · [Galactic Expedition credits](demos/GalacticExpedition/Adventure.dsn/Attribution.md)
