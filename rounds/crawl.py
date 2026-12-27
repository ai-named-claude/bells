"""Read song articles on Wikipedia, one page a second, and keep the scores in them (LilyPond text with words).
usage: crawl.py lists | pages     (ordinary /wiki/ pages only, as robots.txt and the robot policy ask)"""
import gzip, html, http.client, json, os, re, sys, time, urllib.parse as up
D = "data/wiki/"
UA = "folk-tune-reader/0.1 (small research script, one page at a time)"
CATS = {"en": """Rounds_(music) Canons_(music) English_folk_songs Scottish_folk_songs Irish_folk_songs Welsh_folk_songs American_folk_songs
 English_children's_songs American_children's_songs Scottish_children's_songs Irish_children's_songs Traditional_children's_songs English_nursery_rhymes American_nursery_rhymes
 Sea_shanties Christmas_carols African-American_spiritual_songs Australian_folk_songs Canadian_folk_songs German_folk_songs German_children's_songs French_folk_songs
 French_children's_songs Dutch_folk_songs Swedish_folk_songs Danish_folk_songs Norwegian_folk_songs Finnish_folk_songs Polish_folk_songs Czech_folk_songs Hungarian_folk_songs
 Russian_folk_songs Italian_folk_songs Spanish_folk_songs Lullabies Drinking_songs National_anthems Child_Ballads Manx_folk_songs Quodlibets Singing_games Shaker_music Jewish_folk_songs
 Hebrew-language_songs Yiddish-language_songs Israeli_folk_songs Lithuanian_folk_songs Estonian_folk_songs Ukrainian_folk_songs Slovak_folk_songs Austrian_folk_songs Swiss_folk_songs Latin-language_Christian_hymns
 Songs_about_sheep Songs_of_the_American_Civil_War Minstrel_songs Songs_written_by_Stephen_Foster""".split(),
 "de": """Volkslied Kinderlied Weihnachtslied Kanon_(Musik) Kanon Wiegenlied Studentenlied Seemannslied Wanderlied Trinklied Soldatenlied Bergmannslied Volksliedgut Volksballade
 Frühlingslied Abendlied Spiritual Shanty Nationalhymne Martinslied Tanzlied Arbeiterlied Liebeslied Jagdlied Neujahrslied""".split()}
MORE = {"fr": "Chanson_enfantine Chanson_enfantine_en_français Chanson_populaire_française Chanson_traditionnelle Berceuse Chant_de_marins Canon_(musique) Chant_de_Noël Chanson_à_boire".split(),
 "nl": "Kinderlied Volkslied Volksliedje Sinterklaaslied Kerstlied Canon_(muziek) Nederlands_lied".split(), "sv": "Barnvisor Svenska_folkvisor Folkvisor Svenska_barnvisor Julsånger Luciasånger Dryckesvisor Snapsvisor".split(),
 "da": "Børnesange Folkesange Danske_sange Julesange Sange_fra_Danmark".split(), "no": "Barnesanger Folkeviser Norske_barnesanger Julesanger Norske_folkeviser".split(), "es": "Canciones_infantiles Villancicos Canciones_populares_de_España Nanas Canciones_folclóricas".split(),
 "it": "Canzoni_popolari_italiane Brani_musicali_per_bambini Canzoni_per_bambini Canti_natalizi Filastrocche Ninne_nanne Canti_alpini Brani_musicali_popolari".split(), "pt": "Canções_infantis Cantigas_de_roda Canções_de_Natal".split(),
 "pl": "Polskie_pieśni_ludowe Piosenki_dziecięce Polskie_kolędy Polskie_piosenki_dziecięce Kolędy".split(), "cs": "Lidové_písně České_lidové_písně Písně_pro_děti Koledy České_koledy".split(), "fi": "Kansanlaulut Lastenlaulut Suomalaiset_kansanlaulut Joululaulut".split(),
 "hu": "Magyar_népdalok Népdalok Gyermekdalok Magyar_népszerű_dalok Karácsonyi_dalok".split(), "eo": "Popolkantoj Infankantoj Kantoj_en_Esperanto".split(), "ca": "Cançons_infantils Cançons_tradicionals_catalanes Cançons_en_català Nadales Cançons_infantils_en_català".split(), "als": "Volkslied".split(), "nds": ["Leed"]}
CATS.update(MORE)
PRE = {"en": "Category:", "de": "Kategorie:", "fr": "Catégorie:", "nl": "Categorie:", "sv": "Kategori:", "da": "Kategori:", "no": "Kategori:", "es": "Categoría:", "it": "Categoria:", "pt": "Categoria:", "pl": "Kategoria:", "cs": "Kategorie:", "fi": "Luokka:", "hu": "Kategória:", "eo": "Kategorio:", "ca": "Categoria:", "als": "Kategorie:", "nds": "Kategorie:"}
conn = {}
pause = [1.0]          # seconds before each page; grows by half each time the server says 429


