"""Pairs of songs from two languages with the same subject: every fit above a low limit, with both measures"""
import json, re, sys, collections
from songs import T, MIN, laid, chordfit, R
SUB = dict(fire=r"\bfire|\bfeu\b|pompier|feuer|\btűz|\btüz|gyertya|kerze|chandelle|candle|\bbrennt|\bbrennen|\bbrûl|\beld\b|\bvuur|\bfuego|\bboiled|\bkemence|\boven\b|\bofen\b", wedding=r"wedding|hochzeit|\bmarier|\bmariage|\bnoce|bryllup|bröllop|\bmarr(y|ied)|\besküv|\blakodal|\bmatka|\bmennyas", train=r"\btrain|\beisebahn|\beisenbahn|\bgőzös|\bboncuk|\bmotorrad", lost=r"\blost\b|verlor|\bperdu|elveszt", rain=r"\brain|regn|pluie|pleut|lluvia|llueve|pioggia|\bpiove|deszcz|\bprší|\bsataa|\beső\b|\besik\b", bridge=r"\bbridge|\bpont\b|brück|\bbrug|\bponte\b|\bpuente|\bbro\b|\bmost\b", cock=r"\bcock\b|rooster|\bhahn|\bcoq\b|\bhaan|\btupp|\bgallo\b|\bhane", hen=r"\bhens?\b|chicken|hühner|huhn|\bpoule|\bhøne|\bhöna|gallina|pollito|\bkip\b",
 sheep=r"\bsheep|\blamb|\bschaf|schäf|mouton|agneau|berg[eè]r|schaap|\blam\b|\bfår\b|\blamm|pecora|oveja|\bovce", horse=r"\bhorse|\bpony\b|pferd|\bross\b|cheval|\bpaard|\bhäst|\bhest|cavallo|caballo|\bkoni|\blovam|\bló\b|\blov", sleep=r"\bsleep|slumber|lullab|\bschlaf|\bdors\b|\bdodo\b|\bdormi|\bslaap|\bsov\b|\bnanna|duérm|\bnynej",
 cat=r"\bcats?\b|kitt|katze|\bchat\b|\bkat\b|\bkatt|\bgatto|\bgato\b", mouse=r"\bmouse|\bmice|\bmaus|mäus|souris|\bmuis|\bmus\b|ratón|\brat\b", fox=r"\bfox|\bfuchs|renard|\brev\b|\bräv", goose=r"\bgoose|\bgans\b|gänse|\boies?\b|\bgåse|\bgås|\bduck|\bente|canard|\beend|\banka|\bkacsa|\blib(a|ám|ák)",
 bee=r"\bbees?\b|\bbien|biene|abeille|\bspin|\bspider|spinne|araignée|snail|schneck|escargot|\bfly\b|flieg|mouche|beetle|käfer", bird=r"\bbirds?\b|vogel|vögl|oiseau|\bfågel|\bfugl|uccell|\bptak|cuckoo|kuckuck|coucou|lark\b|lerche|alouette|nightingale|nachtigall|rossignol|\bfink\b|sparrow|\bmadár|\bpinty|чижик|\bgalamb|páromat",
 sailor=r"\bhajó|\bcsónak|sailor|\bship|\bboat|\bschiff|matros|navire|bateau|marin\b|\bbåt|\bskib|\bschip|barca|\bbarco", mill=r"\bmill|\bmühl|müller|moulin|meunier|\bmolen|\bkvarn|molino", rose=r"\broses?\b|röslein|\brosen\b|\broos", drink=r"\bbeer\b|\bwine\b|whisk|\bbier\b|\bwein\b|\bvin\b|\bboire|trink|drunken|\bøl\b", moon=r"\bmoon|\bmond\b|\blune\b|\bmaan\b|\bmåne|\bluna\b|\bstars?\b|\bstern|étoile|\bstjern",
 spring=r"\bspring\b|\bmay\b|frühling|\bmai\b|\blenz|printemps|\blente|\bvår|\bforår", winter=r"\bwinter|\bsnow|schnee|\bneige|hiver|\bsne\b|\bsnö|\bsneeuw", walk=r"\bwander|\bmarche|\bmarching|\bwalk", dance=r"\bdanc|\btanz|\bdans|\bbaila|\bdanser", clock=r"\bclock|\buhr\b|horloge|\bbell|glock|cloche|\bklok|klock", bread=r"\bbread|\bbake|\bback|kuchen|\bcake|\bbuns?\b|galette|\bpain\b|\bpie\b|brot\b",
 soldier=r"soldier|soldat|\bking\b|\bkönig|\broi\b|\bkung\b|\bkonge", farewell=r"\bfarewell|adieu|\bade\b|goodbye|\bleaving|\babschied", girl=r"\bmädchen|\bmädel|\bmaid|\blass\b|\bfille|\bflicka|\bpige|\bmeisje|\bragazza|\bniña")
def lang(t): return t.get("lang", "en")
def main(limit=.2):
    of = collections.defaultdict(set)
    for i, t in T.items():
        if t["src"] != "wikipedia": continue
        x = t["title"] + " " + re.sub(r"- ", "", " ".join(w for _, w in t["words"]))
        for s, r in SUB.items():
            if re.search(r, x, re.I): of[i].add(s)
    best = {}
    for l in open(R + "pairs.tsv"):
        x = l.rstrip("\n").split("\t"); a, b, s = x[6], x[7], float(x[0]); th = of[a] & of[b]
        if s < limit or not th or T[a]["title"] == T[b]["title"] or int(x[10]) / max(1, int(x[11])) > .35 or int(x[3]) / int(x[4]) > .45: continue
        k = tuple(sorted((a, b)))
        if k not in best or best[k][0] < s: best[k] = (s, int(x[2]), int(x[3]) / int(x[4]), int(x[5]), a, b, int(x[8]), int(x[9]), sorted(th))
    for s, c, u, L, a, b, tr, sp, th in sorted(best.values(), reverse=True):
        A, B = T[a], T[b]; sc = 2 ** sp; keys = {((q["tonic"] + z) % 12, q["mode"] in MIN) for q, z in ((A, 0), (B, tr))}
        e = chordfit([laid(A, L * 48), laid(B, L * 48, sc, tr, A["pick"] - B["pick"] * sc)], A, L * 48, keys)
        print("%.2f chords %.2f clash %d unison %.2f beats %3d %-24s %s + %s [%d/%d %+d%s]" % (s, e[0], c, u, L, ",".join(th), a[1:], b[1:], *A["meter"], tr, " half" if sp else ""))
main(float(sys.argv[1]) if len(sys.argv) > 1 else .1)
