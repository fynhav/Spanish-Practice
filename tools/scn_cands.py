#!/usr/bin/env python3
"""Wikimedia Commons photos for the Scenarios words, picked by eye.

  python3 tools/scn_cands.py            # candidates: up to 8 thumbnails per word -> cand/ + tools/cands.json
  python3 tools/scn_cands.py --only "la-mesa la-silla"          # only these words; other words' candidates are kept
  python3 tools/scn_cands.py --add --only "la-mochila"          # more candidates for a word, numbered after the existing ones
  python3 tools/scn_cands.py --pick                            # download the one chosen per word in tools/scn_picks.json ({"la-mesa": 3, ...}) -> img/scn/

Photos are shown as squares. If the middle crop would cut the subject off, set its position in tools/scn_focus.json
({"el-piolet": "50% 0%"}) and run --pick again.

Every photo keeps its author and licence in img/scn/manifest.json so the app can credit it.
"""
import hashlib, html, json, os, re, shutil, subprocess, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "img", "scn"); CAND = os.path.join(ROOT, "cand")
Q = {
 "la-mesa": ["restaurant table", "dining table wooden"], "la-silla": ["wooden chair", "chair furniture"],
 "el-camarero": ["waiter restaurant", "waiter serving"], "la-carta": ["restaurant menu", "menu held restaurant"],
 "la-reserva": ["reserved sign table", "reservado table sign"], "la-cuenta": ["restaurant bill receipt", "paying bill restaurant"],
 "la-propina": ["tip jar", "restaurant tip coins bill"], "el-plato": ["empty white plate", "dinner plate table setting"],
 "el-vaso": ["drinking glass tumbler", "glass of water"], "la-copa": ["wine glass", "empty wine glass"],
 "el-tenedor": ["dinner fork", "fork isolated"], "el-cuchillo": ["table knife", "knife cutlery"],
 "la-cuchara": ["spoon", "tablespoon cutlery"], "la-servilleta": ["napkin folded", "paper napkin"],
 "el-agua": ["glass of water", "water pouring glass"], "la-cerveza": ["glass of beer", "beer glass pint"],
 "el-vino": ["glass of red wine", "wine glass red"], "el-cafe": ["cup of coffee", "coffee cup saucer"],
 "el-zumo": ["glass orange juice", "orange juice"], "el-pan": ["bread loaf bakery", "sliced bread"],
 "la-ensalada": ["green salad bowl", "salad"], "la-sopa": ["bowl of soup", "vegetable soup"],
 "la-carne": ["steak plate", "grilled meat"], "el-pollo": ["roast chicken", "grilled chicken"],
 "el-pescado": ["grilled fish plate", "fish dish"], "el-arroz": ["rice dish", "bowl of rice"],
 "las-patatas": ["potatoes", "french fries"], "las-verduras": ["mixed fresh vegetables", "vegetables basket carrots tomatoes"],
 "el-queso": ["cheese wheel", "cheese slices"], "el-huevo": ["fried egg", "egg"],
 "el-postre": ["dessert", "dessert cake plate"], "el-helado": ["ice cream cone", "ice cream"],
 "picante": ["red chili pepper", "chilli peppers pods"], "vegetariano": ["vegetarian food", "vegetable dish plate"],
 # Huayna Potosi pack
 "los-crampones": ["crampons", "mountaineering crampons pair", "steel crampon white background"],
 "el-piolet": ["ice axe mountaineering", "ice axe isolated", "piolet", "ice axe white background", "mountaineering ice axe snow"],
 "el-arnes": ["climbing harness", "climbing harness isolated"],
 "el-casco": ["climbing helmet", "mountaineering helmet"],
 "las-botas": ["mountaineering boots", "plastic mountaineering boots pair", "hiking boots pair"],
 "las-polainas": ["gaiters mountaineering", "hiking gaiters"],
 "los-guantes": ["winter gloves pair", "mountaineering gloves", "ski gloves", "pair of gloves", "ski gloves", "mittens pair"],
 "el-gorro": ["knit cap beanie", "woolly hat", "wool beanie hat"],
 "las-gafas-de-sol": ["sunglasses", "glacier glasses sunglasses", "sunglasses white background", "pair of sunglasses isolated"],
 "la-linterna-frontal": ["headlamp", "head torch Petzl"],
 "la-mochila": ["hiking backpack", "mountaineering rucksack", "backpack white background", "rucksack isolated", "hiking backpack product"],
 "la-cuerda": ["climbing rope coil", "climbing rope", "coiled climbing rope", "coil of rope", "climbing rope coiled"],
 "la-chaqueta-de-plumas": ["down jacket", "puffer down jacket", "down parka"],
 "la-montana": ["Huayna Potosi", "Cordillera Real Bolivia mountain", "snowy mountain peak"],
 "la-cumbre": ["Huayna Potosi summit", "mountain summit climbers snow", "summit ridge Huayna Potosi"],
 "el-glaciar": ["Huayna Potosi glacier", "Cordillera Real glacier Bolivia", "mountain glacier"],
 "la-nieve": ["fresh snow", "snow covered ground", "deep snow", "snowdrift", "snow surface close-up", "deep powder snow"],
 "la-grieta": ["glacier crevasse", "crevasse mountaineering"],
 "el-campamento": ["Huayna Potosi high camp", "mountaineering base camp tents snow", "Campo Alto Huayna Potosi", "tents on snow expedition", "mountain camp tents glacier"],
 "el-refugio": ["Huayna Potosi refugio", "mountain hut Bolivia", "mountain hut snow", "alpine hut snow", "Refugio Huayna Potosi", "mountain refuge Andes"],
 "la-pendiente": ["steep snow slope climbers", "Huayna Potosi slope", "snow slope mountain", "steep snow slope", "snow couloir climbers"],
 "el-viento": ["wind blowing snow mountain", "blowing snow summit", "windsock strong wind", "windsock strong wind", "spindrift ridge wind", "umbrella strong wind"],
 "el-peligro": ["danger crevasses sign", "avalanche danger sign", "danger warning sign mountain"],
 "el-soroche": ["altitude sickness", "oxygen altitude sickness mountain", "soroche"],
 "el-dolor-de-cabeza": ["headache", "person holding head headache"],
 "el-mareo": ["dizziness", "dizzy person", "vertigo dizziness person", "feeling dizzy"],
 "las-nauseas": ["nausea", "nauseous person", "vomiting person", "seasick passenger"],
 "el-cansancio": ["exhausted mountaineer", "tired hiker resting", "fatigue exhausted person", "exhausted climber", "yawning tired", "exhausted runner"],
 "el-frio": ["frost beard mountaineer cold", "thermometer minus snow", "freezing cold person winter", "frost beard face", "icicles frozen winter", "frozen eyelashes"],
 "la-sed": ["thirsty drinking water hiker", "thirst"],
 "el-mate-de-coca": ["mate de coca", "coca tea cup Bolivia", "coca leaf tea"],
 "la-altura": ["Huayna Potosi from El Alto", "altitude sign metres summit", "above the clouds mountain climber"],
 "subir": ["climbers ascending snow slope", "mountaineers climbing up glacier", "Huayna Potosi climbers", "mountaineers ascending", "climbers ascending glacier", "climbing steep snow"],
 "bajar": ["climbers descending snow slope", "hiker descending mountain"],
 "caminar": ["hiker walking trail", "mountaineers walking glacier"],
 "seguir": ["roped climbers glacier", "rope team glacier mountaineering"],
 "parar": ["stop hand gesture", "hand stop sign gesture", "stop hand palm", "police officer stop hand signal"],
 "esperar": ["person waiting bench", "hiker waiting"],
 "descansar": ["climber resting on rock", "hiker resting mountain"],
 "respirar": ["deep breathing fresh air", "breath vapour cold air", "breath condensation cold", "exhaling cold air", "breathing exercise outdoors"],
 "beber": ["hiker drinking water bottle", "drinking from water bottle"],
 "comer": ["eating sandwich", "hiker eating", "person eating food"],
 "agarrar": ["hand gripping rope", "hands holding rope", "hand holding rope", "hands gripping rope", "hand grabbing rope"],
 "tirar": ["pulling rope", "tug of war rope", "tug of war children", "pulling a rope", "man pulling rope"],
 "clavar": ["ice axe planted in snow", "ice axe in snow", "ice axe stuck in snow", "ice axe snow summit"],
 "pisar": ["boot footprint snow", "crampons stepping ice", "boot stepping snow", "boot stepping snow", "crampons walking ice", "footstep snow boot"],
 "apurarse": ["running late hurry", "person running in a hurry"],
 "abrigarse": ["bundled up winter clothes", "putting on jacket cold", "bundled up cold scarf", "zipping up jacket", "child winter clothing bundled"],
 "la-madrugada": ["mountaineers headlamps night climb", "headlamps night snow climbing", "Huayna Potosi night", "headlamps night hikers", "night climbing headlamp", "climbers night snow"],
 "el-amanecer": ["Huayna Potosi sunrise", "sunrise mountains Bolivia", "sunrise above clouds mountain"],
 "el-desayuno": ["breakfast Bolivia", "mountain hut breakfast", "breakfast table bread coffee"],
 "la-cena": ["mountain hut dinner", "dinner Bolivia soup", "dinner plate meal evening"],
 "la-salida": ["mountaineers starting night headlamp", "trailhead start hikers", "exit sign"],
 "el-descanso": ["hikers taking a break", "mountaineers break snow rest"],
 "el-clima": ["mountain weather clouds", "storm clouds over mountain", "weather station mountain", "storm clouds mountain", "lenticular cloud mountain", "thunderstorm mountains"],
 "la-hora": ["wristwatch", "alarm clock", "clock face"]}
