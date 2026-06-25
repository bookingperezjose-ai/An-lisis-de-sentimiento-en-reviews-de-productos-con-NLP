"""
Analiza sentimiento de reviews.csv con TextBlob.
Genera reviews_sentiment.csv y sentiment_report.xlsx con 4 graficos.
"""
import pandas as pd
from textblob import TextBlob
import re
from collections import Counter
import openpyxl
from openpyxl.chart import PieChart, BarChart, ScatterChart, Reference, Series
from openpyxl.utils.dataframe import dataframe_to_rows

# Stopwords basicas en ingles para el conteo de palabras frecuentes (punto 6)
STOPWORDS = set("""
a an the this that these those is are was were be been being i my me we our
you your he she it its they them their and or but if then so to of in on
for with as at by from up down out over under again further once here there
all any both each few more most other some such no nor not only own same
than too very can will just do does did doing have has had having not
""".split())


def clean_word(w):
    return re.sub(r"[^a-z]", "", w.lower())


def classify_sentiment(polarity):
    """Clasifica positivo/negativo/neutro segun umbral estandar de polaridad."""
    if polarity > 0.1:
        return "Positivo"
    elif polarity < -0.1:
        return "Negativo"
    else:
        return "Neutro"


def top_words(reviews_series, n=10):
    counter = Counter()
    for text in reviews_series:
        for raw_word in text.split():
            word = clean_word(raw_word)
            if word and word not in STOPWORDS and len(word) > 2:
                counter[word] += 1
    return counter.most_common(n)


