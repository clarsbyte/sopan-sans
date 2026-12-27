"""What counts as a swear, what it can mean, and the softer word for each meaning."""

SENSES = ["KEEP", "WOW", "TAG", "VERY", "OOPS", "BANTER", "MAD", "THING"]
K = len(SENSES)

SENSE_HELP = {
    "KEEP": "literal, not a swear: a real animal, food, a name, religion, a medical term",
    "WOW": "exclamation of surprise, disbelief or excitement, aimed at nobody",
    "TAG": "casual filler at the end of a clause, like 'bro' or 'cuy', aimed at nobody",
    "VERY": "intensifier that only makes the word next to it stronger",
    "OOPS": "the speaker is frustrated with themself, a mistake, bad luck or pain",
    "BANTER": "friendly teasing or affection toward a friend, joking mood",
    "MAD": "real anger or an insult aimed at someone",
    "THING": "refers to a thing, stuff, body part, bodily function or sex act",
}

# lemma: ({sense: softer word}, "surface forms"). Senses left out are impossible for that lemma.
# KEEP maps to None: the word is left exactly as typed.
def _t(**kw):
    return kw

ID_ANIMAL = _t(KEEP=None, WOW="astaga|buset|wih", TAG="cuy|bro", VERY="banget|pol", OOPS="aduh|yaelah", BANTER="dasar", MAD="nyebelin|ngeselin")
JERK = _t(MAD="jerk|creep", BANTER="rascal|goofball", WOW="rascal")