# public domain, CC0, CC BY and CC BY-SA only (no NC / ND)
LICENCE = re.compile(r"(?i)^(public domain$|cc0|cc by(-sa)?( [\d.]+( [a-z]{2})?)?$)")
def get(url):
    for k in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "practica-diaria/1.0 (language learning app)"}), timeout=40).read()
        except Exception as e:
            if k == 4: raise
            time.sleep(25 if "429" in str(e) else 3)
SIDE = 264  # the app shows pictures at 132 px at most, so this is sharp enough and keeps the offline download small
def shrink(path):
    # scale the short side down to SIDE with sips (built into macOS); never scales up
    if not shutil.which("sips"): return
    info = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True, check=True).stdout
    w, h = [int(x) for x in re.findall(r"pixel(?:Width|Height): (\d+)", info)]
    if min(w, h) > SIDE: subprocess.run(["sips", "--resampleWidth" if w <= h else "--resampleHeight", str(SIDE), "-s", "formatOptions", "60", path], capture_output=True, check=True)
def search(q):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
        "gsrsearch": q + " filetype:bitmap", "gsrlimit": 14, "prop": "imageinfo", "iiprop": "url|mime|size|extmetadata", "iiurlwidth": 340,
        "iiextmetadatafilter": "Artist|LicenseShortName|ImageDescription"})
    pages = (json.loads(get(u)).get("query") or {}).get("pages") or {}
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 500 or not ii.get("thumburl"): continue
        md = ii.get("extmetadata") or {}
        clean = lambda k: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", (md.get(k) or {}).get("value", "")))).strip()
        if not LICENCE.match(clean("LicenseShortName")): continue
        out.append({"t": p["title"], "thumb": ii["thumburl"], "page": ii.get("descriptionurl", ""), "by": clean("Artist")[:80], "lic": clean("LicenseShortName"), "w": ii["width"], "h": ii["height"]})
    return out
