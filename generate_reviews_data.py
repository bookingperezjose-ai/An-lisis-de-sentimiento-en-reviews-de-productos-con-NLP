"""
Genera reviews.csv: 300+ reviews sinteticas pero realistas.
Idioma: ingles (requisito tecnico de TextBlob - PT-BR da polaridad 0.0, ver README).
"""
import csv
import random
from datetime import datetime, timedelta

random.seed(42)  # reproducibilidad

PRODUCTOS = ["Notebook", "Mouse", "Teclado", "Fone", "Monitor"]
CLIENTES = ["Alice", "Bob", "Charlie", "David", "Emma", "Frank", "Grace",
            "Henry", "Ivy", "Jack", "Kelly", "Liam", "Mia", "Noah",
            "Olivia", "Peter", "Quinn", "Ryan", "Sarah", "Tom"]

# Banco de frases por sentimiento, para construir reviews de 50-200 palabras
POSITIVE_SENTENCES = [
    "This {p} exceeded all my expectations.",
    "The build quality is excellent and feels very premium.",
    "I am extremely satisfied with this purchase.",
    "Works perfectly and the performance is outstanding.",
    "Best {p} I have ever owned, highly recommend it.",
    "The battery life is amazing and lasts all day.",
    "Setup was incredibly easy and intuitive.",
    "Great value for the price, worth every penny.",
    "The design is sleek and looks fantastic on my desk.",
    "Customer support was responsive and helpful.",
    "I would definitely buy this brand again.",
    "It arrived earlier than expected and well packaged.",
]
NEGATIVE_SENTENCES = [
    "This {p} broke after just two weeks of use.",
    "Terrible build quality, feels cheap and fragile.",
    "I am very disappointed with this purchase.",
    "It barely works and the performance is awful.",
    "Worst {p} I have ever owned, do not recommend.",
    "The battery drains incredibly fast, unacceptable.",
    "Setup was confusing and frustrating.",
    "Overpriced for what you actually get.",
    "The design feels outdated and poorly made.",
    "Customer support never responded to my complaints.",
    "I regret buying this and want a refund.",
    "It arrived damaged and packaging was insufficient.",
]
NEUTRAL_SENTENCES = [
    "This {p} does what it is supposed to do.",
    "The build quality is average, nothing special.",
    "It is an okay purchase, neither good nor bad.",
    "Performance is acceptable for basic daily tasks.",
    "A standard {p}, similar to others in this price range.",
    "Battery life is reasonable, lasts about half a day.",
    "Setup took a normal amount of time.",
    "Price is fair, matches the quality you get.",
    "The design is simple and functional.",
    "Customer support answered but did not solve the issue.",
    "I might consider this brand again, not sure yet.",
    "It arrived on time without major issues.",
]

FILLER_SENTENCES = [
    "I bought this for work and daily use.",
    "I compared several options before choosing this one.",
    "I have been using it for about a month now.",
    "I read several reviews before deciding to purchase.",
    "This was a gift for a family member.",
    "I use it mostly for gaming and entertainment.",
    "I needed a replacement for my old device.",
    "This is my second purchase from this brand.",
]

def build_review(rating, producto):
    """Construye texto de review segun rating, mezclando frases tematicas + filler."""
    if rating >= 4:
        bank = POSITIVE_SENTENCES
    elif rating == 3:
        bank = NEUTRAL_SENTENCES
    else:
        bank = NEGATIVE_SENTENCES

    n_thematic = random.randint(3, 5)
    n_filler = random.randint(1, 3)
    sentences = random.sample(bank, min(n_thematic, len(bank)))
    sentences += random.sample(FILLER_SENTENCES, n_filler)
    random.shuffle(sentences)

    text = " ".join(s.format(p=producto.lower()) for s in sentences)
    return text

def random_date(start_year=2025):
    start = datetime(start_year, 1, 1)
    end = datetime(2026, 6, 25)
    delta = end - start
    return (start + timedelta(days=random.randint(0, delta.days))).strftime("%Y-%m-%d")

def main():
    rows = []
    review_id = 1
    n_reviews = 320  # > 300 requerido

    for _ in range(n_reviews):
        producto = random.choice(PRODUCTOS)
        # Distribucion de ratings realista: mas 4-5 estrellas, algo de 1-2, poco 3
        rating = random.choices([1, 2, 3, 4, 5], weights=[10, 10, 15, 30, 35])[0]
        review_text = build_review(rating, producto)
        cliente = random.choice(CLIENTES)
        fecha = random_date()

        rows.append({
            "ID": review_id,
            "Producto": producto,
            "Rating": rating,
            "Review": review_text,
            "Fecha": fecha,
            "Cliente": cliente,
        })
        review_id += 1

    with open("reviews.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["ID", "Producto", "Rating", "Review", "Fecha", "Cliente"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"OK: reviews.csv generado con {len(rows)} reviews.")
    print(f"Productos: {PRODUCTOS}")
    print(f"Distribucion de ratings: {[(r, sum(1 for row in rows if row['Rating']==r)) for r in range(1,6)]}")

if __name__ == "__main__":
    main()
