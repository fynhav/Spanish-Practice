# Task: real Wikimedia Commons photos for the Huayna Potosí Scenarios pack

Goal: one clear, small photo per Huayna word, shown in the Picture quiz / word cards instead of the line icon. The app already supports this: `scPic()` in `index.html` shows `img/scn/<slug>.jpg` when `img/scn/manifest.json` has the slug, otherwise the line icon. Credits are rendered by `scCredits()`. Pipeline = `tools/scn_cands.py` (search Commons, 8 thumbnails per word into `cand/` and `tools/cands.json`) then `--pick` (download the chosen one per word from `tools/scn_picks.json`). 35 restaurant-pack photos are already done this way; **do not touch those slugs**.

## Steps
1. Add the 56 slugs below to the `Q` dict in `tools/scn_cands.py` (2-3 queries each). Run `python3 tools/scn_cands.py --only "<slugs>"` so existing restaurant candidates are kept.
2. View the thumbnails in `cand/` yourself (contact sheet is fine) and choose the clearest one per word. Write `{"slug": index}` into `tools/scn_picks.json` (add to the existing file, don't replace it).
3. Run `python3 tools/scn_cands.py --pick`. It writes jpgs (~340 px) and appends author + licence to `img/scn/manifest.json`.
4. Bump the service worker cache in `sw.js` (`practica-vNNN` -> next), make sure new `img/scn/*.jpg` are precached/cached offline the same way as the restaurant photos, commit and push.
5. Verify programmatically: every picked slug has a file and a manifest entry; every manifest licence is one of public domain, CC0, CC BY, CC BY-SA; `scSlug()` of each Huayna word matches a file name; total `img/` size stays under ~5 MB; open the Huayna Picture quiz in Playwright and confirm photos load and words without a photo still show the icon.

## Picking rules
- Prefer Huayna Potosí / Cordillera Real / Bolivian photos where they exist (summit, refugio, glacier, camp, coca tea, breakfast, dinner), otherwise generic mountaineering photos.
- Single clear subject, plain background, square-ish crop, no watermark, no text overlays, avoid recognisable faces where an alternative exists.
- Licence: public domain, CC0, CC BY, CC BY-SA only. No NC / ND.
- Gear (crampones, piolet, arnés, casco, botas, polainas, guantes, gorro, gafas, linterna, mochila, cuerda, chaqueta) should show the actual item alone.
- Verbs and states (subir, bajar, seguir, tirar, clavar, pisar, apurarse, esperar, descansar, parar, respirar, mareo, soroche, cansancio, madrugada, etc.) are hard to photograph. Search for a literal scene (e.g. "roped climbers glacier" for seguir, "ice axe planted in snow" for clavar, "climber resting on rock" for descansar). If nothing is clearly readable, **skip that slug** so the line icon stays. A clear icon beats a vague photo. Report the skipped list.

## Slugs (scSlug of the Spanish word)
- `los-crampones` — the crampons
- `el-piolet` — the ice axe
- `el-arnes` — the harness
- `el-casco` — the helmet
- `las-botas` — the boots
- `las-polainas` — the gaiters
- `los-guantes` — the gloves
- `el-gorro` — the warm hat; the beanie
- `las-gafas-de-sol` — the sunglasses
- `la-linterna-frontal` — the headlamp
- `la-mochila` — the backpack
- `la-cuerda` — the rope
- `la-chaqueta-de-plumas` — the down jacket
- `la-montana` — the mountain
- `la-cumbre` — the summit
- `el-glaciar` — the glacier
- `la-nieve` — the snow
- `la-grieta` — the crevasse
- `el-campamento` — the camp
- `el-refugio` — the mountain hut
- `la-pendiente` — the slope
- `el-viento` — the wind
- `el-peligro` — the danger
- `el-soroche` — altitude sickness
- `el-dolor-de-cabeza` — the headache
- `el-mareo` — the dizziness
- `las-nauseas` — the nausea
- `el-cansancio` — the tiredness
- `el-frio` — the cold
- `la-sed` — the thirst
- `el-mate-de-coca` — the coca-leaf tea
- `la-altura` — the altitude; the height
- `subir` — to go up; to climb
- `bajar` — to go down
- `caminar` — to walk
- `seguir` — to follow; to continue
- `parar` — to stop
- `esperar` — to wait
- `descansar` — to rest
- `respirar` — to breathe
- `beber` — to drink
- `comer` — to eat
- `agarrar` — to grab; to hold
- `tirar` — to pull
- `clavar` — to plant; to stick in
- `pisar` — to step on
- `apurarse` — to hurry
- `abrigarse` — to wrap up warm
- `la-madrugada` — the early hours
- `el-amanecer` — the sunrise; dawn
- `el-desayuno` — breakfast
- `la-cena` — dinner
- `la-salida` — the departure; the start
- `el-descanso` — the break
- `el-clima` — the weather
- `la-hora` — the hour; the time

## Constraints
- Offline PWA: everything must work without network; keep files small.
- User prefers light/cream UI only, concise summaries. Not yet tested on a real iPhone, say so honestly.