if "--pick" in sys.argv:
    cands = json.load(open(os.path.join(ROOT, "tools", "cands.json"), encoding="utf8"))
    picks = json.load(open(os.path.join(ROOT, "tools", "scn_picks.json"), encoding="utf8"))
    os.makedirs(OUT, exist_ok=True); mp = os.path.join(OUT, "manifest.json")
    man = json.load(open(mp, encoding="utf8")) if os.path.exists(mp) else {}
    fp = os.path.join(ROOT, "tools", "scn_focus.json")
    focus = json.load(open(fp, encoding="utf8")) if os.path.exists(fp) else {}
    for slug, i in picks.items():
        c = cands[slug][i]; path = os.path.join(OUT, slug + ".jpg")
        # a photo that is already there from the same source is left as it is
        if not (os.path.exists(path) and man.get(slug, {}).get("u") == c["page"]):
            if not LICENCE.match(c["lic"]): sys.exit("licence not allowed: %s %s %s" % (slug, i, c["lic"]))
            open(path, "wb").write(get(c["thumb"]))
            man[slug] = {"f": slug + ".jpg", "by": c["by"], "u": c["page"], "s": "Wikimedia Commons", "l": c["lic"]}
            print("picked", slug, i, c["t"]); time.sleep(0.5)
        if slug in focus: man[slug]["p"] = focus[slug]
        else: man[slug].pop("p", None)
    # every photo, however it got here: keep it small, and version it so phones re-download one that changed
    for m in man.values():
        path = os.path.join(OUT, m["f"]); shrink(path)
        m["v"] = hashlib.md5(open(path, "rb").read()).hexdigest()[:8]
    json.dump(man, open(mp, "w", encoding="utf8"), ensure_ascii=False, indent=1)
else:
    os.makedirs(CAND, exist_ok=True)
    only = sys.argv[sys.argv.index("--only") + 1].split() if "--only" in sys.argv else None
    cp = os.path.join(ROOT, "tools", "cands.json"); allc = json.load(open(cp, encoding="utf8")) if only and os.path.exists(cp) else {}
    add = "--add" in sys.argv
    for slug, qs in Q.items():
        if only and slug not in only: continue
        old = allc.get(slug, []) if add else []
        seen, lst = {c["t"] for c in old}, []
        for q in qs:
            time.sleep(1.5)
            try:
                found = 0
                for c in search(q):
                    if (not add or found < 4) and c["t"] not in seen and not re.search(r"\.(svg|tif)|logo|icon|diagram|map|poster|painting|drawing", c["t"], re.I): seen.add(c["t"]); lst.append(c); found += 1
            except Exception as e: print("search failed", slug, q, e)
            time.sleep(0.5)
        lst = old + lst[:16 if add else 8]; allc[slug] = lst
        for i, c in list(enumerate(lst))[len(old):]:
            try: open(os.path.join(CAND, "%s_%d.jpg" % (slug, i)), "wb").write(get(c["thumb"])); time.sleep(0.3)
            except Exception as e: print("thumb failed", slug, i, e)
        print(slug, len(lst))
    json.dump(allc, open(os.path.join(ROOT, "tools", "cands.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
