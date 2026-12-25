# Architecture

Plain HTML, CSS and JavaScript. No framework, no build step, no server code, no network requests to anyone else. Open `app/index.html` through any static web server.

```
app/
  index.html            the shell: stage, controls, panels
  engine/               knows nothing about this story
    core.js             small helpers, easing, storage, file loading with retry
    easel.js            paints a list of 2D planes (WebGL2 shader; Canvas 2D fallback)
    audio.js            mixer: voice, music, ambience, effects; ducking
    timeline.js         Moments (names for instants) and Clock (follows the voice)
    text.js             lettering blocks that ink in with the voice
    effects.js          snow, dust, frost, steam, a lock of hair, line drawing
    interface.js        controls, contents, settings, reading edition, gallery, learning
    player.js           conducts all of the above; `LL.shots` helper for dissolves
    engine.css
  works/magi/           everything about this story, and only this story
    work.js             manifest, props (coins, watch, chain), gallery, listening view
    objects.js          the object theatre: things to pick up
    scenes.js           direction of the fifteen scenes
    data/timing.js      the verified text with word times      (generated)
    data/notes.js       margin notes and glossary              (hand-written)
    data/maps.js        which paintings exist, their maps and patches (generated)
    art/  audio/        paintings and sound
tools/                  how text, voice, music, foley and paintings were made
```

## The voice is the clock

`Clock` reads the playing `<audio>` element. Story time is that element's position, smoothed between its coarse updates and snapped if it ever differs by more than 0.12 s. There is no second timer to drift. If the recording cannot be loaded, the story continues silently on wall time.

Scene direction never contains a timestamp for something in the text. It names instants:

```js
T.s('p8s2')            // sentence p8s2 begins
T.e('p42s3')           // … ends
T.w('p42s3','sold')    // the word “sold” is spoken
```

## Everything is a function of time

`planes(e)` returns what should be on the easel at `e.t`; `over(e)` draws the upper layer. Neither remembers anything. Seeking, replaying and resuming therefore need no special code: the frame for a moment is always the same frame. Ambience and music are reconciled the same way each frame (`beds(t)`, `cues`), so a seek lands on the right sound, part-way through its cue. Only one-shot effects are events; they fire while playing forward and are skipped when seeking over them.

## A scene

```js
S.window = (T, player) => ({
  pictures: ['della-window','jim-face'],        // preloaded with the scene before
  planes(e) { return shots(e, [                 // which picture, from when, from one framing to another, for how long
    hold(0, 'della-window', [.5,.47,1.03], [.53,.43,1.16], 30),
    jim(T.s('p5s9'), 1.02, 1.12, 12) ]) },
  over(e)   { fx.snow(e) },
  text: [{ids:['p5s1'], cls:''}, …],            // sentence ids, never copied text; '' left, 'r' right, 'c' centre
  beds: t => ({'wind.mp3': .5}),
  cues: [{path:'herjim.mp3', at:T.s('p5s9'), len:14}],
  sfx:  [{at:.4, path:'cloth.mp3'}],
  hot:  []
})
```

A plane is a painting with a camera and a few optional behaviours: depth parallax, cloth sway, lamplight, breathing, an expression patch, a tint, a lamp. The easel can also do ink-to-colour, strips and torn edges; this story does not use them.

If a picture has not been delivered, `standin` in `work.js` names one that exists and how to frame it. As soon as `tools/art/intake.py` accepts the real one, it is used instead.

## Replacing the narration

1. Provide one recording per scene as `audio/voice-<scene id>.mp3`.
2. Provide `data/timing.js` with the same sentence ids and new start/end times (word times if you have them; a forced aligner will produce them).

Pictures, music, light and lettering re-time themselves, because direction refers to ids and words. A few holds (the walk on Christmas Eve, the shears, the ten seconds) are items of `kind:"hold"` in the same file and can be any length.

## Another story

Add `works/<id>/` with the same files, load it in `index.html`, and construct `new LL.Player(LL.works.<id>)`. The engine folder does not change.

## Saved on the reader's device

Under the key prefix `magi.`: position, preferences, scenes reached, saved words, favourite passages. Nothing is sent anywhere.
