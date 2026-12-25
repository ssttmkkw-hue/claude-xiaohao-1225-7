# Known limits, and what could come next

## Known limits

**Seven paintings are still to come, and Della's portraits are to be repainted.** Existing ones stand in for them, so some passages show the same portrait or room for longer than intended. The list is in `ART_BRIEF.md`.

**The voice is synthetic.** It was directed sentence by sentence and checked word by word, but it is not a human performance. It is the first thing a listener will notice and the first thing worth replacing. See "Replacing the narration" in `architecture.md`.

**Nobody has listened to the sound.** The score, effects and mix were written, rendered and measured (loudness, level under speech, timing), not auditioned by ear. Balance and taste need a human listen.

**The paintings are machine-assisted.** They were painted by a locally run image model from written directions, underpaintings and masks, then selected and retouched. Close portraits of Della share one canvas and are the same face. Period detail is plausible, not researched object by object.

**Movement is modest by design.** Depth, breathing, cloth, light and changes of expression. Nobody walks across a room and lips do not move.

**Word highlighting depends on this recording.** Its times come from the speech model's own durations. A new recording needs new times.

**Tested in Chromium only**, on desktop and emulated phones. Safari and Firefox have not been tried. The code avoids features they lack, and falls back to a simpler renderer without WebGL 2, but that is an intention, not a test.

**First visit needs the network.** Scenes load as you go (about 1 to 2 MB each). The single-file edition loads everything at once and works offline.

## Not built, worth considering

These are proposals. None of them is in this version.

1. A human reading. LibriVox has public-domain recordings of this story; one could be aligned to the existing sentence ids. That needs access to archive.org, which this environment did not have.
2. A second story for the same engine, to prove the separation of story and machinery.
3. Glossary in other languages for learners.
4. Audio description of the pictures, as an optional second voice in the pauses.
5. Installable offline version with a service worker.
