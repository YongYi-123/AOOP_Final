# Trial 03 · The Final Challenge

**Playable first version.** The room is the Project NEON emergency control chamber. The player restores the way back out and verifies that the exit is usable from the player side. The Grey Pixel found in Puzzle Maze is the key to reading the original return path.

## Entry and ending

- Enter through the existing VEND-O-MATIC secret and Legacy Terminal. Keep the existing **The Final Challenge** name.
- Require Chapter 03 to be open, Grey Pixel (`dungeon_grey_pixel`) recorded in the main quest, and the current lifetime earnings of 30 Tokens and 300 Tickets. The terminal should state which requirement is missing. Once eligible, entering, retrying and revisiting are free.
- Trial 02 remains the Chapter 03 prerequisite. A development preview can supply a disposable scenario so room development can proceed independently.
- After the final confirmation, record `secret_trial_done` with key `trial_03` for the current player. Leave the secret items and currency in place. The terminal should then recognize the existing six requirements for the finale. The existing `arcade_reopened` event belongs to that later finale.

## Room layout

Use the Lobby's 400 × 300 logical canvas with a single walkable room. Place the entrance at the bottom, the projector to the left, the power panel to the right, and the control terminal on the back wall. Leave the center open so the player can see all three stations from the entrance. The central floor carries a faint route that becomes readable during the trial. Give the room a slate-blue palette with the muted green of the Forgotten Arcade Workshop. Use amber status lights while a circuit is incomplete and cyan once it is ready. Keep the room mostly still and use a brief scan sweep to draw attention to recovered information.

## Player sequence

| Step | Player action | Feedback |
| --- | --- | --- |
| Restore the map | Inspect the projector and apply Grey Pixel. It reveals the original return path and three numbered symbols. | The silver pixel icon appears in the slot during the scan. The path stays visible on the floor and the three symbols are available in Notes. |
| Restore power | Rotate two misaligned junctions to reconnect the terminal to the exit circuit. Inspecting the panel shows the same path in miniature. | Each correctly connected stretch lights up. A disconnected stretch stays amber. Wrong turns can be immediately undone. |
| Open the return path | At the control terminal, enter the three symbols in their numbered order, then confirm **OPEN RETURN PATH**. | A wrong sequence leaves the panel open for another attempt. A correct sequence makes the exit light and marks Trial 03 complete. The completion card offers a return to the arcade or staying in the room. |

Miao can point the player toward the next unsolved station without giving its answer. Her first line can echo the workbench note, “He always left a way back.” The terminal's last line can be “RETURN PATH OPEN. EXIT CONTROL RESTORED.” Kevin's recording and the reopening stay in the finale.

## Controls and implementation

- Reuse the Lobby player and controls, Golden Age prompt placement, and StoryDialogue frame. Use **E / Enter** to inspect, arrows to rotate or select within a panel, **Esc** to close the current panel, and **Tab** to review clues. Display only the available actions at the bottom of each panel.
- Keep puzzle state scoped to the current profile and separate from surface drawing. Leaving before the final confirmation grants no trial completion. Replays can start fresh and completion is recorded at most once.
- Reuse the Grey Pixel silhouette from the existing reveal, with the same silver and subdued cyan. The projector hint, physical floor route and panel diagram must show the same route.
- The disposable preview and integration test cover terminal entry, early exit, wrong inputs, completion and replay. The production route remains available through VEND-O-MATIC after Chapter 02.


## Try the first version

Run `python arcade_lobby/play_trial03.py` from the repository root. Trial 03 is selected in Legacy Terminal. Use `--vending` to start at VEND-O-MATIC, enter **↑ ↑ ↓ ↓ ← → ← → B A**, then select Trial 03. Both modes use an in-memory profile. On a normal save, use the same machine in the arcade after completing Chapter 02 and recovering Grey Pixel.
