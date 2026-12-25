"""The art bible and shot list. usage: shots.py <queue dir> name[:seed[,seed..]] ...   (or 'all')"""
import sys,json,os
STYLE="fine art oil painting, 1905 Ashcan school realism, tonalist, dim natural light, soft chiaroscuro, loose visible brushwork, muted low-key earthy palette"
NEG="cartoon, bright saturated colours, flat colours, naive art, photograph, photorealistic, 3d render, cartoon, anime, manga, plastic, modern clothes, text, letters, watermark, signature, picture frame, border, deformed hands, extra fingers, extra limbs, cross-eyed, ugly, blurry, lowres, heavy makeup, lipstick, glamour, cleavage, bare shoulders"
DELLA="slender young woman aged 20, delicate oval face, large hazel eyes, faint freckles, plain faded cream blouse with high buttoned collar"
LONG="very long loose wavy chestnut brown hair"
UP="chestnut brown hair pinned up in a full soft edwardian bun"
SHORT="very short cropped tight curly chestnut hair like a schoolboy, bare neck"
JIM="thin serious young man aged 22, clean-shaven narrow gentle face, dark brown side-parted hair"
W,H=1344,768
S={}
def shot(name,prompt,w=W,h=H,seed=1,neg='',style=STYLE,**k): S[name]=dict(prompt=f"{style}. {prompt}",neg=(neg+', ' if neg else '')+NEG,w=w,h=h,seed=seed,**k)
# I. book
shot('book-window',"empty old wooden writing table in the foreground beside a frosted window at night, snow falling outside over dim tenement roofs, a small brass oil lamp glowing at the right, sprig of holly, wide still life, large empty table top",neg='person, book')
shot('leather',"flat front view of an antique deep green leather book cover filling the whole image, worn grain, ornate gold tooled border along the edges, plain empty centre",w=896,h=1152,neg='person, table, spine')
# II. coins
shot('table-top',"top-down view of a bare dark worn wooden table top, scratches and grain, warm lamplight falling from the upper left, deep shadow in corners",neg='person, objects, cups')
shot('della-count',f"{DELLA}, {UP}, sitting at a bare wooden table looking down sadly at a tiny heap of copper pennies, elbows on the table, cheek resting on her fist, dim cold winter light, half in shadow, medium shot")
shot('della-couch',f"young woman in cream blouse and long brown skirt, {UP}, collapsed face down on a small shabby worn couch weeping, face buried in her folded arms, dim poor room, cold window light, 1905",seed=2)
# III. flat
UN=os.environ.get('MAGI_SCRATCH','./scratch')+'/under/'   # working folder: underpaintings, masks, paintings
shot('flat',"small poor tenement parlour in winter, two tall windows with thin lace curtains, one very narrow tall mirror hanging on the wall between the windows, worn dark red carpet, shabby brown couch at left, small wooden table with a glowing oil lamp, black iron cookstove at right with coffee pot, faded grey-green wallpaper, quiet, humble, empty room",neg='person, people, luxury, chandelier, bookcase, fireplace, framed pictures, ornate furniture, broken, ruined',init=UN+'flat.png',strength=.68,steps=24)
shot('vestibule',"dim narrow vestibule of a poor old tenement building 1905, a dented brass letter-box on the wall and a small electric bell push button beside a small blank white card, peeling green paint, light from a glass door, close view",neg='person')
shot('hug',f"{DELLA}, {UP}, joyfully embracing her husband, a {JIM} in a worn dark overcoat, at the open door of their small flat, her arms thrown around his neck, warm golden lamplight, tender",seed=3)
# IV. window
shot('yard',"a long old grey wooden plank fence running straight across the whole picture from left edge to right edge, seen from a window, snow on top of the fence, behind it a small bleak snowy tenement backyard with one bare tree, backs of brick tenements with clotheslines, monochrome grey, misty snow, flat overcast light",style="oil painting in greys, grisaille, 1906 book illustration, soft loose brushwork, almost no colour",neg='person, cat, animal, colourful, warm')
shot('della-window',f"{DELLA}, {UP}, standing at a tall frosted window with lace curtain, seen in profile, looking out sadly, one hand on the glass, grey cold light on her face, the room behind her dark",seed=2)
# V. glass
shot('della-glass',f"full length front view of a {DELLA}, long dark brown skirt, {UP}, standing upright facing the viewer in a dim poor room, arms at her sides, window light from the left",w=768,h=1344)
shot('della-glass-down',f"full length front view of a {DELLA}, long dark brown skirt, {LONG} falling past her knees over her shoulders, standing upright facing the viewer in a dim poor room, window light from the left",w=768,h=1344)
shot('della-bright',f"close portrait of a {DELLA}, {UP}, pale face, brilliant shining eyes, lips parted, suddenly struck by an idea, facing the viewer, dark background, cool window light from the left",w=1152,h=896)
# VI. possessions
shot('hair',"macro detail of long wavy chestnut brown hair, thick glossy locks and strands of hair falling straight down, shining highlights of copper and gold, hair texture filling the whole image edge to edge, dark warm background",neg='face, person, landscape, river, water, waterfall, forest, trees, rocks')
shot('sheba',"the Queen of Sheba leaning at a tenement window across a narrow brick airshaft, dark-skinned regal queen covered in gold jewels, pearls and emeralds, astonished and envious expression, crates of treasure behind her, humorous storybook scene",style=STYLE.replace('muted low-key earthy palette','rich jewel colours'))
shot('solomon',"old King Solomon with a long white beard and golden crown working as a janitor in a dim tenement basement, holding a broom, chests of gold coins and jewels piled up behind him near a coal furnace, one hand plucking his beard enviously, humorous storybook scene",style=STYLE.replace('muted low-key earthy palette','rich jewel colours'))
# VII. cascade
shot('cascade',f"slender young woman seen from behind, {LONG} hanging loose all the way down her back to below her knees, covering her like a garment, long skirt, standing by a tall window, light glowing through the hair, worn red carpet",w=1344,h=768,neg='face, nude, naked, bare skin')
shot('cascade-tall',f"slender young woman in cream blouse seen from behind, {LONG} hanging loose all the way down her back to below her knees, long brown skirt, standing by a tall window, light glowing on the hair, worn red carpet",w=768,h=1344,neg='nude, naked, bare skin')
shot('della-tear',f"close portrait of a {DELLA}, {UP} coming loose, head bowed, eyes lowered, a single tear on her cheek, soft window light from the side, dark background",w=1152,h=896)
shot('carpet',"top-down close view of a worn threadbare old red turkish carpet, faded pattern, frayed threads, dim light",neg='person')
# VIII. street
shot('street',"wide view of a New York shopping street on Christmas Eve 1905 at blue dusk, row of glowing warm shop windows with garlands and wreaths, gas street lamps, falling snow, horse-drawn carriages, crowds of people in edwardian coats and hats, snowy sidewalk",w=1536,h=640,neg='car, automobile, modern building')
shot('della-street',f"young woman seen from behind in an old brown jacket and old brown hat and long brown skirt hurrying along a snowy sidewalk at dusk, warm light of shop windows, crowd in the distance, 1905",w=896,h=1152)
shot('shop-toys',"looking through a frosted shop window at night into a glowing 1905 Christmas toy shop, wooden horses, dolls, tin soldiers, candles, garlands, snow on the window ledge, seen from the street",neg='person')
# IX. sofronie
shot('stairs-door',"narrow dim wooden staircase going up to a frosted glass door with light behind it, old New York building 1905, blank wooden sign board hanging on the wall, gaslight",w=896,h=1152,neg='person')
shot('sofronie',"half-length portrait of Madame Sofronie, a large heavy middle-aged woman with very white powdered face, cold chilly disdainful expression, black silk dress with jet beads, dark hair piled up, in a dim shop hung with hairpieces and wigs, 1905",w=1024,h=1024)
shot('della-ask',f"{DELLA}, wearing an old brown jacket and old brown felt hat, out of breath, cheeks flushed, hopeful and nervous, looking up, half-length portrait, dim shop doorway",w=1024,h=1024)
shot('shop-hair',f"in a dim hair goods shop 1905 a large pale older woman in black silk stands behind a seated slender young woman and lifts the heavy mass of her {LONG} with one hand, appraising it, young woman looks straight ahead, wigs on stands",w=1344,h=768)
shot('della-quick',f"close portrait of a {DELLA}, {LONG}, old brown jacket, chin lifted, jaw set, determined eyes glistening, dim cold light, dark background",w=1024,h=1024)
shot('shears',"antique iron tailor's shears lying open on a dark wooden counter beside a hand mirror and a tortoise comb, single cold light, still life, deep shadow",neg='person, hand')
shot('lock',"a long cut lock of wavy chestnut brown hair lying across dark wooden floor boards, single beam of light, still life",neg='person, face, hand')
shot('della-shorn',f"{DELLA}, {SHORT}, seen from behind and to the side, bare nape of the neck, head slightly bowed, old brown jacket collar, dim cold light, dark background, quiet",w=1152,h=896)
# X. wings
shot('win-gloves',"1905 gentlemen's outfitters shop window at Christmas, leather gloves, silk scarves, walking sticks, top hats, warm lamps, garland, seen from the street through glass",w=896,h=1152,neg='person')
shot('win-clock',"1905 clockmaker's shop window, many brass clocks and pocket watches hanging, warm lamplight, seen through glass at night",w=896,h=1152,neg='person')
shot('win-books',"1905 bookshop and stationer window at Christmas, leather books, globes, ink stands, pipes, warm lamplight, seen through glass at night",w=896,h=1152,neg='person')
shot('della-shopglow',f"{DELLA}, old brown jacket, old brown hat over {SHORT}, face lit by the warm glow of a jeweller's shop window at night, lips parted in wonder, close portrait, snow falling behind her",w=1152,h=896)
shot('velvet',"folded dark midnight blue velvet cloth on a jeweller's counter, soft light from above, rich folds, empty",neg='person, jewelry, objects')
# XI. seven
shot('irons',"old iron curling tongs heating over a small blue gas flame on a worn stove, dim kitchen, steam, still life, 1905",neg='person, hand')
shot('della-curls',f"{DELLA}, {SHORT}, looking critically and carefully at the viewer as if into a mirror, head slightly tilted, uncertain half smile, warm gaslight, portrait",w=1024,h=1024)
shot('stove',"an old enamel coffee pot steaming beside a black iron frying pan on the back of a small iron stove, warm evening lamplight, humble kitchen, 1905, still life",neg='person')
shot('della-wait',f"{DELLA}, {SHORT}, long brown skirt, sitting on the corner of a small wooden table, hands clasped in her lap, looking anxiously toward a closed door at the right, dim warm lamplight, small poor flat at night, wide shot")
shot('door',"plain old closed wooden apartment door seen from inside a dim room at night, brass knob, thin line of light under the door, warm lamplight on the wallpaper",neg='person')
shot('della-pray',f"close portrait of a {DELLA}, {SHORT}, eyes closed, head bowed, whispering a silent prayer, warm lamplight on one side of the face, dark background",w=1152,h=896)
# XII. jim
shot('jim-door',f"{JIM}, wearing a worn thin dark overcoat dusted with snow, holding his hat, bare hands, standing still just inside an open apartment door, staring straight ahead, dim stairway light behind him, warm lamplight from the room, 1905",w=1152,h=896)
shot('jim-face',f"close portrait of a {JIM}, worn dark overcoat collar and scarf, staring fixedly at the viewer with an unreadable stunned quiet expression, warm lamplight, dark background, 1905",w=1024,h=1024)
shot('della-plead',f"close portrait of a {DELLA}, {SHORT}, looking up earnestly, pleading and hopeful eyes, lips parted speaking, warm lamplight, dark background",w=1024,h=1024)
shot('two-stand',f"in a small lamplit flat at night a {JIM} in a worn overcoat stands facing a slender young woman with {SHORT} in cream blouse and long brown skirt who holds his lapels and looks up at him, tender uncertain moment, 1905")
# XIII. combs
shot('embrace',f"tender embrace, a {JIM} in a worn dark overcoat holding close a slender young woman with {SHORT} in a cream blouse, her head on his shoulder, eyes closed, soft amber lamplight, small flat, 1905")
shot('package',"a small package wrapped in plain brown paper tied with white string lying on a worn wooden table, warm lamplight, still life, close view",neg='person, hand')
shot('combs',"a set of three antique ornamental tortoise shell hair combs with jewelled rims, amber translucent glow, lying on crumpled brown wrapping paper with loose string, warm lamplight, still life, close view",neg='person, hand')
shot('della-weep',f"{DELLA}, {SHORT}, weeping, hands covering her face, a {JIM} in shirtsleeves and vest comforting her with his arm around her shoulders, amber lamplight, 1905")
shot('della-dim',f"close portrait of a {DELLA}, {SHORT}, dim tearful shining eyes and a brave tender smile, looking up, holding something precious against her chest, amber lamplight",w=1024,h=1024)
# XIV. watch
shot('della-eager',f"{DELLA}, {SHORT}, joyful excited, eyes bright, leaning forward and holding out her open palm toward the viewer, warm lamplight, half-length portrait",w=1152,h=896)
shot('jim-couch',f"{JIM}, in white shirtsleeves and dark vest, lying back on a small shabby couch with his hands behind his head, smiling gently and wisely, warm amber lamplight, small poor flat, 1905")
shot('together',f"a {JIM} in shirtsleeves and vest and a slender young woman with {SHORT} in a cream blouse sitting close together on a small shabby couch, her head on his shoulder, quiet, tender, single oil lamp, snow falling outside the window behind them, small poor flat at night, 1905, wide shot")
# XV. magi
shot('magi',"three wise men on camels crossing a vast moonlit desert dune under a deep blue sky full of stars, one great bright star, tiny figures, epic and quiet",style=STYLE.replace('muted low-key earthy palette','deep blue and gold palette'))
shot('outside',"looking at a dark brick tenement building on a snowy night from across the street, one single window glowing warm amber with two small silhouettes of a couple, snow falling, quiet street, deep blue night, starry sky above rooftops",neg='car, crowd')
shot('grocer',"stern old grocer with spectacles and white apron leaning over his counter, arms folded, one eyebrow raised in silent disapproval, shelves of tins and scales behind, 1905 New York shop",w=896,h=1152)
shot('greens',"burly vegetable seller with a moustache and flat cap at his winter street stall of cabbages and potatoes, holding one cabbage and frowning, 1905 New York",w=896,h=1152)
shot('butcher',"big red-faced butcher in a striped apron behind his block, hams and sausages hanging behind him, looking down sceptically, 1905 New York shop",w=896,h=1152)
shot('jacket',"an old worn brown wool jacket and an old brown felt hat with a faded ribbon hanging on a wooden peg on a bare wall, side light, still life",w=896,h=1152,neg='person, face')
shot('stairwell',"looking down a dim old tenement stairwell, wooden banisters turning down flight below flight, a gas light far below, 1905",neg='person')
shot('palm',"close view of a young woman's open palm held out flat, empty hand, warm lamplight, dark background, cream blouse cuff",w=1152,h=896,neg='ring, jewelry, two hands')
shot('walk',"young woman seen from behind walking away, old brown wool jacket, old brown felt hat, long brown skirt, plain flat grey background, full figure, 1905",w=768,h=1344,neg='crowd, buildings')
shot('jim-gentle',f"close portrait of a {JIM}, white shirt, dark vest, soft gentle affectionate smile, warm lamplight, dark background",w=1024,h=1024)
shot('crowd',"row of separate full-length figures walking in profile, solid black paper-cut silhouettes on a plain white background, 1905 new york, gentlemen in top hats and bowler hats and long overcoats, ladies in long skirts with wide feathered hats carrying parcels, a child, a man with a cane, evenly spaced, nothing else",w=1536,h=640,style='antique paper-cut silhouette art, pure black on pure white',neg='grey, colour, ground, shadow, faces, buildings, snow')
# ── the master portrait repainted: same canvas, other hair, other moods ──
SP=os.environ.get('MAGI_SCRATCH','./scratch')
MD=SP+'/out/master-della.png'; MS=SP+'/out/master-short.png'
PORT="close portrait of the same slender young woman, faded cream blouse, dark background, window light from the left"
def re_(name,base,mask,prompt,st,seed=1,**k): shot(name,prompt,w=1152,h=896,seed=seed,init=base,mask=f'{SP}/masks/{mask}.png',strength=st,**k)
re_('della-short',UN+'short.png','short-hair',"fine art oil painting, 1905 realism. portrait of a boyish young woman with very short cropped tight curly dark chestnut hair, small neat head, close-lying ringlets like a schoolboy, bare ear, bare neck, dark background",.70,neg='long hair, bun, updo, ponytail, hat, cap')
re_('short-pass',UN+'short2.png','short-hair',"fine art oil painting, 1905 realism, soft brushwork. portrait of a boyish young woman with very short cropped soft curly chestnut brown hair, small neat head, matte natural curls, bare ear, plain dark wall",.42,neg='golden, blond, metallic, long hair, hat')
re_('bright-tear',MD,'bright-face',f"{PORT}, hair pinned up, crying quietly, red wet eyes brimming with tears, sorrowful, lips pressed",0.65,steps=26,crop=[250,60,890,700]); S['bright-tear'].update(w=896,h=896)
re_('bright-spark',MD,'bright-face',f"{PORT}, hair pinned up, eyes wide open and shining brilliantly, pale cheeks, lips parted, sudden resolve",0.65,steps=26,crop=[250,60,890,700]); S['bright-spark'].update(w=896,h=896)
re_('bright-closed',MD,'bright-eyes',f"{PORT}, eyes gently closed, eyelids down",0.75,steps=26,crop=[250,60,890,700]); S['bright-closed'].update(w=896,h=896)
SP_="close portrait of the same slender young woman with very short cropped curly hair, faded cream blouse, dark background"
for n_,m_,p_,st_ in [('short-plead','bright-face','eyebrows raised, pleading anxious hopeful eyes, lips parted speaking',.58),('short-smile','bright-face','warm hopeful little smile, bright eyes, dimpled cheek',.55),('short-joy','bright-face','laughing with delight, eyes shining wide, joyful open smile with teeth',.62),
  ('short-dim','bright-face','eyes brimming with tears, wet cheeks, brave tender smile through tears',.60),('short-white','bright-face','very pale white face, frightened wide eyes, lips pressed, breath held',.55),('short-tender','bright-face','grave sweet tender loving look, soft eyes, lips slightly parted',.50),('short-closed','bright-eyes','eyes gently closed, eyelids down, lashes',.75)]:
    re_(n_,MS,m_,SP_+', '+p_,st_+.10,steps=26,crop=[250,40,890,680]); S[n_].update(w=896,h=896)
