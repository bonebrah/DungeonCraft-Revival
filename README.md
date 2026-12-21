# Dungeon Craft Revival

**Dungeon Craft Revival (DCR)** is an independently maintained continuation of the original open-source [Dungeon Craft](https://uaf.sourceforge.net/) project. Use the Windows editor to paint a map, preview it from the party’s square, add dialogue and tactical encounters, and export a standalone first-person dungeon RPG.

![Dungeon Craft Revival Editor showing The Chapel, its map, wall slots and first-person preview](docs/screenshots/editor.png)

## Get the editor or play the demo

**v1.0.1 is a source-only update.** Build it to use the Revival editor and player. For a ready-to-run Windows download, choose v1.0.0. Those packages retain the earlier Dungeon Craft name and executables.

| Choose | Editor, starter and *The Hollow Crypt* | Just the two games |
| --- | --- | --- |
| [Build v1.0.1 locally](docs/BUILD.md) | `DungeonCraftRevival-Portable.zip` | `DungeonCraftRevival-Player.zip` |
| [Download v1.0.0](https://github.com/bonebrah/DungeonCraft-Revival/releases/tag/v1.0.0) | `DungeonCraft-FOSS-RC3-Portable.zip` | `DungeonCraft-FOSS-RC3-Player.zip` |

1. In Windows File Explorer, right-click the ZIP, select **Extract All…**, then open the extracted folder. Choose a location where Windows allows you to save changes.
2. In the portable editor kit, double-click **Open Editor.cmd** to open the editable *Hollow Crypt* design. Choose **File → New** to create your own adventure from the starter.
3. Double-click **Play Hollow Crypt Classic.cmd** or **Play Hollow Crypt Expanded.cmd** to play. Press Enter at the title screen, then choose **Load Game**, slot **A**, for the supplied party. Use a different slot for your progress.

Keep the launchers, `README.txt` and the supporting folders together. If a launcher reports a missing file, extract the entire archive again. The Player package contains only the two game launchers and their supporting files.

## Explore and author

The Classic and Expanded editions use the same adventure with different exploration layouts. Integer display scaling keeps pixel artwork crisp. The player's **Display** menu offers automatic fit, smoothing and borderless fullscreen. **Alt+Enter** switches display mode.

| Explore the chapel | Fight a tactical encounter |
| --- | --- |
| ![Expanded first-person view of the stone chapel, party roster and exploration controls](docs/screenshots/exploration.png) | ![Classic tactical battle with the four adventurers facing skeletons](docs/screenshots/combat.png) |

The editor supports linked events and dialogue, monster, item and spell databases, zone editing, artwork and audio, animated spell effects and a perspective wall atlas generator. Whole-game validation checks a design before standalone export. [Make your first adventure](docs/AUTHORING.md) · [Screenshot credits](docs/SCREENSHOTS.md)

## DCR applications

- **Dungeon Craft Revival Editor** (`DungeonCraftRevivalEditor.exe`) opens and saves designs, validates them and exports games.
- **Dungeon Craft Revival Engine** runs adventure data, scripts, exploration and combat.
- **Dungeon Craft Revival Player** (`DungeonCraftRevival.exe`) runs the engine without the editor. Exported games keep the author’s title in the gameplay window and can use a game-specific executable name.

## Release and development

DCR **1.0.1** updates the application names, executable filenames, demo credits and packaging. The design and save formats are unchanged. The **5.29** compatibility value refers to the existing data format. [Release notes](docs/RELEASE-NOTES.md)

The [v1.0.0 tag](https://github.com/bonebrah/DungeonCraft-Revival/tree/v1.0.0) uses the accepted RC3 native Win32 editor and SDL3 player, built for x86 Windows with LLVM-MinGW. It includes the corrected Expanded demo frame. [Checksums and known limitations](docs/RELEASE-NOTES.md#dungeon-craft-100)

| For | Read |
| --- | --- |
| Build the editor, player and SDL runtime | [Build instructions and binary hashes](docs/BUILD.md) |
| Understand what an exported game contains | [Commercial distribution guidance](docs/DISTRIBUTION.md) |
| Review v1.0.0 dependencies, scanner findings and attribution | [Licensing audit and reproducible checks](docs/LICENSING-AUDIT.md) · [Reviewed component inventory](docs/sbom/RC3-reviewed.cdx.json) |
| Report a bug or submit a change | [Contributor guide](CONTRIBUTING.md) |

## Project and credits

The original Dungeon Craft project was first known as Unlimited Adventures Forever (UAF). Richard Turner founded the project, Paul R. Stevens led development, and manikus managed the project and led scripting. The UAF Development Team and individual contributors are credited in the source. DCR derives from upstream revision `4a4f3a29ba1e80f8548e4268d35592d4e23e5bda`. [Original project](https://uaf.sourceforge.net/) · [Upstream source](https://github.com/grannypron/uaf)

DCR contributors maintain this fork independently, including its native Windows editor, SDL3 player and packaging. The fork makes no claim of upstream endorsement.

Dungeon Craft Revival is generally licensed under GPL version 2 or later. The component notices identify other grants and exceptions. The demonstration uses DENZI artwork under CC0 1.0 and CC BY-SA 3.0. [GPL](LICENSE) · [Editor notices](docs/foss/EDITOR_NOTICES.md) · [Player notices](docs/foss/OPEN_PLAYER_NOTICES.md) · [Additional licenses](docs/license-audit/notices) · [DENZI credits](demos/HollowCrypt/Notices/NOTICE-DENZI.txt)
