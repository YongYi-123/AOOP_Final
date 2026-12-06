# Trial 03 · The Final Lock

Enter Legacy Terminal through the hidden code at VEND-O-MATIC. Trial 03 requires Chapter 03, the Grey Pixel recovered in Puzzle Maze, and the lifetime earnings shown in the terminal. Entry and replay leave the player's wallet and secret items intact.

## Player sequence

1. Investigate the tournament hall. Read the evidence, scan the foyer with Grey Pixel, and synchronize the camera records to reconstruct the lockdown. Identify what triggered it to unlock the service door.
2. In the service room, read the wiring diagram and motor tag. Isolate the safety circuit, use the manual release, and install the Guardian.
3. Step past the threshold and walk back to verify that the gate stays open. Accept the final protocol to open **THE LAST ROW**.
4. Follow the warm lights down the corridor. The opening-night photo is optional, and the cabinets are part of the room's scenery. Step into the light, hear Miao's farewell, and confirm to earn the Memory Fragment. The completion card returns to the Legacy Terminal. Press **Esc** there to return to the Arcade Floor.

Use **E / Enter** to interact, arrows to change panel selections, **Tab** to review clues, and **Esc** to close a panel. **Space** pauses a recording. Investigation checkpoints are saved to the current profile. A completed trial can be replayed from the beginning.

## Playtest

From the repository root, run `python arcade_lobby/play_trial03.py` to open Legacy Terminal with Trial 03 selected. Add `--vending` to start at VEND-O-MATIC and enter **↑ ↑ ↓ ↓ ← → ← → B A** before selecting Trial 03. Use `--last-row` to start the final walk after accepting the protocol. All modes use a disposable profile.

## After Trial 03

Trial 03's HUMAN CONSENT (Memory Fragment 03) is the last prerequisite of the finale, THE LOST SIGNAL (Legacy Terminal row 04). The finale reuses this trial's art for the THE CHOICE flashback and adds no requirement to Trial 03 itself. See `FINALE_IMPLEMENTATION_REPORT.md`.
