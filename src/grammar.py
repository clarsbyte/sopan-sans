"""Hand-written slang grammar. {S} is the swear; other {slots} are filled at random."""
import random, re

EXCL = "anjing anjir babi kontol bangsat jancok tai memek asu kampret monyet setan sialan ngentot bajingan".split()
INSULT = "anjing babi monyet bangsat kontol goblok memek bajingan tai asu setan kampret lonte sialan ngentot jancok anjir".split()
DUMB = ["goblok"]

SLOTS = {
    "thing": "motor|hp|laptop|tugas|kopi|film|lagu|game|konser|harga|tiket|macet|cuaca|kosan|kerjaan|ujian|dosen|baju|sepatu|foto|video|rumah|mobil|bakso|mie ayam|nasi goreng|kelas|meeting|deadline|sinyal|wifi|jalanan|tempatnya|makanannya|orangnya|suaranya|ceritanya|endingnya".split("|"),
    "adj": "keren|lucu|mahal|murah|enak|serem|panas|dingin|capek|ngantuk|laper|pusing|males|seru|gila|parah|cakep|ganteng|cantik|jelek|susah|gampang|rame|sepi|jauh|lama|cepet|bagus|receh|kocak|gemes|sedih|kesel|bosen|kenyang|bau|berisik|aneh|absurd|mantap|gokil|pedes|asin|pinter|kaget|malu|seneng|sakit".split("|"),
    "good": "keren|lucu|enak|seru|cakep|bagus|mantap|gokil|kocak|gemes|pinter|ganteng|cantik|murah".split("|"),
    "me": "gue|gue|gue|aku|saya".split("|"),
    "you": "lu|lu|lu|kamu|kau|lo".split("|"),
    "bro": "bro|sis|bang|guys|bestie|cuy".split("|"),
    "lol": "wkwk|wkwkwk|haha|hahaha|hehe|lol|ngakak|wkwkwkwk".split("|"),
    "neg": "gak|gak|nggak|ga|ngga".split("|"),
    "bgt": "banget|banget|bgt".split("|"),
    "ethg": "car|song|movie|pizza|game|party|sunset|dress|book|coffee|show|exam|test|weather|house|phone|idea|concert|trip|food|view|traffic|line|meeting|job|class|burger|goal|ending|bass|beat".split("|"),
    "eadj": "good|cold|hot|tired|funny|cute|cool|hard|loud|big|long|fast|expensive|hungry|weird|boring|scary|annoying|beautiful|delicious|smart|stupid|amazing|awesome|bored|sleepy|excited|happy|crazy|awkward|huge|gorgeous|slow|sad|proud|ridiculous|perfect|insane|late|drunk|rude|lazy".split("|"),
    "egood": "good|cute|cool|beautiful|delicious|amazing|awesome|perfect|gorgeous|insane|brilliant|sick|incredible|great".split("|"),
    "elol": "lol|lmao|haha|hahaha|hehe|rofl".split("|"),
    "ebro": "bro|dude|man|mate|girl|babe|buddy|homie".split("|"),
    "lose": "keys|phone|wallet|charger|homework|laptop|umbrella|jacket|glasses|password|bag|headphones|passport|lunch".split("|"),
    "lupa": "dompet|kunci|charger|hp|laptop|payung|tugas|helm|kacamata|password|jaket|botol minum|ktp|earphone".split("|"),
}

# Sentences that come before (or after) and set the mood.
CONTEXT = {
    "id": {
        "MAD": """gue udah muak sama {you}|gue capek ya sama {you}|{you} tuh {neg} pernah berubah|gue kecewa {bgt} sama {you}|gue benci sama {you}|jangan hubungin gue lagi
{you} bohong lagi kan|{you} bohongin gue terus|{you} selalu gitu|udah gue bilang berkali kali|gue marah {bgt} sekarang|{you} pikir gue bodoh|{you} {neg} pernah mikirin perasaan gue|gue {neg} mau liat muka {you} lagi
{you} ngerusak semuanya|gue emosi {bgt}|balikin duit gue|{you} selingkuh ya|kita putus aja|jangan main main sama gue|kurang ajar {bgt} {you}|{you} {neg} tau diri|{you} ngomongin gue di belakang
udah cukup ya|gue {neg} terima|pergi dari sini|{you} emang {neg} bisa dipercaya|gue sakit hati sama {you}|kenapa sih {you} selalu nyalahin gue|gue udah sabar dari kemarin|jangan sok {you}|{you} nipu gue
gue lagi kesel {bgt} sama {you}|{you} udah keterlaluan|gue udah {neg} peduli|awas ya {you}|gue laporin polisi|sini {you} kalo berani|diem|{you} yang salah malah marah|{you} ngatain nyokap gue|tega {bgt} {you}""",
        "BANTER": """{lol}|{lol} iya|{lol} bisa aja|{lol} kocak|gue kangen {bgt} sama {you}|kapan nongkrong lagi|{lol} ngakak gue|makasih ya traktirannya|selamat ulang tahun|happy birthday|{lol} becanda
gue ngakak liat foto {you}|{you} lucu {bgt} sih|{lol} parah {you}|ayo main lagi|{you} emang paling bisa|{lol} dasar|cieee yang jadian|cie cie|mantap {bro}|{lol} ada ada aja|sini gue traktir|{lol} sumpah|love you {bro}
selamat ya {bro} lulus juga|{lol} gue sayang sama {you}|{lol} jangan gitu dong|kocak {bgt} {you}|{lol} malu maluin|ikut {neg} nanti malem|hai {bro}|{lol} ketauan""",
        "NEUTRAL": """tadi gue ke mall|besok jadi {neg}|gue lagi di jalan|baru bangun|abis makan nih|gue baru pulang kerja|lagi nonton film|eh gue mau cerita|kemarin gue ke bandung|tadi di kampus|gue lagi nunggu ojek|minggu depan libur|eh {bro}|sumpah|btw|jadi gini ya|oh ya|tau {neg}|gue baru liat""",
        "OOPS": """duh|aduh|yah|yah gimana dong|waduh|hari ini sial {bgt}|gue telat bangun|kacau|mampus gue|gue lupa|kenapa sih gue|apes {bgt} hari ini|nyesel gue|gue panik|gue salah""",
    },
    "en": {
        "MAD": """i hate you|you lied to me|you always do this|i am so done with you|i'm so angry right now|don't talk to me|never call me again|you ruined everything|you cheated on me|get out|leave me alone|i can't believe you did that to me|how dare you
i trusted you|you stole my money|we are done|this is your fault|you never listen|stop lying|i'm sick of you|you make me sick|who do you think you are|you betrayed me|i don't want to see you again|you hurt my sister|i told you to stop
you don't care about anyone|i'm furious|you're a liar|get away from me|you embarrassed me|say that again|i will report you|you disgust me|don't touch me|shut up""",
        "BANTER": """{elol}|{elol} stop|{elol} i can't|i love you|i miss you so much|happy birthday|{elol} you're the best|congrats {ebro}|{elol} no way|let's get drinks|you're my favorite person|love you {ebro}|{elol} i'm crying|{elol} good one|that was hilarious
haha very funny|{elol} just kidding|{elol} i knew it|can't wait to see you|proud of you {ebro}|{elol} you got me|thanks for the gift|you win {elol}|{elol} so dumb|love this for you|{elol} i'm dead|miss your face""",
        "NEUTRAL": """so|anyway|i just got home|we went downtown yesterday|guess what|i was at work|just woke up|{ebro}|listen|ok so|so i was thinking|i saw the new one|my roommate called|it's monday|i'm on the bus|wait""",
        "OOPS": """oh no|ugh|great|i'm so late|not again|my bad|i messed up|this day sucks|why does this always happen to me|just my luck|i'm panicking|i forgot|ouch|help""",
    },
}

