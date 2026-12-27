"""Qwen writes Indonesian mood sentences (no swears). train.py puts a neutral swear clause beside each.
Output: data/mood_id.jsonl. Topics used in the test set are left out on purpose."""
import json, random, re, sys
from pathlib import Path

from mlx_lm import batch_generate, load
from mlx_lm.sample_utils import make_sampler

sys.path.insert(0, str(Path(__file__).parent))
from lexicon import SURFACE
from tokens import tokenize

TOPICS = {
    "MAD": "temen yang ngerusakin motor|orang yang nyerobot antrian|tetangga yang berisik tengah malem|adek yang ngambil barang tanpa izin|mantan yang ganggu terus|bos yang motong gaji|temen kelompok yang gak ngerjain tugas|orang yang ngehina keluarga|temen yang batalin janji mendadak|penjual online yang nipu|orang yang nabrak lalu kabur|pacar yang cuek berhari hari|temen yang ngomongin di belakang|orang yang ngerendahin kerjaan orang|temen yang cuma dateng pas butuh|kakak yang sok ngatur|orang yang ngancem|temen yang ngaku ngaku hasil kerja|orang yang buang sampah sembarangan|temen yang ngilangin barang pinjaman|orang yang mukul temen|pacar yang posesif|temen yang telat dua jam|orang yang ngebentak nyokap|supir yang ugal ugalan|temen yang ngebocorin chat pribadi|orang yang gak mau minta maaf|sahabat yang berkhianat|orang yang ngejek fisik|temen kos yang jorok|orang yang nuduh nyuri|temen yang selalu bikin alasan|pacar yang bohong soal kerjaan|orang yang ngerebut pacar|rekan kerja yang malas|orang yang gak ngehargain waktu".split("|"),
    "BANTER": "temen yang salah kostum|temen yang ketiduran di kelas|ngajak makan mie ayam|temen yang baru potong rambut|temen yang jago masak|ngajak karaoke|temen yang gagal diet|temen yang baru dapet kerja|kangen temen lama|temen yang kepleset|temen yang selera musiknya aneh|temen yang selalu laper|temen yang baru beli motor|temen yang ketauan stalking gebetan|ngajak liburan ke pantai|temen yang nyanyi fals|temen yang salah kirim stiker|temen yang takut kecoa|makasih udah dianterin pulang|temen yang baru wisuda|ngajak nonton bioskop|temen yang bucin|temen yang males mandi|muji baju baru temen|temen yang sok pinter|ngajak olahraga bareng|temen yang suka gombal|temen yang lupa jalan pulang|temen yang jomblo lama|temen yang bawain oleh oleh|temen yang pelit|temen yang ngorok|temen yang cerita lucu|temen yang jadi panitia|temen yang salah masuk toilet|video joget temen".split("|"),
}
MOOD = {"MAD": "marah beneran ke lawan bicara", "BANTER": "bercanda, ngeledek, dan akrab ke temen"}
PROMPT = ("Tulis 15 kalimat chat WhatsApp anak muda Jakarta ({w}), huruf kecil, tanpa emoji, 3 sampai 10 kata, tentang {k}. "
          "Suasananya jelas {m}. Jangan pakai kata kasar. Kosakatanya beda beda dan kalimatnya masuk akal. Satu kalimat per baris, tanpa nomor.")

model, tok = load("mlx-community/Qwen3.5-9B-MLX-4bit")
jobs = [(s, k, w) for s, ks in TOPICS.items() for k in ks for w in ("gue/lu", "gue/lu", "aku/kamu")]
random.Random(2).shuffle(jobs)
out = {}
for i in range(0, len(jobs), 24):
    ids = [tok.apply_chat_template([{"role": "user", "content": PROMPT.format(w=w, k=k, m=MOOD[s])}], add_generation_prompt=True, enable_thinking=False) for s, k, w in jobs[i:i + 24]]
    for (s, k, w), text in zip(jobs[i:i + 24], batch_generate(model, tok, ids, max_tokens=350, sampler=make_sampler(temp=0.7, top_p=0.9)).texts):
        for l in text.splitlines():
            l = re.sub(r"^\s*(\d+[.)]|[-*])\s*", "", l).strip().lower().strip('".!')
            if 2 <= len(l.split()) <= 12 and l.isascii() and not any(t in SURFACE for t, *_ in tokenize(l)):
                out[l] = s
    print(i, len(out), flush=True)
(Path(__file__).parent.parent / "data/mood_id.jsonl").write_text("\n".join(json.dumps({"text": t, "sense": s}) for t, s in out.items()) + "\n")