def main():
    df = pd.read_csv("reviews.csv")

    # 1 y 2: sentimiento + polaridad por review
    polarities = []
    sentiments = []
    for text in df["Review"]:
        blob = TextBlob(text)
        pol = round(blob.sentiment.polarity, 3)
        polarities.append(pol)
        sentiments.append(classify_sentiment(pol))

    df["Polaridad"] = polarities
    df["Sentimiento"] = sentiments

    df.to_csv("reviews_sentiment.csv", index=False, encoding="utf-8")
    print(f"OK: reviews_sentiment.csv generado ({len(df)} filas).")

    # 3: correlacion rating vs sentimiento predicho
    correlacion = df["Rating"].corr(df["Polaridad"])
    print(f"Correlacion Rating-Polaridad: {correlacion:.3f}")

    # 4: sentimiento promedio por producto
    por_producto = df.groupby("Producto")["Polaridad"].mean().round(3).reset_index()
    por_producto.columns = ["Producto", "Polaridad_Promedio"]

    # 5: sentimiento promedio por rating
    por_rating = df.groupby("Rating")["Polaridad"].mean().round(3).reset_index()
    por_rating.columns = ["Rating", "Polaridad_Promedio"]

    # 6: top palabras positivas vs negativas
    positivos = df[df["Sentimiento"] == "Positivo"]["Review"]
    negativos = df[df["Sentimiento"] == "Negativo"]["Review"]
    top_pos = top_words(positivos, 10)
    top_neg = top_words(negativos, 10)

    # Distribucion de sentimientos (para pie chart)
    distribucion = df["Sentimiento"].value_counts().reset_index()
    distribucion.columns = ["Sentimiento", "Cantidad"]

    # ---- Construir Excel ----
    wb = openpyxl.Workbook()

    # Hoja 1: Tabla principal
    ws_data = wb.active
    ws_data.title = "Reviews_Analisis"
    for row in dataframe_to_rows(df[["ID", "Producto", "Rating", "Sentimiento", "Polaridad", "Review"]], index=False, header=True):
        ws_data.append(row)
    ws_data.column_dimensions["F"].width = 60
    for col in ["A", "B", "C", "D", "E"]:
        ws_data.column_dimensions[col].width = 14

    # Hoja 2: Distribucion (data + pie chart)
    ws_dist = wb.create_sheet("Distribucion_Sentimiento")
    for row in dataframe_to_rows(distribucion, index=False, header=True):
        ws_dist.append(row)
    pie = PieChart()
    pie.title = "Distribucion de Sentimientos"
    data = Reference(ws_dist, min_col=2, min_row=1, max_row=len(distribucion) + 1)
    cats = Reference(ws_dist, min_col=1, min_row=2, max_row=len(distribucion) + 1)
    pie.add_data(data, titles_from_data=True)
    pie.set_categories(cats)
    ws_dist.add_chart(pie, "D2")

    # Hoja 3: Por producto (data + bar chart)
    ws_prod = wb.create_sheet("Sentimiento_por_Producto")
    for row in dataframe_to_rows(por_producto, index=False, header=True):
        ws_prod.append(row)
    bar = BarChart()
    bar.title = "Polaridad Promedio por Producto"
    bar.y_axis.title = "Polaridad (-1 a +1)"
    bar.x_axis.title = "Producto"
    data = Reference(ws_prod, min_col=2, min_row=1, max_row=len(por_producto) + 1)
    cats = Reference(ws_prod, min_col=1, min_row=2, max_row=len(por_producto) + 1)
    bar.add_data(data, titles_from_data=True)
    bar.set_categories(cats)
    ws_prod.add_chart(bar, "D2")

    # Hoja 4: Correlacion rating vs sentimiento (scatter)
    ws_corr = wb.create_sheet("Correlacion_Rating_Sentimiento")
    ws_corr.append(["Rating", "Polaridad"])
    for _, r in df[["Rating", "Polaridad"]].iterrows():
        ws_corr.append([r["Rating"], r["Polaridad"]])
    ws_corr["D1"] = "Correlacion (Pearson):"
    ws_corr["E1"] = round(correlacion, 3)
    ws_corr["D2"] = "Promedio por rating:"
    for i, r in por_rating.iterrows():
        ws_corr.cell(row=3 + i, column=4, value=f"Rating {int(r['Rating'])}")
        ws_corr.cell(row=3 + i, column=5, value=r["Polaridad_Promedio"])

    scatter = ScatterChart()
    scatter.title = "Correlacion: Rating vs Polaridad de Sentimiento"
    scatter.x_axis.title = "Rating (estrellas)"
    scatter.y_axis.title = "Polaridad"
    xvalues = Reference(ws_corr, min_col=1, min_row=2, max_row=len(df) + 1)
    yvalues = Reference(ws_corr, min_col=2, min_row=2, max_row=len(df) + 1)
    series = Series(yvalues, xvalues, title="Reviews")
    series.marker.symbol = "circle"
    series.graphicalProperties.line.noFill = True
    scatter.series.append(series)
    ws_corr.add_chart(scatter, "G2")

    # Hoja 5: Top palabras (data + bar chart de positivas)
    ws_words = wb.create_sheet("Top_Palabras")
    ws_words.append(["Palabras_Positivas", "Frecuencia", "", "Palabras_Negativas", "Frecuencia"])
    for i in range(10):
        pos_word, pos_count = top_pos[i] if i < len(top_pos) else ("", "")
        neg_word, neg_count = top_neg[i] if i < len(top_neg) else ("", "")
        ws_words.append([pos_word, pos_count, "", neg_word, neg_count])

    bar_words = BarChart()
    bar_words.title = "Top 10 Palabras en Reviews Positivos"
    bar_words.y_axis.title = "Frecuencia"
    data = Reference(ws_words, min_col=2, min_row=1, max_row=11)
    cats = Reference(ws_words, min_col=1, min_row=2, max_row=11)
    bar_words.add_data(data, titles_from_data=True)
    bar_words.set_categories(cats)
    ws_words.add_chart(bar_words, "G2")

    wb.save("sentiment_report.xlsx")
    print("OK: sentiment_report.xlsx generado con 4 graficos (pie, barras, scatter, top palabras).")
    print(f"\nResumen:")
    print(f"  Correlacion Rating-Polaridad: {correlacion:.3f}")
    print(f"  Distribucion: {dict(zip(distribucion['Sentimiento'], distribucion['Cantidad']))}")
    print(f"  Por producto: {dict(zip(por_producto['Producto'], por_producto['Polaridad_Promedio']))}")


if __name__ == "__main__":
    main()
