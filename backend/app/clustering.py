import re
from collections import Counter, defaultdict
from .schemas import FeedbackItem, Cluster

STOP = set("the a an and or to of in is it ini itu yang dan di ke dari saya aplikasi app untuk dengan tidak nggak ada bisa saat the app please tolong banget sangat really very this that when after before sejak sudah belum jadi lagi terus kalau karena buat juga akan lebih".split())

TOPIC_HINTS = {
    "bug/error": ["bug","error","crash","gagal","broken","tidak bisa","nggak bisa","rusak","hilang","terhapus","stuck","macet","timeout","tidak berfungsi","tidak muncul","gagal login","gagal masuk","can't","cannot","doesn't work"],
    "performance": ["lambat","slow","lemot","lag","loading","cepat","fast","berat","boros baterai","panas","freeze","hang"],
    "pricing": ["mahal","harga","price","expensive","bayar","langganan","subscription","diskon","promo","gratis","refund","tagihan"],
    "ux/usability": ["susah","sulit","bingung","confusing","mudah","easy","ribet","tampilan","desain","navigasi","tombol","menu","membingungkan","intuitif"],
    "feature request": ["fitur","feature","tambah","add","request","tolong","mohon","dark mode","mode gelap","export","ekspor","import","integrasi","widget","notifikasi"],
    "account/login": ["login","masuk","daftar","register","akun","account","password","kata sandi","otp","verifikasi","logout"],
    "data/sync": ["sinkron","sync","data","backup","cadangan","tersimpan","save","cloud","perangkat","device"],
}

SEVERITY_HINTS = {
    "critical": ["data hilang","kehilangan data","terhapus sendiri","tidak bisa login","gagal login","gagal masuk","crash","kehilangan","pembayaran gagal","uang","terpotong","security","keamanan","bocor"],
    "high": ["error","gagal","tidak bisa","nggak bisa","broken","rusak","stuck","timeout","tidak berfungsi","tidak muncul"],
}

TOPIC_ACTIONS = {
    "bug/error": "Reproduksi bug dari contoh feedback, buat tiket perbaikan, dan tambahkan tes regresi.",
    "performance": "Profiling jalur lambat yang disebut pengguna, tetapkan target waktu muat, ukur ulang setelah optimasi.",
    "pricing": "Tinjau persepsi harga: uji tier/komunikasi nilai, pertimbangkan promo atau paket tim kecil.",
    "ux/usability": "Uji alur yang membingungkan dengan 3–5 pengguna, sederhanakan label/tombol yang paling sering disebut.",
    "feature request": "Validasi permintaan dengan hitungan suara pengguna, masukkan ke roadmap bila selaras dengan produk.",
    "account/login": "Audit alur masuk/daftar, perbaiki pesan error dan jalur pemulihan akun.",
    "data/sync": "Audit jalur sinkronisasi dan penyimpanan, tambahkan indikator status simpan yang jelas.",
    "other": "Baca contoh feedback, kelompokkan manual bila perlu, lalu putuskan tindak lanjut.",
}


def _topic(text: str) -> str:
    t = text.lower()
    best, hits = "other", 0
    for topic, kws in TOPIC_HINTS.items():
        h = sum(1 for k in kws if k in t)
        if h > hits:
            best, hits = topic, h
    if hits:
        return best
    words = [w for w in re.findall(r"[a-z]{3,}", t) if w not in STOP]
    return words[0] if words else "other"


def _keywords(group: list[FeedbackItem], limit: int = 5) -> list[str]:
    counter: Counter = Counter()
    for g in group:
        for w in re.findall(r"[a-z]{3,}", g.text.lower()):
            if w not in STOP:
                counter[w] += g.duplicate_count
    return [w for w, _ in counter.most_common(limit)]


def _severity(group: list[FeedbackItem]) -> tuple[int, str]:
    """Return (bonus points, label)."""
    blob = " ".join(g.text.lower() for g in group)
    if any(k in blob for k in SEVERITY_HINTS["critical"]):
        return 25, "kritis"
    if any(k in blob for k in SEVERITY_HINTS["high"]):
        return 12, "tinggi"
    return 0, "normal"


def _extractive_summary(topic: str, group: list[FeedbackItem], keywords: list[str], breakdown: Counter) -> str:
    total = sum(g.duplicate_count for g in group)
    neg = sum(g.duplicate_count for g in group if g.sentiment == "negative")
    pos = sum(g.duplicate_count for g in group if g.sentiment == "positive")
    kw = ", ".join(keywords[:3]) if keywords else topic
    if neg > pos:
        tone = "didominasi keluhan"
    elif pos > neg:
        tone = "didominasi respons positif"
    else:
        tone = "campuran"
    return f"{total} feedback tentang {topic} ({tone}); kata kunci: {kw}."


def _tier(score: float) -> str:
    if score >= 75:
        return "P0"
    if score >= 50:
        return "P1"
    if score >= 30:
        return "P2"
    return "P3"


def cluster_items(items: list[FeedbackItem]) -> list[Cluster]:
    groups: dict[str, list[FeedbackItem]] = defaultdict(list)
    for it in items:
        groups[_topic(it.text)].append(it)
    clusters = []
    for i, (topic, group) in enumerate(sorted(groups.items(), key=lambda kv: -sum(g.duplicate_count for g in kv[1]))):
        breakdown: Counter = Counter()
        for g in group:
            breakdown[g.sentiment or "neutral"] += g.duplicate_count
        total = sum(g.duplicate_count for g in group)
        neg_ratio = breakdown.get("negative", 0) / max(total, 1)
        sev_bonus, sev_label = _severity(group)
        volume = min(45.0, total * 6)
        priority = round(min(100.0, volume + neg_ratio * 30 + sev_bonus), 1)
        tier = _tier(priority)
        reason_bits = [f"{total} item", f"{breakdown.get('negative', 0)} negatif"]
        if sev_label != "normal":
            reason_bits.append(f"severity {sev_label}")
        if neg_ratio >= 0.5:
            reason_bits.append("banyak keluhan, tangani dulu")
        keywords = _keywords(group)
        clusters.append(Cluster(
            id=f"c{i+1}", label=topic,
            summary=_extractive_summary(topic, group, keywords, breakdown),
            item_ids=[g.id for g in group], count=total,
            sentiment_breakdown=dict(breakdown), priority_score=priority,
            priority_tier=tier,
            priority_reason=" — ".join(reason_bits),
            suggested_action=TOPIC_ACTIONS.get(topic, TOPIC_ACTIONS["other"]),
            keywords=keywords,
            sample_quotes=[g.text[:160] for g in group[:3]],
        ))
    return sorted(clusters, key=lambda c: -c.priority_score)
