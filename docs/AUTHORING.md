# Create an adventure with Dungeon Craft Revival

[Download the Dungeon Craft Revival v1.0.2 portable editor kit](https://github.com/bonebrah/DungeonCraft-Revival/releases/download/v1.0.2/DungeonCraftRevival-1.0.2-Portable.zip) or [build it from source](BUILD.md).

In File Explorer, right-click the ZIP and choose **Extract All…**. Open the new writable folder containing two command files and `README.txt`. **Open Editor.cmd** opens `Designs/Galactic Expedition.dsn`. Keep a separate copy of that folder if you want to experiment with its maps, resources or events.

1. In the editor, choose **File → New** and create a design in a new directory. The portable editor uses `Editor/TemplateDesign.dsn` as its starter. Leave the template intact so you can create more adventures.
2. Open a level and select a wall slot. Use **Generate Wall from Texture…** in the wall selection dialog to turn a texture into the perspective wall sheet. Select the wall and paint edges on the map. Check the first-person preview as you edit.
3. Place an event on a map cell. An introductory text event is a convenient first test. Edit its text, choose when it should trigger, and place the party start near it. The spell, item and monster databases control the records used by characters and encounters.
4. Save, close and reopen the design. Check the party start, painted walls and event. Run **File → Validate Game…**, review reported problems and correct missing referenced records or resources.
5. Choose **File → Export Game…** and select a separate writable destination. Launch the exported game from that directory. Walk to the event, verify its text, save, quit, then restart and reload.

The DCR editor takes its verified companion from `Editor/TemplateDesign.dsn/DungeonCraftRevival.exe`. Your export can use a game-specific filename. Check the adventure title in the gameplay window. Windows file properties identify the underlying Dungeon Craft Revival Player.

Keep each adventure’s `Data`, `Resources` and `Saves` together. **Play Galactic Expedition.cmd** runs the editable design in the portable kit. The separate Player ZIP runs a standalone export. Use the player’s **Display** menu to change scaling. **Alt+Enter** toggles fullscreen.

Include credit and license information for any assets you distribute. Check the export manifest for the player and copied files. Review your own resources separately. [Demo credits](../demos/GalacticExpedition/Adventure.dsn/Attribution.md) · [Player notices](foss/OPEN_PLAYER_NOTICES.md)