# sense -> [(lemmas, templates)]
CLAUSES = {
    "id": {
        "KEEP": [
            (["anjing"], """{S} gue {sick}|gue mau {pet} {S}|{S} tetangga {bark}|{S} itu {bark}|ada {S} di {place}|{S} lucu lagi tidur|gue takut sama {S}|{S} sama kucing gue akur|makanan {S} mahal ya|ngajak {S} jalan jalan|{S} peliharaan gue {bark}|{S} liar di {place}|dikejar {S} di {place}|digigit {S} tadi|kandang {S} di {place}|dokter hewan bilang {S} gue sehat|{S} pudel|{S} husky lucu|{S} golden retriever|{S} pelacak polisi|bulu {S} rontok|gue punya dua {S}|{S} gue namanya bruno|suara {S} dari {place}|{S} kampung|pawang {S}|mandiin {S} dulu|{S} hilang dicari pemiliknya|nitip {S} seminggu|{S}nya siapa itu|adopsi {S} yuk|{S} kecil ketabrak kasian|vaksin buat {S}|ekor {S}|kasih makan {S}|gue suka {S} daripada kucing|anak {S} baru lahir"""),
            (["babi"], """{you} mau makan {S}|gue makan {S}|makan {S} yuk|mau {S} {neg}|daging {S} mahal|{S} guling bali|{S} panggang|{S} hong|{S} kecap|{S} rica|{S} asap|sate {S}|nasi {S}|bakmi {S}|mie {S}|sop {S}|gue {neg} makan {S}|{neg} boleh makan {S}|haram makan {S}|{S} itu haram|ada {S} hutan di {place}|{S} ternak|peternak {S}|kandang {S}|minyak {S}|mengandung {S}|ini {S} apa ayam|ini {S} apa sapi|pesen {S} dua porsi|lemak {S}|kulit {S}|iga {S}|bakar {S}|masak {S}|flu {S}|{S} di peternakan|celengan {S}|warung {S} di {place}|enak {neg} {S}nya|beli {S} di pasar|menu {S}|resep {S}|kemarin makan {S} enak {bgt}|{S} sama ayam|restoran {S}|{you} suka {S} {neg}|{you} makan {S} ya|tadi siang makan {S}|{S} atau ayam|mama masak {S}"""),
            (["monyet"], """{S} di {place}|liat {S} di kebun binatang|ada {S} nyolong makanan|{S} naik pohon|{S} makan pisang|topeng {S}|{S} di hutan|kera sama {S}|digigit {S}|{S} ekor panjang|kasih makan {S}|cacar {S}|{S} di uluwatu nyolong kacamata|anak {S}|{S} gelantungan di pohon|gambar {S}|{S} di gunung"""),
            (["setan"], """film {S}|takut {S}|ada {S} di {place}|cerita {S}|godaan {S}|dirasuki {S}|diganggu {S}|bisikan {S}|liat {S} malem malem|{S} di rumah kosong|{S} sama jin|gue {neg} percaya {S}|berlindung dari {S}|rumah {S}|pengabdi {S}|kesurupan {S}|hantu dan {S}|{S} penunggu pohon|digoda {S}"""),
            (["tai"], """{S} lalat di pipi|ada {S} lalat di hidung|hilangin {S} lalat|{S} lalat gue banyak|kumis dan {S} lalat|{S} chi di taman|belajar {S} chi"""),
            (["bangsat"], """kutu {S} di kasur|kasur kosan ada {S}|digigit {S} di kasur|obat kutu {S}|gatel digigit kutu {S}|basmi {S} di kasur"""),
            (["asu"], """{S} peliharaan {bark}|{S} ne tonggo {bark}|makani {S}"""),
            (["kampret"], """{S} terbang malem malem|{S} sama kelelawar|ada {S} di gua"""),
        ],
        "WOW": [
            (EXCL, """{S} {adj}|{S} {adj}|{S} {good}|{S} {good}|{S} {adj} {bgt}|{S} {adj} {thing}nya|{S} {adj} {bgt} {thing}nya|{S} {good} {bgt}|{S} {adj} {bgt} {thing}|{S} serius|{S} beneran|{S} kaget gue|{S} kok bisa|{S} gila sih|{S} gokil|{S} {thing}nya {good} {bgt}|{S} gue baru tau|{S} gue baru sadar|{S} gue menang|{S} gue lulus|{S} gue keterima|{S} dapet diskon|{S} parah {bgt}|{S} sumpah|{S} demi apa|{S} apaan tuh|{S} ada artis|{S} merinding gue|{S} plot twist {bgt}|{S} {good} abis|{S} mantap jiwa|{S} akhirnya libur|{S} jadi juga|{S} itu siapa|{S} {thing} naik lagi|{S} udah jam segini|{S} hujan deres {bgt}|{S} dia nembak gue|{S} dia dateng|{S} mereka jadian|{S} masa sih|{S} ternyata dia|{S} gol|{S} cepet {bgt}|{S} rame {bgt}|{S} tinggi {bgt}|wah {S} {good} {bgt}|eh {S} serius {you}|eh {S} liat deh|gila {S} {good} {bgt}|{S} ini {good}|{S} {adj}nya|{S} {good} juga {you}|{S} {good} {bgt} {you}"""),
        ],
        "TAG": [
            (EXCL, """kok gitu {S}|kok bisa {S}|kok gini {S}|{adj} {bgt} {S}|{adj} {bgt} {S} {thing}nya|{thing}nya {adj} {bgt} {S}|gue {adj} {bgt} {S}|iya {S}|iya juga {S}|iya bener {S}|gue juga {S}|sama {S}|gue baru tau {S}|serius {S}|beneran {S}|masa sih {S}|ah {S}|yah {S}|lah {S}|hah {S}|nah {S}|gila {S}|gimana sih {S}|gimana dong {S}|ngapain {S}|apaan {S}|apa sih {S}|apaan tuh {S}|siapa tuh {S}|kenapa {S}|kenapa ya {S}|ayo {S}|yuk {S}|gas {S}|santai {S}|bentar {S}|tunggu {S}|gue pulang dulu {S}|gue otw {S}|gue {neg} tau {S}|gue {neg} ngerti {S}|{neg} gitu {S}|{neg} mau {S}|jangan lupa {S}|males gue {S}|gue lagi makan {S}|mana ada {S}|bisa gitu {S}|ada ada aja {S}|kan udah gue bilang {S}|besok senin {S}|sumpah {S}|demi {S}|jauh juga {S}|lumayan {S}|{good} juga {S}|udah malem {S}|gue baru bangun {S}|kangen gue {S}|harus gimana {S}|jadi {neg} {S}|terus gimana {S}|oh gitu {S}"""),
        ],
        "VERY": [
            (["anjing", "anjir", "babi", "kontol", "bangsat", "jancok", "asu", "ngentot", "memek", "tai"], """{adj} {S}|gue {adj} {S}|{thing}nya {adj} {S}|{adj} {S} {thing}nya|{adj} {S} sumpah|{adj} {S} gue|itu {adj} {S}|sumpah {adj} {S}|{adj} {S} hari ini|tempatnya {adj} {S}|{adj} {S} ini|emang {adj} {S}"""),
        ],
        "OOPS": [
            (EXCL, """{S} gue lupa|{S} {lupa} gue ketinggalan|{S} {lupa} ketinggalan|{S} {lupa} gue ilang|{S} lupa bawa {lupa}|{S} gue telat|{S} telat lagi|{S} gue kesiangan|{S} salah kirim|{S} salah kirim chat|{S} hp gue mati|{S} hp gue jatoh|{S} ban gue bocor|{S} ketinggalan {vehicle}|{S} gue remed|{S} nilai gue jelek|{S} keinjek|{S} kaki gue sakit|{S} kepala gue pusing|{S} kejedot|{S} kena macet|{S} mati lampu|{S} duit gue abis|{S} saldo gue abis|{S} filenya keapus|{S} belum di save|{S} gue kepeleset|{S} tumpah|{S} kecopetan gue|{S} gue ditolak|{S} gue kalah|{S} belum ngerjain tugas|{S} lupa ngerjain|{S} deadline besok|{S} rusak lagi laptop gue|{S} laptop gue mati|{S} motor gue mogok|{S} malu {bgt} gue|aduh {S} {lupa} gue|aduh {S} sakit|aduh {S}|duh {S} lupa|yah {S} ketinggalan|yah {S} kalah lagi|{S} gue salah|{S} sial {bgt} gue|{S} nyesel gue|{S} mampus gue|{S} apes {bgt}|{S} harus ngulang"""),
            (DUMB, """gue {S} {bgt}|{S} {bgt} gue|emang gue {S}|gue emang {S}|gue yang {S}|{S} gue|gue {S} {bgt} lupa bawa {lupa}|gue {S} {bgt} salah kirim|{S} {bgt} gue lupa|kenapa gue {S} {bgt}|gue ngerasa {S}|gue {S} {bgt} percaya|gue {S} sih|{S} emang gue|gue {S} matematika|gue keliatan {S} {bgt}|aduh gue {S} {bgt}|maaf gue {S}"""),
        ],
        "BANTER": [
            (INSULT, """{lol} {S} {you}|{S} {you} {lol}|{lol} {S}|ah {S} {you} {lol}|{lol} ah {S} {you}|{S} {you} bisa aja|{S} {you} lucu {bgt}|{S} {you} kocak {bgt}|{lol} dasar {S}|dasar {S} {lol}|{S} {you} bikin gue ngakak|{S} {you} emang|apa kabar {S}|kemana aja {S}|kangen gue {S}|happy birthday {S}|selamat ya {S}|selamat ulang tahun {S}|makasih ya {S}|thank you {S}|gue sayang {you} {S}|{S} {you} ganteng juga|{S} {you} cakep {bgt} hari ini|sini {S} gue traktir|nongkrong {S}|{S} ngakak gue|{S} {you} {neg} ngajak ngajak|{S} {you} jadian {neg} cerita cerita|{S} {you} makan mulu {lol}|{S} emang temen gue|ayo main {S}|{S} {you} ah|ah {S} {you}|ah {S} {you} bisa aja|{you} mah {S} {lol}|bisa aja {you} {S}|{S} {you} bisaan|traktir dong {S}|{S} bisa aja {you}"""),
            (DUMB, """{lol} {S} {bgt} {you}|{S} {bgt} sih {you} {lol}|{S} {you} {lol}|{S} {bgt} {lol}|{lol} {S} {bgt} temen gue|{you} {S} tapi gue sayang|{S} {lol} salah orang|temen gue {S} {bgt} {lol}|{lol} emang {S} ya {you}|{S} ih {you} {lol}|{lol} {S} ih"""),
        ],
        "MAD": [
            (INSULT, """{S} {you}|{S} {you}|ah {S} {you}|{you} {S}|{you} {S} ya|{S} {you} ya|dasar {S}|dasar {S} {you}|dasar {you} {S}|emang {S} {you}|{S} emang {you}|{you} emang {S}|{S} {you} penipu|{S} {you} tukang bohong|{S} {you} jangan hubungin gue lagi|{S} {you} jangan ganggu gue|{S} balikin duit gue|balikin {lupa} gue {S}|balikin duit gue {S}|pergi {you} {S}|pergi sana {S}|diem {you} {S}|diem {S}|minggir {S}|{S} {you} {neg} tau diri|{S} {you} kurang ajar|jangan sentuh gue {S}|jangan bohong {S}|{you} bohong {S}|mati aja {you} {S}|gue benci {you} {S}|gue benci sama {you} {S}|{you} pikir {you} siapa {S}|maksud {you} apa {S}|mau {you} apa {S}|apa liat liat {S}|{S} gue muak sama {you}|{S} gue capek sama {you}|{S} {you} semua|{S} semua|gue {neg} peduli {S}|{you} jahat {bgt} {S}|{S} mantan gue selingkuh|{S} dia nipu gue|orang itu {S} {bgt}|si {S} itu nipu gue|bos gue {S} {bgt}|tuh orang {S}|dia {S} {bgt}|{S} jangan sok|{you} ngomong apa {S}|jangan main main sama gue {S}|{S} berani beraninya {you}|kelakuan {you} kayak {S}|{you} kayak {S}|{you} tuh kayak {S}|muka {you} kayak {S}|pemerintah {S}|koruptor {S}|{S} pejabat korup|sini {you} {S}|awas {you} {S}|bodo amat {S}|bangun {S}|ah {S}"""),
            (DUMB, """{S} {bgt} {you}|{you} {S} {bgt}|{you} tuh {S}|punya otak {neg} sih {S}|{S} {you} {neg} bisa kerja|kerja gitu aja {neg} becus {S}|{S} {bgt} sih {you}|otak {you} {S}|dasar {S}|pake otak dong {S}|orang {S} mana ngerti|{you} {S} apa gimana|{S} jangan ikut campur|{S} semua orang disini"""),
            (["bacot"], """{S} {you}|{S}|{S} {bgt} {you}|{S} doang {you}|diem {S} {you}|{neg} usah {S}|{S} mulu {you}|jangan {S}|{S} terus"""),
        ],
        "THING": [
            (["kontol", "memek"], """{S} gue gatel|{S} gue sakit|{S} dia gede|{S} gede|{S}nya keliatan|foto {S}|dia ngirim foto {S}|pegang {S}|liat {S}|ukuran {S}|{S} kecil|{S} gue|cuci {S}|masukin {S}|jilat {S}|isep {S}|{S} orang|megang {S}|nunjukin {S}|bulu {S}|tendang {S}nya"""),
            (["tai"], """nginjek {S}|{S} kucing|{S} ayam|{S} kebo|bau {S}|kena {S}|bersihin {S}|ada {S} di {place}|{S} burung kena baju gue|{S} anjing di {place}|buang {S}|keinjek {S}|{S} kucing di {place}|{S} cicak|bau {S} kucing"""),
            (["ngentot"], """mereka {S} di {place}|abis {S}|pengen {S}|ketauan {S}|{S} sama pacarnya|dia ngajak {S}|{S} yuk|lagi {S}|mau {S}|{S} pake kondom|video {S}|belum pernah {S}|{S} di hotel"""),
            (["lonte"], """dia jadi {S}|{S} di hotel itu|sewa {S}|tempat {S}"""),
            (["goblok"], """idenya {S}|peraturan {S}|film {S}|filmnya {S} {bgt}|sistemnya {S}|aturan {S} apa ini|pertanyaan {S}|desainnya {S}"""),
            (["bacot"], """banyak {S}|{S} doang gede|kebanyakan {S}|cuma {S}"""),
        ],
    },
    "en": {
        "KEEP": [
            (["bitch"], """the {S} had {num} puppies|the vet checked the {S}|a breeding {S}|the {S} and her puppies|a labrador {S}|our {S} is pregnant with a litter|the kennel has one {S} and two males"""),
            (["hell"], """heaven and {S}|do you believe in {S}|go to heaven or {S}|{S} in the bible|sinners go to {S}|the gates of {S}|the priest talked about {S}|{S} is mentioned in the bible|welcome to {S} the movie|{S} and heaven|the devil in {S}|dante's {S}"""),
            (["dick"], """uncle {S} {visits}|{S} cheney|{S} van dyke|moby {S}|my grandpa {S} {visits}|{S} and jane|his name is {S}|philip k {S}|{S} clark|my neighbor {S} {visits}|{S} grayson is robin|{S} tracy|reading moby {S}"""),
            (["cock"], """the {S} crowed at dawn|the {S} and the hens|a {S} on the farm|{S} a doodle doo|the farmer's {S}|hens and a {S}|the {S} crows every morning|{S} fight in the village|chickens and one {S}"""),
            (["pussy"], """the {S} cat {cat}|{S} willow|{S} cat|here {S} {S2}|a little {S} cat|{S} willow branches|{S} in boots|the {S}cat {cat}""".replace("|here {S} {S2}", "").replace("|the {S}cat {cat}", "")),
            (["bastard"], """a {S} son of the king|the king's {S}|jon snow is a {S}|the {S} child of the duke|william the {S}|{S} heir to the throne|a {S} file on my nails"""),
        ],
        "WOW": [
            (["fuck", "fucking"], """what the {S}|what the {S}|what the {S} is that|what the {S} is going on|what the {S} happened|who the {S} is that|how the {S}|where the {S} are we|why the {S} not|holy {S}|holy {S} that's {egood}"""),
            (["fuck", "shit", "damn"], """{S} that's {egood}|{S} that is {egood}|{S} that {ethg} is {egood}|oh {S} that's {egood}|oh {S} is that him|{S} yeah|{S} look at that|{S} we won|{S} i got the job|{S} i passed|oh {S} really|wow {S}|{S} did you see that|{S} that was {egood}|{S} you look {egood}|{S} she's {egood}|{S} he's {egood}|{S} no way|oh {S} no way|{S} it's snowing|{S} the {ethg} was {egood}|{S} for real|{S} are you serious"""),
            (["shit"], """holy {S}|holy {S} {ethg}|holy {S} that {ethg}|holy {S} we won|no {S}|holy {S} i passed|holy {S} it's huge"""),
            (["hell"], """what the {S}|what the {S} is that|who the {S} is that|{S} yeah|{S} no|how the {S} did that happen|where the {S} are we|oh {S} yeah|oh {S} no|what in the {S}|why the {S} not|bloody {S}"""),
            (["goddamn", "dammit"], """{S} that's {egood}|{S} look at that|{S} that {ethg}"""),
        ],
        "TAG": [(["damn", "shit", "fuck"], """ok {S}|well {S}|that's cold {S}|wow ok {S}|alright {S}|really {S}|that was fast {S}""")],
        "VERY": [
            (["fucking"], """{S} {eadj}|so {S} {eadj}|this {ethg} is {S} {eadj}|this {ethg} is so {S} {eadj}|i'm so {S} {eadj}|i'm {S} {eadj}|it's {S} {eadj}|that's {S} {eadj}|it is {S} {eadj} here|that {ethg} was {S} {eadj}|best {S} {ethg} ever|the best {S} {ethg}|a {S} {eadj} {ethg}|i {S} love it|i {S} love this {ethg}|{S} finally|too {S} {eadj}|abso {S} lutely|you're {S} {egood}|{S} love that {ethg}|every {S} day|i can't {S} wait|we {S} did it"""),
            (["fuck", "hell", "shit"], """{eadj} as {S}|i'm {eadj} as {S}|this {ethg} is {eadj} as {S}|it's {eadj} as {S}|that was {eadj} as {S}|sure as {S}|{eadj} as {S} today|she's {eadj} as {S}"""),
            (["damn", "goddamn"], """so {S} {eadj}|a {S} {eadj} {ethg}|too {S} {eadj}|pretty {S} {eadj}|{S} {eadj} {ethg}|that {ethg} is {S} {eadj}|it's {S} {eadj}|you're {S} right|{S} right|the best {S} {ethg}|every {S} time|{S} near perfect|that's a {S} {eadj} {ethg}|the whole {S} {ethg}"""),
            (["ass"], """big {S} {ethg}|a big {S} {ethg}|long {S} {ethg}|weird {S} {ethg}|a {eadj} {S} {ethg}|that's a {eadj} {S} {ethg}|old {S} {ethg}|cheap {S} {ethg}|one {eadj} {S} {ethg}"""),
        ],
        "OOPS": [
            (["fuck", "shit", "damn", "dammit", "goddamn"], """{S} i forgot my {lose}|{S} i lost my {lose}|oh {S} i forgot|{S} my {lose} is gone|{S} where's my {lose}|{S} i'm late|{S} i'm so late|oh {S} i'm late|{S} i missed the bus|{S} i dropped my {lose}|{S} that hurt|ow {S}|ouch {S}|{S} wrong chat|{S} i sent it to the wrong person|{S} i overslept|{S} i failed the {ethg}|ah {S}|{S} i broke it|{S} i burned the {ethg}|{S} my {lose} died|{S} it's raining and i left my {lose}|{S} my bad|oh {S} sorry|{S} i messed up|{S} i forgot the {ethg}|{S} the {ethg} is today|{S} i have to redo it|{S} not again|{S} i left my {lose} at home|{S} the deadline is today|{S} i ran out of money|{S} it crashed again|{S} i spilled my {ethg}|{S} i deleted it"""),
            (["fucking"], """i {S} forgot|i {S} lost my {lose}|i forgot my {S} {lose}|where's my {S} {lose}|my {S} {lose} died|{S} hell i'm late|i'm so {S} late|i {S} failed"""),
            (["fucked"], """i'm {S}|we're {S}|we are {S}|i am so {S}|we're so {S}|i'm {S} for this {ethg}|my {lose} is {S}|the {ethg} is {S}|i'm totally {S}"""),
            (["dumbass"], """i'm such a {S}|i am a {S}|i feel like a {S}|what a {S} i am"""),
            (["shitty"], """i feel {S}|what a {S} day|i had a {S} day|i'm so {S} at this"""),
            (["bitchy"], """sorry i was {S}|i feel {S} today"""),
            (["pissed"], """i'm {S} at myself|i'm so {S} i missed it"""),
            (["bitch"], """son of a {S} i forgot|son of a {S} that hurt|ow son of a {S}"""),
        ],
        "BANTER": [
            (["bitch", "bitches"], """hey {S}|hi {S}|{S} i love you|love you {S}|miss you {S}|my {S}|you're my {S}|that's my {S}|happy birthday {S}|what's up {S}|{S} you look {egood}|yes {S}|good morning {S}|let's go {S}|come over {S}|{S} please {elol}|{S} same {elol}|congrats {S}|get it {S}|{elol} {S}|{S} i'm dead|{S} stop {elol}|we did it {S}|bad {S}|work {S}|{S} tell me everything|{S} guess what|girl {S} yes|me and my {S}|brunch {S}"""),
            (["asshole", "dick", "bastard", "fucker", "dickhead", "cunt", "dumbass", "slut", "pussy", "bitch", "fuckers", "assholes", "bastards"], """{elol} you {S}|you {S} {elol}|{elol} {S}|{elol} what a {S}|{elol} you're such a {S}|you {S} i love you|love you {S}|miss you {S}|you lucky {S}|lucky {S}|you beautiful {S}|you magnificent {S}|you absolute {S} {elol}|happy birthday you {S}|happy birthday {S}|you funny {S}|you crazy {S}|crazy {S} {elol}|congrats you {S}|cheers you {S}|you {S} you got me {elol}|don't be a {S} {elol}|you old {S}|you clever {S}|come here you {S} {elol}|you cheeky {S}"""),
            (["fuck"], """{elol} {S} you|{S} you {elol}|{S} you i love you|{elol} {S} off|{S} off {elol}|{elol} {S} you too|{S} you {ebro} {elol}|{S} you that's hilarious"""),
            (["fucking"], """{elol} you {S} legend|you {S} legend|you {S} genius|{elol} i {S} love you|i {S} love you {ebro}|{elol} you're so {S} dumb"""),
            (["shit"], """{elol} you little {S}|you little {S} {elol}|you're full of {S} {elol}|{elol} eat {S}"""),
            (["ass"], """{elol} your {S}|get your {S} over here {elol}|{elol} kick your {S}|love your {S}|bring your {S} to the party"""),
            (["bullshit"], """{elol} {S}|{S} {elol}"""), (["bitching"], """stop {S} {elol}|{elol} quit {S}"""),
            (["bitchy", "pissed"], """{elol} so {S}|why so {S} {elol}"""), (["shitty"], """{elol} your {S} jokes"""),
            (["hell"], """{elol} go to {S}|{elol} what the {S} is wrong with you|see you in {S} {elol}"""), (["damn"], """{elol} {S} you|{S} you {elol}"""),
        ],
        "MAD": [
            (["fuck"], """{S} you|{S} you|{S} you and your {ethg}|{S} off|{S} off and leave me alone|{S} you {ebro}|{S} this|{S} this {ethg}|{S} him|{S} her|{S} them|{S} that|{S} all of you|go {S} yourself|shut the {S} up|get the {S} out|what the {S} is wrong with you|don't {S} with me|{S} your {ethg}|leave me the {S} alone|who the {S} do you think you are|what the {S} is your problem|{S} everyone|{S} my boss"""),
            (["bitch", "asshole", "dick", "bastard", "fucker", "dickhead", "cunt", "dumbass", "pussy", "slut", "cock"], """you {S}|you {S}|you're a {S}|you are a {S}|you are such a {S}|you're such a {S}|such a {S}|what a {S}|stop being a {S}|he's a {S}|he is a {S}|she's a {S}|she is a {S}|my boss is a {S}|my ex is a {S}|don't be a {S}|get out you {S}|shut up you {S}|shut up {S}|stupid {S}|you stupid {S}|you lying {S}|lying {S}|cheating {S}|you selfish {S}|selfish {S}|that {S} lied to me|that {S} stole my {lose}|i hate that {S}|you fake {S}|give it back you {S}|give it back {S}|move {S}|you ungrateful {S}|leave me alone {S}|try me {S}|get lost {S}|you coward {S}|rude {S}|what a selfish {S}|he was a {S} to me|she was a {S} to me|you disgusting {S}|you owe me {S}|the {S} hit my {ethg}"""),
            (["fuckers", "assholes", "bastards", "bitches"], """you {S}|those {S} lied|those {S}|they are {S}|bunch of {S}|all of them are {S}|you {S} ruined my {ethg}|these {S} never listen|i hate those {S}|lying {S}|stupid {S}"""),
            (["fucking"], """you {S} liar|you {S} idiot|you're a {S} liar|i {S} hate you|{S} idiot|{S} stop|stop {S} lying|you're so {S} selfish|don't {S} touch me|get your {S} hands off me|leave me {S} alone|answer the {S} phone|i {S} hate him|are you {S} kidding me|you {S} cheated|i'm {S} done with you|shut your {S} mouth|{S} pathetic"""),
            (["shit"], """you're full of {S}|you piece of {S}|you are a piece of {S}|he's a piece of {S}|eat {S}|you're {S}|you are {S}|you're a lying sack of {S}|stop talking {S} about me|you treat me like {S}|don't give me that {S}|this is {S}"""),
            (["ass"], """i will kick your {S}|get your {S} out of here|kiss my {S}|you're an {S}|you are an {S}|get off your lazy {S}|get your {S} out|he's an {S}|such an {S}|shut your {S} up"""),
            (["fucked"], """you {S} me over|you {S} up my life|you {S} up|they {S} us over|he {S} it up"""),
            (["pissed"], """i'm so {S} at you|i'm {S} at him|you {S} me off|i am {S}|she's {S} at me|he's really {S}|my boss is {S}|that {S} me off"""),
            (["piss"], """{S} off|you {S} me off|{S} off and leave me alone|don't {S} me off|they {S} me off"""), (["pissing"], """you're {S} me off|this is {S} me off|stop {S} me off"""),
            (["damn"], """{S} you|{S} you to hell|answer the {S} phone|get your {S} hands off me|{S} liar|you {S} fool|i don't give a {S}|{S} them all"""),
            (["goddamn"], """you {S} liar|shut your {S} mouth|leave me {S} alone|get your {S} hands off"""), (["dammit"], """listen to me {S}|{S} stop lying|stop it {S}|shut up {S}|answer me {S}"""),
            (["hell"], """go to {S}|you can go to {S}|what the {S} is wrong with you|get the {S} out|shut the {S} up|burn in {S}|leave me the {S} alone|who the {S} do you think you are"""),
            (["bullshit"], """that's {S}|this is {S}|{S}|stop with the {S}|i'm sick of your {S}|don't give me that {S}|your {S} excuses|total {S}"""),
            (["shitty"], """you're a {S} friend|you are a {S} person|that was a {S} thing to do|you're so {S}|your {S} attitude"""),
            (["bitching"], """stop {S}|quit {S}|stop {S} at me|always {S}"""), (["bitchy"], """she's so {S}|don't get {S} with me|you're being {S}"""),
        ],
        "THING": [
            (["shit"], """i have so much {S} to do|this {S} is {eadj}|this {S} is {eadj}|this {S} is {eadj}|this {S} is {eadj}|that {S} is {eadj}|that {S} is {eadj}|this {S} is so {eadj}|this {S} is so {eadj}|this {S} is so {eadj}|this {S} is really {eadj}|that {S} was {eadj}|this {S} is a {ethg}|this {S} sucks|that {S} sucks|this {S} sucks so bad|i hate this {S}|i hate this {S} so much|this {S} works|this {S} never works|this {S} keeps breaking|who made this {S}|what is this {S}|all this {S} is {eadj}|my {S} is {eadj}|your {S} is {eadj}|this {S} got me {eadj}|clean up your {S}|all my {S}|where's my {S}|pack your {S}|i bought some {S}|i need to get my {S} together|weird {S}|crazy {S}|i love this {S}|that {S} is {egood}|this {S} is {eadj}|same old {S}|move your {S}|there's {S} everywhere|do that {S}|and {S}|{S} like that|dog {S}|i need to {S}|we did some {S}|a lot of {S}|all this {S}|the {S} i bought|talking about {S}|some {S} i saw online"""),
            (["ass"], """my {S} hurts|my {S} is sore|fell on my {S}|sat on my {S}|nice {S}|her {S} looks {egood}|a pain in the {S}|my {S} is cold|work my {S} off|i worked my {S} off|pants make my {S} look {egood}|laughed my {S} off|freezing my {S} off|a tattoo on his {S}|squats for a bigger {S}|kicked in the {S}|sitting on my {S}"""),
            (["dick", "cock"], """his {S} is {size}|a {size} {S}|suck my {S}|{S} pics|sent me a {S} pic|my {S} hurts|his {S}|show me your {S}|{S} size|he showed his {S}|kicked him in the {S}|drew a {S} on the wall"""),
            (["pussy", "cunt"], """her {S}|my {S} hurts|eat {S}|wet {S}|shaved {S}|her {S} is wet"""),
            (["fuck", "fucking"], """they {S} all night|wanna {S}|we should {S}|they were {S} in the {room}|he wants to {S} her|let's {S}|i want to {S} you|do they {S}|people {S} upstairs|caught them {S}"""),
            (["fucked"], """we {S}|they {S}|they {S} last night|she {S} him|he {S} his secretary|we {S} in the car|they {S} in the {room}"""),
            (["piss"], """i need to {S}|i have to {S}|take a {S}|the {S} smells|dog {S}|drunk {S} on the floor|{S} test"""), (["pissed"], """the dog {S} on the rug|he {S} himself|i almost {S} my pants|the cat {S} on my bed|he {S} his pants|i {S} myself laughing"""),
            (["pissing"], """he's {S} on the wall|the dog is {S} on the {room} floor|{S} in the shower|it's {S} rain"""),
            (["bitch"], """life's a {S}|life is a {S}|this {ethg} is a {S}|traffic is a {S}|payback is a {S}|that {ethg} was a {S} to finish|karma's a {S}|mondays are a {S}|this level is a {S}"""),
            (["bitches"], """{S} love {ethg}|{S} and money|he gets all the {S}|{S} be crazy"""),
            (["bullshit"], """i did some {S} for work|lots of {S} paperwork|corporate {S}"""), (["shitty"], """{S} {ethg}|the {ethg} was {S}|a {S} {ethg}|my {S} old {ethg}"""),
            (["asshole"], """my {S} hurts|my {S} is burning after that {ethg}"""), (["bitching"], """she was {S} about the {ethg}|everyone is {S} about the {ethg}|we sat there {S} about work"""), (["slut"], """a {S} costume|she dressed like a {S}"""),
        ],
    },
}
SLOTS |= {
    "sick": "sakit|kabur|ilang|beranak|namanya milo|lucu banget|udah tua|lagi makan|suka tidur|mati kemarin|gonggong terus".split("|"),
    "bark": "gonggong terus|gonggong mulu|berisik|galak|lucu|kabur|gigit orang|tidur di teras|lari lari".split("|"),
    "pet": "adopsi|pelihara|beli|jual|mandiin|titip".split("|"),
    "place": "depan rumah|jalan|kosan|taman|hutan|kebun binatang|bali|pasar|sekolah|kantor|gang sebelah|kamar mandi|teras|kelas".split("|"),
    "vehicle": "kereta|bus|pesawat|mrt|krl|ojek".split("|"),
    "num": "two|five|seven|eight".split("|"),
    "visits": "came over|is visiting|made dinner|called me|retired|lives in ohio|is my godfather|taught me to fish".split("|"),
    "cat": "is sleeping|meowed|purred|chased a mouse|sat on the mat|drank milk".split("|"),
    "size": "big|small|huge|tiny|hard|fat".split("|"),
    "room": "bathroom|bedroom|kitchen|car|hotel".split("|"),
}

