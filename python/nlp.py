"""Small, self-contained examples of common NLP preprocessing techniques."""

from __future__ import annotations

import argparse
import re
from collections.abc import Sequence

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import (
    ENGLISH_STOP_WORDS,
    CountVectorizer,
    TfidfVectorizer,
)


REVIEWS = [
    "I love this phone! The battery life is amazing.",
    "Terrible camera quality, but the battery lasts long.",
    "Excellent performance and great camera.",
    "Battery life could be better, but overall good value.",
    "Camera is sharp and the battery is decent.",
]


def preprocess_text(text: str, *, remove_stopwords: bool = False) -> str:
    """Lowercase text, replace punctuation with spaces, and optionally remove stopwords."""
    if not isinstance(text, str):
        raise TypeError(f"text must be a string, got {type(text).__name__}")

    normalized = re.sub(r"[^\w\s]", " ", text.lower())
    tokens = normalized.split()
    if remove_stopwords:
        tokens = [token for token in tokens if token not in ENGLISH_STOP_WORDS]
    return " ".join(tokens)


def make_frequency_table(
    reviews: Sequence[str], *, remove_stopwords: bool = False, limit: int = 10
) -> pd.DataFrame:
    """Count terms across reviews and return the most frequent terms first."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    if not reviews:
        raise ValueError("provide at least one review")

    cleaned = [
        preprocess_text(review, remove_stopwords=remove_stopwords)
        for review in reviews
    ]
    vectorizer = CountVectorizer()
    matrix = vectorizer.fit_transform(cleaned)
    counts = np.asarray(matrix.sum(axis=0)).ravel()
    words = vectorizer.get_feature_names_out()
    order = np.argsort(counts)[::-1][:limit]
    return pd.DataFrame(
        {"term": words[order], "count": counts[order].astype(int)}
    )


def show_examples(*, plot: bool = False) -> None:
    """Print a bag-of-words table, TF-IDF values, and optional plots."""
    cleaned_reviews = [preprocess_text(review) for review in REVIEWS]

    count_vectorizer = CountVectorizer()
    count_matrix = count_vectorizer.fit_transform(cleaned_reviews)
    bow = pd.DataFrame(
        count_matrix.toarray(),
        columns=count_vectorizer.get_feature_names_out(),
        index=[f"review_{number}" for number in range(1, len(REVIEWS) + 1)],
    )

    tfidf_vectorizer = TfidfVectorizer()
    tfidf_matrix = tfidf_vectorizer.fit_transform(cleaned_reviews)
    tfidf = pd.DataFrame(
        tfidf_matrix.toarray(),
        columns=tfidf_vectorizer.get_feature_names_out(),
        index=bow.index,
    )

    print("Bag-of-words vocabulary:")
    print(", ".join(count_vectorizer.get_feature_names_out()))
    print("\nBag-of-words counts (rows are reviews, columns are terms):")
    print(bow.to_string())
    print("\nTF-IDF values (rounded):")
    print(tfidf.round(2).to_string())

    print("\nMost frequent terms, including stopwords:")
    print(make_frequency_table(REVIEWS).to_string(index=False))
    print("\nMost frequent terms, with English stopwords removed:")
    print(make_frequency_table(REVIEWS, remove_stopwords=True).to_string(index=False))

    if plot:
        with_stopwords = make_frequency_table(REVIEWS, limit=10)
        without_stopwords = make_frequency_table(
            REVIEWS, remove_stopwords=True, limit=10
        )
        top_terms = without_stopwords["term"].tolist()
        heatmap_data = bow.reindex(columns=top_terms, fill_value=0)

        figure, axes = plt.subplots(1, 3, figsize=(16, 5))
        sns.barplot(data=with_stopwords, x="term", y="count", ax=axes[0])
        axes[0].set_title("Term counts (with stopwords)")
        axes[0].tick_params(axis="x", rotation=45)

        sns.barplot(data=without_stopwords, x="term", y="count", ax=axes[1])
        axes[1].set_title("Term counts (without stopwords)")
        axes[1].tick_params(axis="x", rotation=45)

        sns.heatmap(heatmap_data, annot=True, fmt="d", cmap="Blues", ax=axes[2])
        axes[2].set_title("Bag-of-words counts")
        axes[2].set_xlabel("Terms")
        axes[2].set_ylabel("Reviews")

        figure.tight_layout()
        plt.show()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--plot",
        action="store_true",
        help="display frequency charts and a bag-of-words heatmap",
    )
    arguments = parser.parse_args()
    show_examples(plot=arguments.plot)


if __name__ == "__main__":
    main()