LEMMAS = {
    # ---- Indonesian
    "anjing": ({**ID_ANIMAL, "MAD": "gitu"}, "anjing anjg ajg anjeng anying njing jing anj anjig ajig anjink anjenk anjieng enjing njeng nying njink anjim anjgn anjng anjnk asyu"),
    "anjir": (_t(WOW="wih|buset|astaga", TAG="cuy|bro", VERY="banget|pol", OOPS="waduh|aduh", BANTER="cuy", MAD="ih"), "anjir njir jir anjrit anjrot anjer anjay anjai anjas anjy anjyr anjr anjm njay njer njrit njrot bjir bejir bjrot wanjir wanjer wanjay hanjir hanjer anjret"),
    "bangsat": ({**ID_ANIMAL}, "bangsat bgst bangsad bngst bgsd bangsatt bangzat bangcat bangst bngsat bgsat bangke bngke bangkek kampang kampank"),
    "babi": ({**ID_ANIMAL}, "babi babik"),
    "monyet": ({**ID_ANIMAL}, "monyet monyed kunyuk kunyuq beruk baruak bodat celeng monyong"),
    "setan": ({**ID_ANIMAL}, "setan syetan"),
    "kampret": ({**ID_ANIMAL, "WOW": "buset"}, "kampret kamfret kamvret kampretos kupret sompret kacrut kacrot sontoloyo"),
    "asu": ({**ID_ANIMAL, "WOW": "waduh", "TAG": "rek", "VERY": "tenan"}, "asu asw wasu"),
    "kontol": (_t(WOW="astaga", TAG="cuy", VERY="banget", OOPS="aduh", BANTER="dasar", MAD="konyol", THING="anu"), "kontol kntl konthol kontl peler pler jembut jmbt kntol kenti kanjut pelir titit tytyd tytid jembud jmbut lancau telaso tailaso peju pejuh"),
    "memek": (_t(WOW="astaga", TAG="cuy", VERY="banget", OOPS="aduh", BANTER="dasar", MAD="rese", THING="anu"), "memek mmk pantek pukimak kimak puki mmek meki pepek panteq tempik turuk nonok heunceut itil cukimai cukimay cukimak kimek kimai cibai"),
    "tai": (_t(KEEP=None, WOW="astaga", TAG="cuy", VERY="banget", OOPS="aduh", BANTER="payah", MAD="payah", THING="pup"), "tai taik taek tokai telek"),
    "goblok": (_t(BANTER="dodol|polos", MAD="payah", OOPS="ceroboh", THING="aneh"), "goblok goblog gblk goblo tolol tll bego begok goblokk gblog gblg guoblok guoblog goublog koplok geblek gebleg tolil bege ogeb dungu dongo dongok bolot pekok bloon belegug blegug bungul oon tulul"),
    "jancok": (_t(WOW="waduh", TAG="rek", VERY="tenan", OOPS="aduh", BANTER="rek", MAD="dasar"), "jancok jancuk dancok dancuk cok cuk jnck jancik jancug janchok djancok djancuk jiancok jiancuk diancok ancok ancuk njancuk jncok jncuk cokk cuki"),
    "sialan": (_t(WOW="astaga", TAG="cuy", OOPS="aduh", BANTER="dasar", MAD="nyebelin"), "sialan syalan"),
    "bajingan": (_t(WOW="astaga", TAG="cuy", OOPS="aduh", BANTER="dasar", MAD="nyebelin"), "bajingan bajigur brengsek keparat jingan bajingak berengsek brengsex brngsk bedebah jahanam jahannam durjana kehed naskleng"),
    "ngentot": (_t(WOW="astaga", TAG="cuy", VERY="banget", OOPS="aduh", BANTER="dasar", MAD="ngeselin", THING="begituan"), "ngentot ngentod ngntt entot ngewe ewe ngentt ngntot ngentd ngentu kentu kenthu kentot gentot entod ngeue ngewek diewe dientot entotan ewean"),
    "lonte": (_t(BANTER="centil", MAD="nyebelin", THING="centil"), "lonte lont perek jablay lonthe pecun sundal sundala jalang perex bispak"),
    "bacot": (_t(BANTER="berisik", MAD="berisik", THING="omong"), "bacot bct bacod congor cocot cangkem bacotan"),
    "coli": (_t(KEEP=None, THING="begituan"), "coli"),
    # ---- English
    "fuck": (_t(WOW="freak|heck|frick", TAG="freak|dang", VERY="heck", OOPS="shoot|crud|shucks", BANTER="boo", MAD="forget|screw", THING="cuddle"), "fuck fck fuk phuck"),
    "fucking": (_t(WOW="freaking|flipping", VERY="freaking|flipping", OOPS="freaking", BANTER="freaking", MAD="flipping", THING="cuddling"), "fucking fuckin fkn fking fcking motherfucking"),
    "fucked": (_t(OOPS="doomed", MAD="messed", THING="cuddled", WOW="messed"), "fucked"),
    "fucker": (JERK, "fucker motherfucker mofo muthafucka motherfucka"),
    "fuckers": (_t(MAD="jerks", BANTER="rascals", WOW="rascals"), "fuckers motherfuckers"),
    "shit": (_t(WOW="dang|whoa", TAG="dang", VERY="heck", OOPS="shoot|crud|shucks", BANTER="crud", MAD="crud", THING="stuff"), "shit sht shyt"),
    "shitty": (_t(MAD="lousy", OOPS="crummy", THING="crummy", BANTER="crummy"), "shitty"),
    "bullshit": (_t(MAD="nonsense", BANTER="baloney", OOPS="nonsense", THING="nonsense"), "bullshit bullshitting bollocks"),
    "bitch": (_t(KEEP=None, WOW="bestie", TAG="bestie", OOPS="dang", BANTER="bestie|babe", MAD="meanie|jerk", THING="chore|pain"), "bitch biatch bish"),
    "bitches": (_t(KEEP=None, BANTER="besties", MAD="meanies", THING="folks"), "bitches"),
    "bitching": (_t(MAD="whining", BANTER="whining", THING="whining"), "bitching bitchin"),
    "bitchy": (_t(MAD="cranky", BANTER="cranky", OOPS="cranky"), "bitchy"),
    "ass": (_t(VERY="ole", BANTER="butt", MAD="butt", THING="butt", WOW="butt"), "ass arse"),
    "asshole": (_t(MAD="oaf", BANTER="oddball", THING="backside"), "asshole arsehole asshat"),
    "assholes": (_t(MAD="oafs", BANTER="oddballs"), "assholes arseholes"),
    "dumbass": (_t(MAD="dummy", BANTER="goofball", OOPS="dummy"), "dumbass jackass dipshit dumbfuck"),
    "damn": (_t(WOW="dang", TAG="dang", VERY="darn", OOPS="shoot", BANTER="dang", MAD="darn"), "damn dayum"),
    "goddamn": (_t(WOW="golly", VERY="gosh-darn", OOPS="golly", MAD="gosh-darn"), "goddamn"),
    "dammit": (_t(OOPS="shoot", MAD="dangit", WOW="dangit"), "dammit damnit goddammit goddamnit"),
    "hell": (_t(KEEP=None, WOW="heck", VERY="heck", OOPS="heck", BANTER="heck", MAD="heck"), "hell"),
    "dick": (_t(KEEP=None, MAD="jerk", BANTER="goofball", THING="willy"), "dick"),
    "dickhead": (_t(MAD="jerk", BANTER="goofball"), "dickhead wanker twat bellend tosser prick"),
    "cock": (_t(KEEP=None, MAD="jerk", THING="willy"), "cock"),
    "pussy": (_t(KEEP=None, MAD="wimp", BANTER="scaredy-cat", THING="kitty"), "pussy"),
    "cunt": (_t(MAD="jerk", BANTER="rascal", THING="kitty"), "cunt"),
    "bastard": (_t(KEEP=None, MAD="jerk", BANTER="rascal"), "bastard"),
    "bastards": (_t(MAD="jerks", BANTER="rascals"), "bastards cunts dickheads wankers"),
    "piss": (_t(MAD="tick", THING="pee"), "piss"),
    "pissed": (_t(MAD="ticked", THING="peed", OOPS="ticked", BANTER="ticked"), "pissed"),
    "pissing": (_t(MAD="ticking", THING="peeing"), "pissing"),
    "slut": (_t(BANTER="flirt", MAD="meanie", THING="flirt"), "slut whore thot"),
}