# Wider Indonesian mood vocabulary: feelings, what the other person did, and what the speaker wants.
SLOTS |= {
    "angry": "marah|emosi|kesel|sebel|bete|muak|benci|jijik|eneg|enek|dendam|kecewa|murka|gedeg|geram|dongkol|jengkel|ilfil|ilfeel|empet|capek|cape|males|sakit hati|gak suka|gondok|panas|naik darah|najis".split("|"),
    "hurt": "bohongin|tipu|nipu|khianatin|selingkuhin|ninggalin|manfaatin|fitnah|jebak|jatohin|malu maluin|hina|ngehina|bentak|pukul|tampar|sakitin|nyakitin|rendahin|ngerendahin|cuekin|tuduh|nuduh|ancem|ngancem|adu domba|usir|kecewain|mainin|permainkan|jelek jelekin|ngejelekin|porotin".split("|"),
    "bad": "egois|jahat|munafik|licik|kejam|tega|brengsek|sombong|songong|belagu|sok|kurang ajar|gak tau diri|gak tau malu|gak punya hati|gak punya otak|gak tanggung jawab|bermuka dua|muka dua|pengkhianat|penipu|pembohong|tukang bohong|parasit|gak sopan|keterlaluan|busuk|pengecut|biadab|gak guna|sampah|toxic".split("|"),
    "loss": "duit|uang|motor|kerjaan|usaha|keluarga|nyokap|bokap|adek|pacar|hidup|nama baik|barang|kepercayaan|persahabatan|hubungan|masa depan|harga diri|perasaan".split("|"),
    "go": "pergi|minggat|enyah|jauh jauh|keluar|cabut|minggir".split("|"),
    "fond": "kangen|sayang|gemes|gemas|bangga|salut|seneng|cinta|demen|suka|respect|ngefans|terharu|happy|bahagia".split("|"),
    "funny": "lucu|kocak|receh|gokil|absurd|garing|ngakak|konyol|koplak|gila|jenaka|humoris|random|kacau|somplak|sengklek".split("|"),
    "nice": "ganteng|cakep|cantik|keren|pinter|jago|baik|hebat|asik|asyik|mantap|manis|rajin|wangi|perhatian|rapi|sukses|glowing".split("|"),
    "friend": "sahabat|temen|bestie|bro|sobat|soulmate|abang|saudara|sohib|konco|temen gue|partner".split("|"),
    "hang": "nongkrong|ngopi|main|mabar|makan bareng|nonton|karaoke|futsal|jalan jalan|liburan|kumpul|reuni|ketemu|ngumpul|main bareng|sepedaan|touring".split("|"),
    "treat": "traktir|bayarin|jajanin|beliin kopi|beliin makan|kasih kado|jemput|anterin|bantuin|temenin".split("|"),
    "win": "lulus|wisuda|jadian|nikah|menang|naik jabatan|diterima|juara|ulang tahun|ultah|tunangan|lahiran|dapet kerja|punya pacar|pindah rumah|gajian".split("|"),
}
# More ways to mean the actual animal or food.
_animal = """pelihara {S}|gue pelihara {S}|melihara {S}|pengen melihara {S}|gue pengen punya {S}|{S} ras {breed}|{S} {breed}|{S} jenis {breed}|{S} peliharaan|bawa {S} ke dokter hewan|{S} {me} umur dua tahun|alergi bulu {S}|nyokap alergi {S}|latih {S}|{S} penjaga rumah|{S} jantan|{S} betina|{S} liar|{S} jinak|nemu {S} di {place}|{S} yang di {place} itu|shelter {S}|grooming {S}|susu buat {S}|kalung {S}|tali {S}|video {S} lucu|{S} sama kucing|kucing sama {S}|makanan {S}|mainan {S}|pup {S}|{S}nya tetangga|takut {S}|suka {S}|{S} dan kucing|dua ekor {S}|seekor {S}|hewan {S}"""
_pork = """{S} {dish}|{S} {dish}nya enak|{S} {dish}nya abis|{S} {dish} enak {bgt}|beli {S} {dish}|pesen {S} {dish}|tadi {S} {dish}nya keabisan|daging {S}|{S} sama nasi|makan {S} {dish}|{S} halal gak|jualan {S}|{S} gak halal|gak bisa makan {S}|gue suka {S} {dish}|goreng {S}|kuah {S}|bumbu {S}|seekor {S}|ternak {S}|{S} hutan|{S} jantan|{S} betina|harga {S} naik|{S} sekilo berapa|warung {S}"""
CLAUSES["id"]["KEEP"] += [(["anjing"], _animal), (["babi"], _pork), (["setan"], """film {S}|nonton film {S}|film {S} serem|nonton {S}|{S} di film itu|cerita {S} serem|gue takut {S}|rumah itu ada {S}|{S} gentayangan|percaya {S} gak|konten {S}|game {S}|kostum {S}""")]
SLOTS |= {"breed": "pudel|husky|golden|golden retriever|bulldog|chihuahua|corgi|beagle|herder|pomeranian|kampung|kintamani|labrador|shiba|dalmatian".split("|"),
          "dish": "guling|panggang|kecap|goreng|bakar|asap|rica|geprek|merah|rebus|hong|bumbu bali|asam manis|kukus|cincang|lada hitam|sambal matah".split("|")}
