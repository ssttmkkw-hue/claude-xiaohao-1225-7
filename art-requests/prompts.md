# 生图提示词

每段提示词后面都接上这段统一风格：

```text
Oil painting on canvas, New York around 1905, quiet realism, soft natural light, muted unified palette, gentle visible brushwork, restrained and intimate, like a fine illustrated edition of a classic story. No text, no signature, no frame, no heavy makeup, not a photo, not 3D, not anime.
```

画幅 16:9，至少 1920×1080。工具只能出 3:2 时，上下留余量再裁。用什么工具都行，但不要用另外计费的接口，除非仓库主人同意。

## della-window

**已定稿，仓库主人选的就是这一张。** 不用再画，只用在窗前。黛拉的脸和神态以它为准，下面每一幅都把 [reference/della-window.png](reference/della-window.png) 作为参考图。

## della-bright

参考图：della-window。这是另外一幅画，不是把窗前那张放大。

```text
Close head-and-shoulders portrait. Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, her very long heavy chestnut hair pinned up in a thick full coil with a few loose strands. Three-quarter view turned to the right, looking past us out of the picture, lost in a happy thought: the eyes shine, the lips are only just about to smile. She does not look at the viewer. Soft cool window light from the right, plain dark olive-brown wall. Her face is centred at about 59% of the width and 46% of the height and is about 55% of the picture height; the left 38% is quiet and dark.
```

## della-long

参考图：della-window。

```text
Half-length portrait. Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, long brown skirt, her chestnut hair completely unpinned and loose, extremely long, smooth, heavy and shining, no bun, no pins, no braid, falling over both shoulders and down past the bottom edge of the picture like a cloak. Three-quarter view, head slightly turned, looking quietly aside rather than at us, a hidden pride at the corners of her mouth. Warm window light catches copper and gold in the hair against a plain dark olive-brown wall. The most beautiful picture of her in the book. She is right of centre (about 62% of the width) with everything important between 42% and 84% of the width; the left 38% is quiet and dark.
```

## della-glass

参考图：della-window。

```text
In a poor furnished flat, Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, long brown skirt, stands before a tall narrow old mirror between two windows, seen three-quarter from the front. Both hands are raised taking out the last hairpins: her very long heavy chestnut hair half fallen, one great length already down over her shoulder to the waist, the rest still slipping loose. Her eyes shine brilliantly, her face has gone pale, she has just decided something. Cool grey daylight with a first touch of copper in the hair. She is right of centre (about 62% of the width) with everything important between 42% and 84% of the width; the left 38% is quiet and dark.
```

## cascade

已交。只改窗外，用现在的 cascade 作为底图：

```text
Edit the given painting. Change only what is seen through the window: replace the yellow autumn leaves with a blurred grey brick backyard wall and a little snow on a roof, late December. Keep the warm light, the woman, her hair, the curtains, the room and the framing exactly unchanged.
```

原来的提示词留作参考：

参考图：della-window、新的 della-long。

```text
Full-length figure from behind and slightly from the side, a little of her profile showing. Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, long brown skirt, fully dressed, her chestnut hair completely unpinned and loose, extremely long, smooth, heavy and shining, no bun, no pins, no braid, falling in one calm rippling sheet below her knees, almost a garment for her. Warm copper and gold side light, dim room. The hair is the subject and does not fly. She is right of centre (about 62% of the width) with everything important between 42% and 84% of the width; the left 38% is quiet and dark.
```

## della-tear

参考图：della-window。

```text
Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, long brown skirt, her very long heavy chestnut hair pinned up in a thick full coil, clearly a great deal of hair, put up again in a hurry with loose strands escaping. She has stopped still in the middle of the poor room, head slightly bowed, eyes lowered, one single tear on her cheek, hands together. Quiet doubt, not weeping. Cool dim daylight, a worn dark red carpet below. She is right of centre (about 62% of the width) with everything important between 42% and 84% of the width; the left 38% is quiet and dark.
```

## della-shop

参考图：della-window、新的 della-long。

```text
In a chilly plain hair-goods shop, Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, long brown skirt, sits upright on a stool, her chestnut hair completely unpinned and loose, extremely long, smooth, heavy and shining, no bun, no pins, no braid, falling down her back below the seat. Behind her stands a large woman in black of whom only the black sleeves and pale plump hands are seen, lifting the mass of hair with a practised hand. Della looks straight ahead, pale and determined. Cold flat light, dull green-grey, only the hair is warm. No scissors. She is right of centre (about 62% of the width) with everything important between 42% and 84% of the width; the left 38% is quiet and dark.
```

## della-short

参考图：della-window。单独画一幅，不是在别的画上改头发。她正对着吉姆说话，所以脸转向左边。

```text
Close head-and-shoulders portrait, evening, one oil lamp from the left. Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, her chestnut hair now cropped into short soft curls close to the head, ears and long neck visible, no long hair, no bun. The cut is charming and boyish, not messy. Three-quarter view turned to the left, looking up slightly toward someone standing just outside the picture on the left, calm and open. Plain dark warm brown wall. Her face is centred at about 59% of the width and 46% of the height and is about 58% of the picture height; the left 38% is quiet and dark.
```