JF=SP+'/out/master-jim.png'
for n_,p_,st_ in [('jim-speak','lips parted speaking softly, gentle apologetic loving eyes, eyebrows slightly raised',.55),('jim-gentle','soft warm affectionate smile, kind eyes, crinkled at the corners',.58)]:
    shot(n_,f'close portrait of the same {JIM}, worn dark overcoat, warm lamplight, dark background, '+p_,w=1024,h=1024,init=JF,mask=SP+'/masks/jim-face.png',strength=st_+.10,steps=26,crop=[230,120,742,632]); S[n_].update(w=896,h=896)
FL=SP+'/out/flat.1.png'
shot('flat-night',"small poor tenement parlour at night, two dark blue night windows with lace curtains and snow, one glowing oil lamp on the small table casting a warm amber circle of light, black iron stove at right with a glowing fire door and a coffee pot, worn dark red carpet, shabby brown couch at left, deep shadows, cosy, humble, empty room",neg='person, people, daylight, luxury, chandelier',init=UN+'flat-night.png',strength=.55,steps=24)
shot('glass-down',f"full length front view of a {DELLA}, long dark brown skirt, {LONG} falling loose over her shoulders far below her waist past her knees, standing upright facing the viewer in a dim poor room, window light from the left",w=768,h=1344,init=SP+'/out/della-glass.1.png',mask=SP+'/masks/glass-hair.png',strength=.92,steps=24,neg='bun, updo, short hair')
for n,j in S.items():
    j.setdefault('steps',20); j.setdefault('warm',.25); j.setdefault('cut',.62)
    if 'slender young woman aged 20' in j['prompt'] and 'init' not in j and SHORT not in j['prompt']: j.update(ref=MD,refw=.55 if j['w']==j['h'] or j['w']<1200 else .4,refend=.7,refbox=[.2,0,.85,1])
    if SHORT in j['prompt'] and 'init' not in j: j.update(ref=MS,refw=.5 if j['w']<1200 else .4,refend=.7,refbox=[.2,0,.85,1])
if __name__=='__main__':
    q=sys.argv[1]; n=len(os.listdir(q)); todo=list(S) if sys.argv[2]=='all' else sys.argv[2:]
    import time
    for i,t in enumerate(todo):
        nm,_,sd=t.partition(':')
        for s in (sd.split(',') if sd else [str(S[nm]['seed'])]):
            j=dict(S[nm],name=f'{nm}.{s}',seed=int(s)); f=f"{q}/{int(time.time()*1000)}-{i:03d}-{s}"; json.dump(j,open(f+'.tmp','w')); os.rename(f+'.tmp',f+'.json')
    print('queued',len(os.listdir(q)))
