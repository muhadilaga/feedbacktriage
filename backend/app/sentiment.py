POS = {"bagus","great","love","suka","cepat","fast","helpful","mudah","easy","awesome","keren","mantap","puas"}
NEG = {"lambat","slow","bug","error","gagal","fail","buruk","bad","kecewa","crash","broken","susah","sulit","mahal","expensive","tidak bisa","nggak bisa","lemot"}

def score_sentiment(text: str):
    t = text.lower()
    pos = sum(1 for w in POS if w in t)
    neg = sum(1 for w in NEG if w in t)
    total = pos + neg
    if total == 0:
        return "neutral", 0.0
    s = (pos - neg) / total
    label = "positive" if s > 0.15 else ("negative" if s < -0.15 else "neutral")
    return label, round(s, 3)

def detect_language(text: str) -> str:
    t = text.lower()
    id_markers = [" tidak "," nggak "," saya "," aplikasi "," tolong "," kenapa "," lambat"," gagal"]
    return "id" if any(m in t for m in id_markers) else "en"