## short-plead

用 della-short 作为底图改图。

```text
Edit the given painting. Change only the eyebrows, eyes and mouth: a gentle pleading look, inner brows slightly raised, lips just parted as if speaking softly. Subtle. Keep hair, clothes, background, light and framing exactly unchanged.
```

## short-dim

用 della-short 作为底图改图。

```text
Edit the given painting. Change only the eyebrows, eyes and mouth: eyes glistening with unshed tears and a small brave loving smile. Subtle and moving. Keep hair, clothes, background, light and framing exactly unchanged.
```

## della-curls

参考图：新的 della-short。

```text
Evening, one oil lamp. Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, long brown skirt, her chestnut hair cropped into short soft curls close to the head, ears and neck visible, no long hair, no bun, tiny close-lying curls that make her look like a truant schoolboy. She leans toward a small table mirror, turned three-quarter to us, studying herself long and critically, curling iron in one hand, half worried, half amused. Amber lamplight, dark room. She is right of centre (about 62% of the width) with everything important between 42% and 84% of the width; the left 38% is quiet and dark.
```

## della-wait

参考图：新的 della-short。

```text
Evening, one oil lamp. Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, long brown skirt, her chestnut hair cropped into short soft curls close to the head, ears and neck visible, no long hair, no bun, sits on the corner of a bare wooden table near the door, a thin plain silver-white watch chain doubled in her closed hand held to her chest. She has just heard a step on the stair: she has turned pale, eyes toward the dark door on the left, lips just moving in a small silent prayer. Tender suspense. She is right of centre (about 62% of the width) with everything important between 42% and 84% of the width; the left 38% is quiet and dark.
```

## della-gift

参考图：新的 della-short。

```text
Evening lamplight. Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, long brown skirt, her chestnut hair cropped into short soft curls close to the head, ears and neck visible, no long hair, no bun, holds out her open palm toward us with a plain silver-white watch fob chain lying on it, her whole face alight with eager love, traces of tears just dried. Amber light. The hand is well drawn, five fingers, inside the picture at about 60% of the width and 75% of the height. She is right of centre (about 62% of the width) with everything important between 42% and 84% of the width; the left 38% is quiet and dark.
```

## embrace

参考图：新的 della-short、jim-face。

```text
In a small poor room lit by one oil lamp, Jim: a slim serious clean-shaven man of twenty-two with a narrow face and dark curly hair (use reference jim-face.png), in a thin old dark overcoat, quietly holds Della. Della: a lovely slim young woman in her early twenties, soft oval face, large clear bright eyes, natural soft eyebrows, clean luminous skin with faintly pink cheeks, tender expression with a hint of spirit, worn cream high-collared blouse, her chestnut hair now cropped into short soft curls close to the head, ears and neck visible, no long hair, no bun. Her head rests on his shoulder, her eyes closed. Both fully dressed. Amber light, edges falling into darkness. The couple is centred, faces at about 43% of the height. A quiet embrace, not a film poster.
```

## together

参考图：新的 della-short、jim-face。

```text
The warmest picture of the book: Jim: a slim serious clean-shaven man of twenty-two with a narrow face and dark curly hair (use reference jim-face.png), in white shirt and dark waistcoat, and Della sit close together on a shabby little brown couch. Della: a lovely slim young woman in her early twenties, soft oval face, large clear bright eyes, natural soft eyebrows, clean luminous skin with faintly pink cheeks, tender expression with a hint of spirit, worn cream high-collared blouse, her chestnut hair now cropped into short soft curls close to the head, ears and neck visible, no long hair, no bun. Her head leans on his shoulder, both at peace. One oil lamp, snow falling outside the window behind them. Centred, faces at about 45% of the height. No presents, no Christmas tree.
```

## jim-door

参考图：jim-face。

```text
Jim: a slim serious clean-shaven man of twenty-two with a narrow face and dark curly hair (use reference jim-face.png) has just stepped in at the door of a poor flat and stopped still. Thin old dark overcoat with snow on the shoulders, hat in his bare hand, looking straight ahead, his expression unreadable, not angry. He stands left of centre (face at about 36% of the width, 32% of the height); the right half is a dim plain hallway wall.
```

## della-count

参考图：della-window。

```text
Della: the same young woman as in reference della-window.png, exactly the same face and the same quiet, thoughtful grace, early twenties, slim, soft oval face, long neck, hazel-green eyes, dark natural brows, fair skin with faintly pink cheeks, lips softly parted, worn cream high-collared blouse, long brown skirt, her very long heavy chestnut hair pinned up in a thick full coil, clearly a great deal of hair, sits at a bare wooden table, cheek on her fist, looking down at a very small heap of coins (only a few dim dots). Cold winter light, almost colourless. She is right of centre (about 62% of the width) with everything important between 42% and 84% of the width; the left 38% is quiet and dark.
```

## combs

不需要参考图。

```text
Still life: a set of three tortoise-shell hair combs, two side combs and one back comb, with small jewels along the rims, lying in torn plain brown wrapping paper on a dark wooden table. Lamplight glows amber through the shell. The combs are in the right half (50–85% of the width, 30–70% of the height); the left side is plain dark table.
```
