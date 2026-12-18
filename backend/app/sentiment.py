import re

POS = {"bagus","great","love","suka","cepat","fast","helpful","mudah","easy","awesome","keren","mantap","puas","senang","nyaman","smooth","lancar","stabil","membantu","recommended","terbaik","sempurna","intuitif","bersih","rapi","akurat"}
NEG = {"lambat","slow","bug","error","gagal","fail","buruk","bad","kecewa","crash","broken","susah","sulit","mahal","expensive","lemot","rusak","hilang","parah","jelek","mengecewakan","frustasi","annoying","terrible","awful","useless","stuck","macet","down","timeout","berat","boros","boring","membingungkan","ribet","payah"}
NEGATORS = {"tidak","nggak","gak","ga","bukan","no","not","never","jangan","belum","tanpa"}

# Frasa negatif majemuk yang harus dicek sebelum negasi per kata.
NEG_PHRASES = ["tidak bisa","nggak bisa","gak bisa","tidak berfungsi","tidak jalan","tidak muncul","tidak tersimpan","tidak terhubung","data hilang","kehilangan data","tidak dapat","gagal login","gagal masuk","tidak bisa login","tidak bisa masuk","can't","cannot","doesn't work","not working","won't load","kehilangan","terhapus sendiri"]
POS_PHRASES = ["tidak lambat","tidak lemot","nggak lambat","no longer slow","sudah cepat","makin cepat","lebih cepat","jauh lebih baik","much better","sudah membaik","sudah lancar","tidak error lagi","sudah tidak error"]


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z']+", text.lower())


def score_sentiment(text: str):
    t = text.lower()
    pos = 0
    neg = 0
    for p in POS_PHRASES:
        if p in t:
            pos += 2
    for p in NEG_PHRASES:
        if p in t:
            neg += 2
    words = _words(text)
    for i, w in enumerate(words):
        negated = i > 0 and words[i - 1] in NEGATORS
        if w in POS:
            if negated:
                neg += 1
            else:
                pos += 1
        elif w in NEG:
            if negated:
                pos += 1
            else:
                neg += 1
    total = pos + neg
    if total == 0:
        return "neutral", 0.0
    s = (pos - neg) / total
    label = "positive" if s > 0.15 else ("negative" if s < -0.15 else "neutral")
    return label, round(s, 3)


ID_MARKERS = {"tidak","nggak","saya","aplikasi","tolong","kenapa","lambat","gagal","banget","sudah","belum","bisa","untuk","dengan","saat","kalau","jadi","lagi","terus","mohon","terima","kasih"}
EN_MARKERS = {"the","app","please","when","after","before","keeps","really","very","with","this","that","since","update"}


def detect_language(text: str) -> str:
    words = set(_words(text))
    id_hits = len(words & ID_MARKERS)
    en_hits = len(words & EN_MARKERS)
    return "id" if id_hits >= en_hits else "en"