# One softer word whatever the context.
FIXED = {
    "nyet": "cuy", "mnyet": "cuy", "ngehe": "ngeselin", "ngehek": "ngeselin", "biadab": "ngeselin", "bejat": "ngeselin", "bejad": "ngeselin",
    "sial": "apes", "mampus": "rasain", "mampos": "rasain", "modar": "rasain", "persetan": "terserah", "picek": "merem", "sarap": "aneh", "sinting": "aneh",
    "sange": "gemes", "sangek": "gemes", "sangean": "gemesan", "engas": "gemes", "ngaceng": "semangat", "tobrut": "cakep", "toket": "dada",
    "colmek": "begituan", "colay": "begituan", "jilmek": "begituan", "sepong": "begituan", "nyepong": "begituan", "bokep": "begituan", "bokef": "begituan",
    "berak": "pup", "boker": "pup", "pantat": "bokong", "silit": "bokong", "matane": "ngawur", "ndasmu": "ngawur", "gundulmu": "ngawur",
    "ngebacot": "ngoceh", "mbacot": "ngoceh", "bacotnya": "omongannya", "bacotmu": "omonganmu", "bacotlu": "omonganlu", "cocotmu": "omonganmu", "congormu": "omonganmu", "congornya": "omongannya",
    "kontolnya": "anunya", "kontolmu": "anumu", "kontollu": "anulu", "memeknya": "anunya", "memekmu": "anumu", "gobloknya": "payahnya", "tololnya": "payahnya", "begonya": "payahnya", "dungunya": "payahnya",
    "ketololan": "kekonyolan", "kegoblokan": "kekonyolan", "kebegoan": "kekonyolan", "kedunguan": "kekonyolan", "begoin": "bohongin", "dibegoin": "dibohongin", "goblokin": "bohongin", "digoblokin": "dibohongin",
    "anjingan": "nyebelin", "ngentotin": "gangguin", "dientotin": "digangguin", "ngelonte": "centil", "ngejablay": "centil",
    "fucks": "hecks", "fuckery": "nonsense", "fuckface": "silly", "fuckwit": "dummy", "fucktard": "dummy", "fuckup": "mess", "fuckton": "ton", "motherfuckin": "motherflippin", "wtaf": "wth", "jfc": "jeez", "fml": "ugh",
    "shithole": "dump", "shithead": "jerk", "shitheads": "jerks", "shitload": "boatload", "shittiest": "lousiest", "shitting": "kidding", "crap": "crud", "crappy": "crummy", "apeshit": "bananas", "batshit": "totally",
    "bitched": "whined", "bitchass": "wimpy", "dumbasses": "dummies", "dicks": "jerks", "cocks": "willies", "pussies": "wimps", "sluts": "flirts", "whores": "flirts", "slutty": "flirty",
    "douche": "jerk", "douchebag": "jerk", "bugger": "bother", "asses": "butts", "tits": "chest", "titties": "chest", "blowjob": "favor",
    "wtf": "wth", "stfu": "shush", "gtfo": "shoo", "ffs": "ugh", "idgaf": "idc", "lmfao": "lolol", "omfg": "omg",
    "badass": "legendary", "smartass": "smarty", "horseshit": "nonsense", "shits": "stuff", "damned": "darned",
    "shitshow": "circus", "cocksucker": "jerk", "clusterfuck": "circus",
}

