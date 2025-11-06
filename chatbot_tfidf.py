# chatbot_tfidf.py
import unicodedata
import string
from datetime import datetime

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

FAQ = {
    "bonjour": "Salut ! Comment puis-je t’aider ?",
    "qui es tu": "Je suis un petit chatbot en Python 🤖",
    "aide": "Tu peux me demander l’heure, une blague, ou des infos sur ce projet.",
    "comment ca va": "Super, merci ! Et toi ?",
    "aide projet": "Ce projet illustre un mini chatbot basé sur similarité + quelques règles."
}

def normaliser_texte(t: str) -> str:
    t = t.lower()
    t = unicodedata.normalize("NFKD", t)
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    t = t.translate(str.maketrans("", "", string.punctuation))
    t = " ".join(t.split())
    return t

intentions = list(FAQ.keys())
intentions_norm = [normaliser_texte(x) for x in intentions]

vectorizer = TfidfVectorizer(
    analyzer="word",
    ngram_range=(1, 2),
    min_df=1,
)
X_intentions = vectorizer.fit_transform(intentions_norm)

def repondre(message: str) -> str:
    m_norm = normaliser_texte(message)

    # Règles prioritaires
    if "blague" in m_norm:
        return "Pourquoi les programmeurs confondent Halloween et Noël ? Parce que OCT 31 == DEC 25."
    if "heure" in m_norm:
        return "Il est " + datetime.now().strftime("%H:%M")

    X_msg = vectorizer.transform([m_norm])
    sims = cosine_similarity(X_msg, X_intentions)[0]
    idx_best = sims.argmax()
    score = sims[idx_best]
    best_intent = intentions[idx_best]

    if score >= 0.25:
        return FAQ[best_intent]

    # Suggestions en cas d'incompréhension
    candidats = sorted(zip(sims, intentions), reverse=True)[:3]
    suggest = ", ".join(i for _, i in candidats)
    return f"Je n’ai pas compris. Tu peux essayer: {suggest}"

if __name__ == "__main__":
    print("Chatbot TF-IDF prêt. Tape 'exit' pour quitter.")
    while True:
        msg = input("> ")
        if msg.strip().lower() == "exit":
            break
        print(repondre(msg))