CONTEXT["id"]["MAD"] += """
gue {angry} {bgt}|gue {angry} {bgt} sama {you}|gue lagi {angry}|gue {angry} sama {you}|{angry} gue|{angry} {bgt} gue|{angry} gue sama {you}|gue {angry} liat {you}|gue {angry} liat muka {you}|gue udah {angry}|bikin {angry} aja|{you} bikin gue {angry}|gue {angry} denger omongan {you}|jujur gue {angry}
{you} {hurt} gue|{you} udah {hurt} gue|kenapa {you} {hurt} gue|{you} tega {hurt} gue|{you} {hurt} temen gue|{you} {hurt} nyokap gue|{you} {hurt} adek gue|berani {bgt} {you} {hurt} gue|gue gak terima {you} {hurt} gue|{you} pikir enak di{hurt}
{you} {bad}|{you} {bad} {bgt}|dasar {bad}|{you} emang {bad}|{you} tuh {bad}|{bad} {bgt} {you}|orang {bad} kayak {you}|temen {bad}|mulut {you} {bad}|kelakuan {you} {bad}
{you} ngancurin {loss} gue|{you} ngerusak {loss} gue|{loss} gue ancur gara gara {you}|{loss} gue ilang gara gara {you}|mana {loss} gue|{you} nyolong {loss} gue|{you} ngambil {loss} gue|{you} bawa kabur {loss} gue|jangan bawa bawa {loss} gue|gara gara {you} gue nangis|gara gara {you} gue rugi|semua gara gara {you}|gue dipecat gara gara {you}|gue diputusin gara gara {you}|gue nangis tiap malem
{go} {you}|{go} dari hidup gue|{go} sana|gue block {you}|jangan chat gue lagi|jangan telpon gue|jangan muncul lagi di depan gue|gue gak mau kenal {you} lagi|kita selesai|gak usah minta maaf|gue gak bakal maafin {you}|nyesel gue kenal {you}|nyesel gue percaya sama {you}|nyesel gue nolongin {you}|awas aja {you}|liat aja nanti|gue bales {you}|tanggung jawab {you}|gak usah banyak alesan|alesan mulu {you}|janji doang {you}|{you} ingkar janji|{you} kabur dari utang|bayar utang {you}|utang gak dibayar bayar|gak lucu tau gak|gue serius ya|gak usah ketawa|berisik {you}|gue lagi gak mood|gue udah gak tahan"""
CONTEXT["id"]["BANTER"] += """
gue {fond} {bgt} sama {you}|gue {fond} sama {you}|{fond} gue sama {you}|{fond} {bgt} gue|jujur gue {fond} sama {you}|{fond} deh sama {you}|gue {fond} liat {you}
{funny} {bgt} {you}|{you} {funny} {bgt}|{funny} sih {you}|{funny} {bgt} sumpah|{funny} {bgt} jokes {you}|{funny} {bgt} videonya|foto {you} {funny} {bgt}|cerita {you} {funny}|gue ketawa mulu|gue ketawa sampe nangis|sampe sakit perut ketawa|ketawa gue liat {you}|becanda|becanda doang|canda|canda doang|bercanda kok|jangan baper|{lol} {funny}
{nice} {bgt} {you}|{nice} {bgt} {you} hari ini|tumben {nice}|makin {nice} aja {you}|{you} {nice} juga ternyata|cie {nice}|cie makin {nice}|{nice} amat|{you} emang {nice}
{you} {friend} gue|{you} emang {friend} terbaik|{friend} terbaik gue|punya {friend} kayak {you} seru|untung punya {friend} kayak {you}|{you} {friend} paling setia|kita {friend} selamanya
{hang} yuk|{hang} lagi yuk|kapan {hang}|kapan kita {hang}|ayo {hang}|udah lama gak {hang}|seru {bgt} {hang} kemaren|{hang} sama {you} seru|{hang} nanti malem|gue ikut {hang} ya|ditunggu {hang}nya
{treat} dong|{treat} gue dong|sini gue {treat}|makasih udah {treat}|makasih ya udah {treat} gue|kapan {treat} gue|nanti gue {treat}|asik ada yang {treat}|makasih ya|makasih {bgt}|makasih kadonya|makasih udah dateng|makasih udah nemenin
cie {win}|cie yang {win}|selamat {win}|selamat ya udah {win}|akhirnya {win} juga {you}|{win} gak bilang bilang|gak nyangka {you} {win}|semoga {win}|sini peluk|peluk dulu sini|muach|sukses terus ya|sehat selalu ya|{you} bisa aja|bisa aja bikin gue seneng|anjay {nice}|eh ketauan|ketauan ya {you}|modus {bgt} {you}"""