# (words before, lemmas, words after, table). The neighbours pick a different table;
# the model still picks the meaning. First match wins. "<swear>" is any other swear.
PHRASES = [
    ("holy", "shit fuck", "", {"*": "moly|cow"}),
    ("holy <swear>", "shit fuck", "", {"*": "moly|cow"}),
    ("", "fuck piss", "off", {"*": "buzz"}),
    ("", "fuck", "up", {"*": "mess"}),
    ("", "fucked", "up", {"*": "messed"}),
    ("", "fucking", "up", {"*": "messing"}),
    ("", "fuck", "with", {"*": "mess"}),
    ("", "fucking", "with", {"*": "messing"}),
    ("", "fuck", "around", {"*": "mess"}),
    ("", "fucking", "around", {"*": "messing"}),
    ("", "fuck hell", "yeah", {"*": "heck"}),
    ("", "fuck hell", "yes", {"*": "heck"}),
    ("", "fuck hell", "no", {"*": "heck"}),
    ("", "shit", "happens", {"*": "stuff"}),
    ("the", "fuck", "", {"*": "freak|heck|frick|flip", "MAD": "heck|flip"}),
    ("a", "fuck shit", "", {"*": "hoot"}),
    ("a", "piss", "", {"*": "leak"}),
    ("no", "shit", "", {"*": "kidding"}),
    ("piece of", "shit", "", {"*": "work"}),
    ("full of", "shit", "", {"*": "beans"}),
    ("talk", "shit", "", {"*": "trash"}),
    ("talking", "shit", "", {"*": "trash"}),
    ("son of a", "bitch", "", {"*": "gun"}),
    ("an", "ass", "", {"*": "oaf"}),
    ("dasar", "anjing anjir babi monyet bangsat setan kampret kontol memek asu tai goblok jancok sialan bajingan ngentot", "", {"*": "nyebelin", "BANTER": "dodol"}),
    ("", "anjing kontol memek ngentot", "banget", {"*": "nyebelin", "KEEP": None}),
    ("si", "anjing babi monyet bangsat kontol asu", "", {"*": "nyebelin", "BANTER": "dodol", "KEEP": None}),
    ("ah", "anjing anjir babi monyet bangsat setan kampret asu kontol memek tai jancok sialan bajingan ngentot", "lu", {"*": "elah", "BANTER": "dasar", "MAD": "gitu"}),
    ("ah", "anjing anjir babi monyet bangsat setan kampret asu kontol memek tai jancok sialan bajingan ngentot", "", {"*": "elah"}),
    ("e", "coli", "", {"*": None}),
    ("e <.>", "coli", "", {"*": None}),
    ("escherichia", "coli", "", {"*": None}),
    ("neraka", "bajingan", "", {"*": None}),
    ("banyak", "bacot", "", {"*": "omong"}),
]
PHRASE_WORDS = sorted({w for b, _, a, _ in PHRASES for w in (b + " " + a).split()} - {"<swear>"})

SURFACE = {f: l for l, (_, forms) in LEMMAS.items() for f in forms.split()}
assert sum(len(f.split()) for _, f in LEMMAS.values()) == len(SURFACE), "duplicate surface form"
LEMMA_IDS = {l: i for i, l in enumerate(LEMMAS)}


def allowed(lemma):
    return [s in LEMMAS[lemma][0] for s in SENSES]


def cell(lemma, phrase, sense):
    """The softer word(s) for a swear in a phrase (index or None) with a meaning. None = leave it."""
    base = LEMMAS[lemma][0]
    if phrase is None:
        return base.get(sense)
    table = PHRASES[phrase][3]
    if sense in table:
        return table[sense]
    return None if sense == "KEEP" else table["*"]


# What each swear usually means when the words around it say nothing useful.
DEFAULT = {"MAD": "bangsat babi monyet setan kampret asu goblok bajingan lonte bacot fuck fucker fuckers bitch bitches bitchy asshole "
                  "assholes dumbass dickhead bastard bastards cunt slut piss pissed pissing bullshit goddamn",
           "THING": "coli memek ngentot tai kontol shit ass dick cock pussy shitty bitching fucked",
           "TAG": "anjing anjir jancok", "WOW": "sialan damn dammit hell", "VERY": "fucking"}
DEFAULT = {l: s for s, ls in DEFAULT.items() for l in ls.split()}
assert set(DEFAULT) == set(LEMMAS) and all(s in LEMMAS[l][0] for l, s in DEFAULT.items())
