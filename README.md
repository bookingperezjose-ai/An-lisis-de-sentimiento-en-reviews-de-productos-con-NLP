# Análisis de Sentimiento en Reviews de Productos

Pipeline de NLP básico (TextBlob) que clasifica reviews de productos como
positivo/negativo/neutro, correlaciona con rating y exporta resultados a Excel
con visualizaciones.

## Decisión técnica: idioma del dataset

TextBlob usa un analizador de polaridad basado en un léxico de **inglés**.
Validado empíricamente: en portugués/español devuelve polaridad 0.0 para
prácticamente todo el texto (no reconoce las palabras). Por eso el dataset
sintético se generó en **inglés** — es la única forma de que TextBlob aporte
una clasificación real en vez de ruido. Para análisis de sentimiento en PT-BR
de producción, la alternativa sería un modelo de Hugging Face con corpus en
portugués (ej. `neuralmind/bert-base-portuguese-cased` fine-tuneado), fuera
del alcance de "NLP básico sin ML complejo" que pedía este proyecto.

## Estructura de datos (reviews.csv)

| Columna | Tipo | Descripción |
|---|---|---|
| ID | int | identificador único |
| Producto | str | Notebook, Mouse, Teclado, Fone, Monitor |
| Rating | int | 1 a 5 estrellas |
| Review | str | texto de 50-200 palabras, construido por banco de frases temáticas + filler |
| Fecha | str | YYYY-MM-DD, entre 2025-01-01 y 2026-06-25 |
| Cliente | str | nombre sintético |

320 reviews generadas con distribución de rating realista (más reviews de 4-5
estrellas que de 1-2, como ocurre en e-commerce real).

## Pipeline

```
python3 generate_reviews_data.py   # → reviews.csv
python3 sentiment_analysis.py      # → reviews_sentiment.csv + sentiment_report.xlsx
```

Luego abrir `sentiment_report.xlsx`.

## Qué hace `sentiment_analysis.py`

1. **Sentimiento por review**: `TextBlob(texto).sentiment.polarity` → clasificado
   como Positivo (>0.1), Negativo (<-0.1), Neutro (resto).
2. **Score de polaridad**: valor continuo -1 a +1, guardado por review.
3. **Correlación Rating vs Polaridad**: Pearson, calculada con `df.corr()`.
4. **Promedio de polaridad por producto**: `groupby("Producto")`.
5. **Promedio de polaridad por rating**: `groupby("Rating")` — responde directamente
   si los reviews de 1 estrella son negativos en polaridad detectada.
6. **Top 10 palabras** en reviews positivos vs negativos, con stopwords en inglés
   filtradas (conteo simple, sin TF-IDF).

## Resultados de esta corrida

- Correlación Rating-Polaridad: **0.829**.
- Distribución: 234 Positivo / 47 Negativo / 39 Neutro (de 320 reviews).
- Todos los productos muestran polaridad promedio positiva (0.16 a 0.26), porque
  la distribución de ratings está sesgada hacia 4-5 estrellas — comportamiento
  esperado en e-commerce real, no es un error del análisis.

### Nota sobre la Correlación Rating-Polaridad (0.829)

Esta cifra **no debe interpretarse como una validación de la capacidad de
TextBlob**, sino como una medida de la consistencia del script generador.
Dado que el texto se construyó a partir del rating (usando bancos de frases
predefinidas por sentimiento — ver `generate_reviews_data.py`), la correlación
es **circular por diseño**: el script de generación codifica el sentimiento
en el texto, y TextBlob simplemente lo detecta de vuelta. Es un test de
integridad de datos (el pipeline es internamente consistente), no un insight
analítico sobre comportamiento real de clientes.

## Archivos generados

- `reviews.csv` — dataset bruto
- `reviews_sentiment.csv` — dataset + Polaridad + Sentimiento
- `sentiment_report.xlsx` — 5 hojas: tabla completa, distribución (pie),
  por producto (barras), correlación (scatter), top palabras (barras)

## Limitación declarada

[⚠️ PROBABLE] Los umbrales de clasificación (>0.1 / <-0.1) son estándar de
mercado para TextBlob, pero no fueron calibrados contra un ground truth humano
en este dataset — es una aproximación razonable, no una validación estadística.

## Corrección post-auditoría

Una auditoría externa señaló dos fallos reales, corregidos en esta versión:

1. **Inconsistencia geográfica**: la v1 usaba nombres de cliente brasileños
   (Ana, Thiago, Vitória) con reviews en inglés — incoherente con un mercado
   objetivo brasileño. Corregido: nombres anglosajones genéricos, consistentes
   con el idioma del texto.
2. **Correlación circular sin advertencia**: la v1 reportaba 0.829 como
   resultado sin aclarar que es un artefacto del diseño del generador, no una
   medida de capacidad analítica real. Ver nota arriba.

## Para LinkedIn

> Análisis de sentimiento en 300+ reviews de productos usando NLP básico
> (TextBlob). Clasificación automática (positivo/negativo/neutro), correlación
> con rating, visualización en Excel.