def get(host, path):
    for tries in range(4):
        time.sleep(pause[0] if tries == 0 else 5 * tries)
        try:
            c = conn.get(host) or http.client.HTTPSConnection(host, timeout=40)
            conn[host] = c
            c.request("GET", path, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
            r = c.getresponse(); b = r.read()
            if r.status in (301, 302):
                loc = up.urljoin("https://" + host + path, r.headers["Location"]); u = up.urlparse(loc)
                if u.netloc != host:
                    return 0, ""
                path = u.path; continue
            if r.status == 429 or r.status >= 500:
                pause[0] *= 1.5
                w = max(5, int(r.headers.get("Retry-After") or 60)); print("wait", r.status, w, flush=True); time.sleep(w); continue
            if r.headers.get("Content-Encoding") == "gzip":
                b = gzip.decompress(b)
            return r.status, b.decode("utf-8", "replace")
        except (OSError, http.client.HTTPException) as e:
            print("again", type(e).__name__, path, flush=True); conn.pop(host, None)
    return -1, ""


def members(lang, cat):
    host, out, frm = lang + ".wikipedia.org", [], None
    path = "/wiki/" + up.quote(PRE[lang] + cat, safe="/:,()'!*._-")
    st, s = get(host, path)
    m = re.search(r'id="mw-pages"', s)
    t = s[m.start():] if m else ""
    out = [up.unquote(html.unescape(x)) for x in re.findall(r'<li><a href="/wiki/([^"]+)"', t)]
    sub = [up.unquote(html.unescape(x)) for x in re.findall(r'class="CategoryTreeItem">.*?href="/wiki/([^"]+)"', s)]
    return st, out, sub, "pagefrom" in t


if __name__ == "__main__":
    if sys.argv[1] == "lists":
        res = json.load(open(D + "lists.json")) if len(sys.argv) > 2 else {}
        for lang in (sys.argv[2].split(",") if len(sys.argv) > 2 else CATS):
            for c in CATS[lang]:
                st, a, sub, more = members(lang, c)
                res[lang + ":" + c] = a
                print(lang, c, st, len(a), "MORE" if more else "", "sub", [x.split(":", 1)[-1] for x in sub][:14], flush=True)
            now = json.load(open(D + "lists.json")) if len(sys.argv) > 2 else {}; now.update((k, v) for k, v in res.items() if k.split(":")[0] == lang or k not in now)      # another reader may have added languages
            json.dump(now, open(D + "lists.tmp" + lang, "w"), ensure_ascii=False); os.replace(D + "lists.tmp" + lang, D + "lists.json")
    else:
        lists = json.load(open(D + "lists.json")); skip = set(json.load(open(D + "skip.json"))) if os.path.exists(D + "skip.json") else set()
        todo, cats = [], {}
        for k, a in lists.items():
            if k in skip:
                continue
            for x in a:
                if ":" in x and " " not in x and "_" not in x.split(":")[0] and not x.split(":", 1)[1].startswith("_"):      # "Category:..", "Portal:.." and the like
                    continue
                q = (k.split(":")[0], x)
                if q not in cats:
                    todo.append(q); cats[q] = []
                cats[q].append(k)
        lang, i, n = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])      # share the list: reader i of n for this language
        todo = [q for q in todo if q[0] == lang][i::n]
        name = D + "pages-%s-%d.jsonl" % (lang, i)
        import glob
        done = {tuple(json.loads(l)["page"]) for f in glob.glob(D + "pages-*.jsonl") for l in open(f) if l.endswith("\n")}
        print(len(todo), "pages,", len(done), "done", flush=True)
        out = open(name, "a"); n = k = 0
        seen = {}                                  # list -> pages read, pages with a score: a list that yields next to nothing is left alone
        for f in glob.glob(D + "pages-*.jsonl"):
            for l in open(f):
                if l.endswith("\n"):
                    d = json.loads(l)
                    for c in d["cats"]:
                        a = seen.setdefault(c, [0, 0]); a[0] += 1; a[1] += bool(d["scores"])
        poor = lambda c: c in seen and seen[c][0] >= 20 and seen[c][1] < .06 * seen[c][0]
        for q in todo:
            if q in done or all(poor(c) for c in cats[q]):
                continue
            st, s = get(q[0] + ".wikipedia.org", "/wiki/" + up.quote(q[1], safe="/:,()'!*._-"))
            sc = []
            for m in re.finditer(r'<div class="mw-ext-score[^>]*?data-mw-midi="([^"]*)"[^>]*?data-mw=(\'[^\']*\'|"[^"]*")', s):
                sc.append([m.group(1), json.loads(html.unescape(m.group(2)[1:-1]))["body"]["extsrc"]])
            nscore = s.count('<div class="mw-ext-score')
            cc = [html.unescape(x) for x in re.findall(r'title="(?:%s)([^"]+)"' % "|".join(sorted(set(PRE.values()))) , s)]
            out.write(json.dumps(dict(page=q, status=st, cats=cats[q], allcats=cc, nscore=nscore, scores=sc), ensure_ascii=False) + "\n"); out.flush()
            n += 1; k += bool(sc)
            for c in cats[q]:
                a = seen.setdefault(c, [0, 0]); a[0] += 1; a[1] += bool(sc)
            if n % 100 == 0:
                print(n, "read,", k, "with scores", flush=True)
        print("END", n, "read,", k, "with scores", flush=True)