# Clauses that say nothing about mood themselves. Trained heavily with a clear mood beside
# them, so the neighbouring words are what decides.
MOOD_ONLY = ["{S} {you}", "ah {S} {you}", "{S}", "ah {S}", "dasar {S}", "{S} emang {you}", "emang {S} {you}", "{you} {S}", "{S} {you} ya", "{S} {you} ah", "{you} emang {S}", "{S} {you} emang"]


def mood_pair(rng, forms, written=None):
    """(text, start, end, lemma, sense): a mood sentence next to a neutral swear clause."""
    if rng.random() < .1:       # nothing else in the message: a sigh, or a light jab at a friend
        clause, sense = rng.choice([("ah {S}", "TAG"), ("ah {S}", "TAG"), ("yah {S}", "TAG"), ("ah {S} {you}", "BANTER")])
        lemma = rng.choice(["anjing", "babi", "monyet", "bangsat", "kontol", "memek", "asu", "setan", "kampret", "sialan", "tai"])
        text = fill(clause, rng) + rng.choice(["", "", ".", "!"])
        w, i = rng.choice(forms[lemma]), text.index("{S}")
        return text.replace("{S}", w), i, i + len(w), lemma, sense
    sense = rng.choice(["MAD", "BANTER"])
    lemma = rng.choice(["anjing", "anjing", "babi", "monyet", "bangsat", "kontol", "goblok", "memek", "bajingan", "asu", "setan", "kampret", "sialan", "tai"])
    said = [fill(rng.choice(MOOD_CLAUSES[sense]), rng) for _ in range(rng.choice([1, 1, 1, 2]))]
    if written and rng.random() < .5:            # a sentence from data/mood_id.jsonl instead
        said = [rng.choice(written[sense])]
    if rng.random() < .25:
        said.insert(0, fill(rng.choice(split(CONTEXT["id"]["NEUTRAL"])), rng))
    clause = fill(rng.choice(MOOD_ONLY), rng)
    parts = said + [clause] if rng.random() < .85 else [clause] + said
    text = parts[0]
    for x in parts[1:]:
        text += rng.choice([" ", ", ", ". ", "! ", "? ", ". "]) + x
    w, i = rng.choice(forms[lemma]), text.index("{S}")
    return text.replace("{S}", w), i, i + len(w), lemma, sense


