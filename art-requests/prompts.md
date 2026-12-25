# 生图提示词

每段提示词后面都接上这段统一风格：

```text
Oil painting on canvas, New York around 1905, quiet realism, soft natural light, muted unified palette, gentle visible brushwork, restrained and intimate, like a fine illustrated edition of a classic story. No text, no signature, no frame, no heavy makeup, not a photo, not 3D, not anime.
```

画幅 16:9，至少 1920×1080。工具只能出 3:2 时，上下留余量再裁。用什么工具都行，但不要用另外计费的接口，除非仓库主人同意。

## della-bright

三个候选用同一段提示词，只让长相不同。

```text
Close head-and-shoulders portrait, 16:9 wide canvas. Della: a lovely slim young woman in her early twenties, soft oval face, large clear bright eyes, natural soft eyebrows, clean luminous skin with faintly pink cheeks, tender expression with a hint of spirit, worn cream high-collared blouse, long chestnut hair loosely pinned up with a few strands by the ears, the faintest beginning of a smile, looking at us, three-quarter view facing left. Her head is right of centre (face centred at about 58% of the width); the left 40% is a plain dark olive-brown wall. Cool winter window light from the left.
```

## della-short

用 della-bright 作为底图改图。

```text
Edit the given painting. Change only the hair: her chestnut hair now cropped into short soft curls close to the head, ears and neck visible, no long hair, no bun. The cut is charming and boyish, not messy. Keep the face, eyes, expression, collar, background, light and framing exactly unchanged.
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

## della-window

参考图：新的 della-bright。

```text
Della: a lovely slim young woman in her early twenties, soft oval face, large clear bright eyes, natural soft eyebrows, clean luminous skin with faintly pink cheeks, tender expression with a hint of spirit, worn cream high-collared blouse, long chestnut hair pinned up, standing at a tall window with thin worn curtains in a poor furnished flat, looking out sideways, one hand on the window frame. Flat grey winter daylight on half her face, almost colourless. She stands right of centre (about 62% of the width); the left 40% is a plain dim wall. Outside only a blurred grey wall and fence.
```

## cascade

参考图：新的 della-bright。

```text
Della: a lovely slim young woman in her early twenties, soft oval face, large clear bright eyes, natural soft eyebrows, clean luminous skin with faintly pink cheeks, tender expression with a hint of spirit, worn cream high-collared blouse, seen from behind and slightly from the side with a little of her profile, fully dressed in blouse and long brown skirt, her chestnut hair let down in one smooth heavy fall reaching below her knees like a garment. Warm copper and gold side light, dim room. She stands right of centre (about 62% of the width); the left 40% is quiet darkness. The hair is calm, not flying.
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

## della-count

参考图：新的 della-bright。

```text
Della: a lovely slim young woman in her early twenties, soft oval face, large clear bright eyes, natural soft eyebrows, clean luminous skin with faintly pink cheeks, tender expression with a hint of spirit, worn cream high-collared blouse, long chestnut hair pinned up, sits at a bare wooden table, cheek on her fist, looking down at a very small heap of coins (only a few dim dots). Cold winter light. She is right of centre (about 62% of the width); the left 40% is quiet and dark.
```

## jim-door

参考图：jim-face。

```text
Jim: a slim serious clean-shaven man of twenty-two with a narrow face and dark curly hair (use reference jim-face.png) has just stepped in at the door of a poor flat and stopped still. Thin old dark overcoat with snow on the shoulders, hat in his bare hand, looking straight ahead, his expression unreadable, not angry. He stands left of centre (face at about 36% of the width, 32% of the height); the right half is a dim plain hallway wall.
```

## combs

不需要参考图。

```text
Still life: a set of three tortoise-shell hair combs, two side combs and one back comb, with small jewels along the rims, lying in torn plain brown wrapping paper on a dark wooden table. Lamplight glows amber through the shell. The combs are in the right half (50–85% of the width, 30–70% of the height); the left side is plain dark table.
```