# How likely each mood of neighbouring sentence is: (before, after)
MOODS = {
    "KEEP": {None: 5, "NEUTRAL": 4, "MAD": .6, "BANTER": .8}, "WOW": {None: 5, "NEUTRAL": 3, "BANTER": .8},
    "TAG": {None: 6, "NEUTRAL": 3, "BANTER": .5}, "VERY": {None: 6, "NEUTRAL": 3, "BANTER": .8, "MAD": .5},
    "OOPS": {None: 5, "OOPS": 4, "NEUTRAL": 2}, "BANTER": {None: 1.2, "BANTER": 9}, "MAD": {None: 1.6, "MAD": 9},
    "THING": {None: 6, "NEUTRAL": 4, "BANTER": .5, "MAD": .3},
}
# These clauses read as friendly or neutral unless the mood says otherwise,
# so the angry copy always gets an angry neighbour.
AMBIGUOUS = {"{S} {you}", "ah {S} {you}", "ah {S}", "{S} emang {you}", "bangun {S}", "gue {neg} peduli {S}", "{S} semua", "yah {S}"}


def split(block):
    return [x.strip() for x in re.split(r"[|\n]", block) if x.strip()]


def fill(t, rng):
    return re.sub(r"\{(\w+)\}", lambda m: m.group() if m.group(1) == "S" else rng.choice(SLOTS[m.group(1)]), t)


MOOD_CLAUSES = {m: split(CONTEXT["id"][m]) for m in ("MAD", "BANTER")}


def pick(d, rng):
    return rng.choices(list(d), list(d.values()))[0]


def sentence(lang, sense, lemma, clause, rng):
    mood = pick(MOODS[sense], rng)
    if clause in AMBIGUOUS and sense == "MAD":
        mood = "MAD"
    sep = lambda: rng.choice([" ", " ", ", ", ". ", ". ", "! ", "? "])
    out = fill(clause, rng)
    if mood:
        side = rng.random()
        n = lambda: sep().join(fill(rng.choice(split(CONTEXT[lang][mood])), rng) for _ in range(rng.choice([1, 1, 2])))
        if side < .75 or (clause in AMBIGUOUS and sense == "MAD"):
            out = n() + sep() + out
        if side >= .65:
            out = out + sep() + n()
    if rng.random() < .15 and sense not in ("KEEP", "THING"):
        out = re.sub(r"\{S\}", "{S},", out, count=1)
    return out + rng.choice(["", "", "", ".", "!", "?"]).replace("?", "?" if sense in ("KEEP", "WOW", "TAG") else "")


def generate(n, rng, forms, allowed_sense):
    """Yield (text, start, end, lemma, sense). Balanced over language, sense, lemma group."""
    for _ in range(n):
        lang = rng.choice(["id", "en"])
        senses = CLAUSES[lang]
        sense = rng.choices(list(senses), [{"TAG": .3 if lang == "en" else 1.2, "MAD": 1.3, "KEEP": 1.2}.get(s, 1) for s in senses])[0]
        groups = senses[sense]
        lemmas, block = rng.choices(groups, [len(split(b)) ** .5 * (1 if len(l) < 6 else 1.6) for l, b in groups])[0]
        lemma = rng.choice([l for l in lemmas if allowed_sense(l, sense)] or [None])
        if lemma is None:
            continue
        clause = rng.choice(split(block))
        text = sentence(lang, sense, lemma, clause, rng)
        w = rng.choice(forms[lemma])
        i = text.index("{S}")
        yield text.replace("{S}", w), i, i + len(w), lemma, sense
