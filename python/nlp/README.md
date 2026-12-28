# Natural Language Processing with Python

These notes collect the NLP concepts and examples from class in one place. Each
example names its inputs and setup so it can be run outside a course notebook.
The core examples are also in [`../nlp.py`](../nlp.py).

## 1. Set up and run the core examples

Use Python 3.10 or newer. From the repository root, create an environment and
install the packages used by the runnable script:

```bash
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on macOS/Linux, or
`.venv\Scripts\activate` on Windows. Then install and run:

```bash
python -m pip install -r python/nlp/requirements.txt
python python/nlp.py
```

To also display the charts:

```bash
python python/nlp.py --plot
```

The script uses a small list of example phone reviews. It does not need a
course notebook, a hidden variable, a downloaded dataset, or a model account.
The optional model examples later in these notes have separate, larger
dependencies and may download model files the first time they run.

## 2. Text preprocessing

Preprocessing transforms raw text into a consistent form before analysis.
Common operations include lowercasing, tokenization, punctuation handling,
stopword filtering, stemming, and lemmatization. The right choices depend on
the task: for example, removing `not` can reverse the meaning of a sentiment
review.

The runnable script's `preprocess_text` lowercases text, replaces punctuation
with spaces, and optionally removes scikit-learn's English stopword list. It
raises a `TypeError` for non-string input rather than silently hiding bad data.

### Tokenization with NLTK

Tokenization splits text into sentences or words. NLTK's tokenizer data must be
downloaded once for the environment. Newer NLTK releases may require
`punkt_tab` in addition to `punkt`.

```python
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize

for resource in ("punkt", "punkt_tab"):
    nltk.download(resource, quiet=True)

text = "NLP is useful. It helps computers work with language."
sentences = sent_tokenize(text)
words = word_tokenize(text)
print(sentences)
print(words)
```

To remove stopwords with NLTK, download its English word list as well:

```python
nltk.download("stopwords", quiet=True)
from nltk.corpus import stopwords

english_stopwords = set(stopwords.words("english"))
content_words = [word.lower() for word in words
                 if word.isalpha() and word.lower() not in english_stopwords]
print(content_words)
```

Stopwords are common words such as `the` and `is`. Removing them can help with
some frequency analyses, but should not be done automatically: words such as
`not` and `never` are important to sentiment and meaning.

### Filtering tokens and matching patterns

Python string methods can filter tokens without a regular expression:

```python
from nltk.tokenize import word_tokenize

my_string = "hello42"
print(my_string.isalpha())  # False: contains digits
print(my_string.isdigit())  # False: contains letters
print(my_string.isalnum())  # True: contains only letters and digits

reviews = ["I loved this movie!", "Not a good film."]
word_tokens = [word_tokenize(review) for review in reviews]
cleaned_tokens = [
    [word for word in tokens if word.isalpha()]
    for tokens in word_tokens
]
print(cleaned_tokens[0])
```

These string methods distinguish alphabetic tokens, alphanumeric tokens, and
digit-only tokens. `isalpha()` and `isalnum()` exclude punctuation:

```python
tweets_list = ["Love this phone! 5 stars.", "Battery lasts 2 days."]
tweet_tokens = [word_tokenize(tweet) for tweet in tweets_list]
letters = [[word for word in item if word.isalpha()] for item in tweet_tokens]
letters_and_digits = [
    [word for word in item if word.isalnum()] for item in tweet_tokens
]
digits = [[word for word in item if word.isdigit()] for item in tweet_tokens]
print("Alphabetic tokens:", letters[-1])
print("Alphanumeric tokens:", letters_and_digits[-1])
print("Digit tokens:", digits[-1])
```

Regular expressions are useful when a pattern is more specific. For example,
match a hashtag followed by one or more English letters:

```python
import re

text = "#Wonderfulday"
match = re.search(r"#[A-Za-z]+", text)
if match:
    print(match.group())  # #Wonderfulday
```

### Stemming and lemmatization

Stemming heuristically strips word endings and can produce a fragment.
Lemmatization uses a vocabulary and grammatical information to return a
dictionary form. NLTK's WordNet lemmatizer defaults to treating tokens as
nouns; provide a part of speech when it matters.

```python
import nltk
from nltk.stem import PorterStemmer, WordNetLemmatizer

for resource in ("wordnet", "omw-1.4"):
    nltk.download(resource, quiet=True)

stemmer = PorterStemmer()
lemmatizer = WordNetLemmatizer()
print(stemmer.stem("studies"))                   # heuristic stem
print(lemmatizer.lemmatize("studies"))            # noun form
print(lemmatizer.lemmatize("running", pos="v"))   # verb form
```

Stemming is generally faster, but its output may not be a valid word. A
Snowball stemmer supports several languages; choose a language supported by
NLTK:

```python
from nltk.stem.snowball import SnowballStemmer

dutch_stemmer = SnowballStemmer("dutch")
print(dutch_stemmer.stem("beginnen"))

sentence = "Today is a wonderful day!"
tokens = word_tokenize(sentence)
print([stemmer.stem(token) for token in tokens])
```

To compare runtimes, time both operations on the same tokens. Runtime depends
on the text, machine, and library versions, so one measurement is only a
rough example:

```python
import time

text = "Today is a wonderful day!"
tokens = word_tokenize(text)

start_time = time.perf_counter()
stemmed_tokens = [stemmer.stem(token) for token in tokens]
print("Stemming seconds:", time.perf_counter() - start_time)

start_time = time.perf_counter()
lemmatized_tokens = [lemmatizer.lemmatize(token) for token in tokens]
print("Lemmatizing seconds:", time.perf_counter() - start_time)
print("Stemmed:", stemmed_tokens)
print("Lemmatized:", lemmatized_tokens)
```

For English text, tokenize each tweet and stem each token independently:

```python
tweets = ["The phones are lasting longer.", "I loved the camera."]
tweet_tokens = [word_tokenize(tweet) for tweet in tweets]
stemmed_tweets = [
    [stemmer.stem(word) for word in tweet]
    for tweet in tweet_tokens
]
print(stemmed_tweets[0])
```

### Detecting language and stemming Spanish text

Language detection is probabilistic and can be unreliable for very short text.
Install the optional package with `python -m pip install langdetect`, then
detect the most likely language for each non-empty review:

```python
import pandas as pd
from langdetect import detect_langs

non_english_reviews = pd.DataFrame(
    {
        "review": [
            "La cámara toma fotografías excelentes y la batería dura mucho.",
            "El servicio fue amable y la habitación estaba limpia.",
            "Le produit est très bon et fonctionne parfaitement.",
        ]
    }
)
non_english_reviews["language"] = non_english_reviews["review"].map(
    lambda review: detect_langs(review)[0].lang
)
spanish_reviews = non_english_reviews[
    non_english_reviews["language"] == "es"
]
print(spanish_reviews[["review", "language"]])
```

NLTK's Snowball stemmer includes Spanish. Apply it after selecting the
Spanish reviews:

```python
from nltk.stem.snowball import SnowballStemmer

spanish_stemmer = SnowballStemmer("spanish")
spanish_tokens = [
    word_tokenize(review)
    for review in spanish_reviews["review"]
]
spanish_stems = [
    [spanish_stemmer.stem(word) for word in review_tokens]
    for review_tokens in spanish_tokens
]
print(spanish_stems[0])
```

## 3. Bag of words and term frequency

Bag of words (BoW) represents each document by the number of times each
vocabulary term occurs. It is simple and useful for counting, but does not
preserve word order or understand synonyms. `CountVectorizer` learns its
vocabulary from the documents passed to `fit_transform`.

```python
from sklearn.feature_extraction.text import CountVectorizer

reviews = [
    "The product is fantastic. It works well.",
    "I disliked the product; it broke after one use.",
    "The product was okay, but not the best.",
]
vectorizer = CountVectorizer()
counts = vectorizer.fit_transform(reviews)
print(vectorizer.get_feature_names_out())
print(counts.toarray())  # rows are reviews; columns match the vocabulary
```

The input documents, vectorizer, and output matrix must stay paired: fit a
vectorizer on the documents you intend to count, then use that same fitted
vectorizer's feature names to interpret the matrix. The runnable script keeps
these together and prints a labeled table.

To compare common terms with and without stopwords, fit a separate vectorizer
to each version of the documents. Do not reuse feature names from a vectorizer
that was fitted to different text:

```python
from sklearn.feature_extraction.text import CountVectorizer

with_stopwords = CountVectorizer().fit_transform(reviews)
without_stopwords_vectorizer = CountVectorizer(stop_words="english")
without_stopwords = without_stopwords_vectorizer.fit_transform(reviews)
print(without_stopwords_vectorizer.get_feature_names_out())
```

To remove domain-specific terms, combine scikit-learn's English stopwords
with your own. The same `stop_words` and `token_pattern` options are available
on `TfidfVectorizer`:

```python
from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS

custom_stopwords = ENGLISH_STOP_WORDS.union(
    {"film", "films", "movie", "movies", "cinema", "theatre"}
)
vectorizer = CountVectorizer(stop_words=custom_stopwords)
counts = vectorizer.fit_transform(reviews)
print(vectorizer.get_feature_names_out())
```

By default, `CountVectorizer` uses the token pattern `r"(?u)\b\w\w+\b"`,
which keeps word-character tokens of at least two characters. To keep tokens
made of at least two letters (excluding digits and underscores), specify a
pattern with a single capturing-free token expression:

```python
alphabetic_vectorizer = CountVectorizer(
    token_pattern=r"(?u)\b[^\W\d_][^\W\d_]+\b"
)
alphabetic_counts = alphabetic_vectorizer.fit_transform(reviews)
print(alphabetic_vectorizer.get_feature_names_out())
```

## 4. TF-IDF

Term frequency-inverse document frequency (TF-IDF) increases a term's score
when it is frequent in one document and decreases it when it appears in many
documents. A common smoothed form is
`TF(term, document) * (log((1 + number_of_documents) / (1 + documents_with_term)) + 1)`.
Scikit-learn also normalizes each document vector by default.

```python
from sklearn.feature_extraction.text import TfidfVectorizer

tfidf_vectorizer = TfidfVectorizer()
tfidf_matrix = tfidf_vectorizer.fit_transform(reviews)
print(tfidf_vectorizer.get_feature_names_out())
print(tfidf_matrix.toarray().round(2))
```

For larger corpora, limit the vocabulary or select unigrams and bigrams with
the vectorizer's options. `min_df` and `max_df` filter terms by the fraction
or count of documents in which they occur:

```python
tfidf_vectorizer = TfidfVectorizer(
    max_features=100,
    ngram_range=(1, 2),
    stop_words="english",
    min_df=1,
    max_df=1.0,
)
tfidf_matrix = tfidf_vectorizer.fit_transform(reviews)
print(tfidf_vectorizer.get_feature_names_out())
```

BoW and TF-IDF are numeric representations, not language-understanding models.
They do not inherently know that `film` and `movie` are related.

For example, the vectorizer can turn a small excerpt into a TF-IDF matrix.
Each row is a document and each column is a vocabulary term:

```python
anna = [
    "Happy families are all alike;",
    "every unhappy family is unhappy in its own way",
]
anna_vectorizer = TfidfVectorizer()
anna_matrix = anna_vectorizer.fit_transform(anna)
print(anna_vectorizer.get_feature_names_out())
print(anna_matrix.toarray().round(3))
```

You can also compare BoW counts and TF-IDF weights using the same documents.
The dense arrays below are suitable only for this small example; keep matrices
sparse for larger datasets. `get_feature_names_out()` returns the matching
column names in current scikit-learn versions:

```python
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

reviews = [
    "The camera takes excellent photos.",
    "The battery life is excellent.",
    "The camera battery needs improvement.",
]
bow_vectorizer = CountVectorizer(max_features=100).fit(reviews)
tfidf_vectorizer = TfidfVectorizer(max_features=100).fit(reviews)
bow_matrix = bow_vectorizer.transform(reviews)
tfidf_matrix = tfidf_vectorizer.transform(reviews)
bow_frame = pd.DataFrame(
    bow_matrix.toarray(), columns=bow_vectorizer.get_feature_names_out()
)
tfidf_frame = pd.DataFrame(
    tfidf_matrix.toarray(), columns=tfidf_vectorizer.get_feature_names_out()
)
print("BoW:\n", bow_frame.head())
print("TF-IDF:\n", tfidf_frame.head())
```

If you want unigrams and bigrams, a maximum of 100 features, and a
letters-only token pattern, configure the vectorizer before fitting. The
`ENGLISH_STOP_WORDS` set can be passed as `stop_words`; add domain-specific
terms by taking its union with another set:

```python
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

token_pattern = r"(?u)\b[^\W\d_][^\W\d_]+\b"
stop_words = ENGLISH_STOP_WORDS.union({"film", "movie"})
tweet_vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    max_features=100,
    token_pattern=token_pattern,
    stop_words=stop_words,
)
tweet_matrix = tweet_vectorizer.fit_transform(reviews)
print(tweet_vectorizer.get_feature_names_out())
```

## 5. Word embeddings

An embedding maps a token to a dense numeric vector. Word2Vec learns vectors
from local context; GloVe learns from global co-occurrence statistics. With
static embeddings such as GloVe, a word gets the same vector in every sentence,
so different senses of a word are not distinguished. Contextual transformer
representations address this limitation.

The following optional example downloads a pretrained GloVe model through
Gensim. It requires internet access and a substantial model download:

```bash
python -m pip install gensim
```

```python
import gensim.downloader as api

vectors = api.load("glove-wiki-gigaword-50")
print(vectors["movie"])                          # 50 numeric values
print(vectors.similarity("film", "movie"))        # cosine similarity
print(vectors.most_similar("movie", topn=3))
```

A two-dimensional PCA chart is only a projection for visualization; distances
and clusters in two dimensions may not faithfully represent the original
embedding space.

## 6. Sentiment analysis and review data

Sentiment analysis predicts an opinion or emotion expressed in text. A useful
description of a sentiment target includes:

- **Opinion/polarity:** positive, negative, or neutral; a task may instead
  predict emotions such as joy or anger.
- **Subject/aspect:** what the opinion is about. One review can praise a camera
  while criticizing battery life.
- **Opinion holder:** who expressed the opinion.

Applications include product analytics, customer support, market research, and
social-media monitoring. A review can have different sentiment toward
different aspects, so one label for the entire document may lose detail.

Some class exercises use a preloaded variable named `data`. That variable is
not defined unless the dataset is loaded first. This small replacement example
is self-contained:

```python
import pandas as pd

data = pd.DataFrame(
    {
        "review": [
            "The camera is great, but the battery is disappointing.",
            "Excellent service and a comfortable room.",
            "The screen stopped working after one day.",
        ],
        "label": ["mixed", "positive", "negative"],
    }
)

print(data.head())
print(data["label"].value_counts())
print((data["label"].value_counts(normalize=True) * 100).round(1))
data["review_length"] = data["review"].str.len()
data["n_words"] = data["review"].str.split().str.len()
print(data["review_length"].agg(["min", "max"]))
print(data["n_words"])
print(data.loc[data["review_length"].idxmax(), "review"])
```

These are toy examples for practicing data inspection, not evidence that a
sentiment model is accurate. For model evaluation, use held-out data that was
not used for training or tuning; report suitable metrics and check class
balance. Accuracy on a handful of hand-written examples is not a reliable
estimate of performance.

Two broad approaches are:

- **Lexicon/rule-based:** assign sentiment scores to words or patterns. This
  can be quick and interpretable, but context, negation, sarcasm, and domain
  vocabulary can mislead it.
- **Machine learning:** learn patterns from labeled examples or a pretrained
  model. This can model more context, but depends on the task, data quality,
  domain, and evaluation.

### Supervised sentiment classification

Sentiment classification predicts a label from text. Movie and product reviews
are often framed as **binary classification** (positive or negative); airline
tweets may use **multiclass classification** (positive, neutral, or negative).
Linear regression predicts a numeric value, while logistic regression models
class probabilities and predicts labels. Its default class decision chooses
the class with the highest estimated probability.

Text must first be represented as numeric features. A scikit-learn pipeline
keeps TF-IDF vocabulary learning inside the training process, so the test
documents do not leak into feature construction:

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

reviews = [
    "I love this excellent and reliable product.",
    "Fantastic quality and easy to use.",
    "The best purchase I have made.",
    "Great design and it works perfectly.",
    "Very happy with this wonderful product.",
    "Excellent value and fast service.",
    "The product is useful and dependable.",
    "Five stars, I highly recommend it.",
    "I hate this awful and unreliable product.",
    "Terrible quality and difficult to use.",
    "The worst purchase I have made.",
    "Poor design and it broke immediately.",
    "Very disappointed with this useless product.",
    "Bad value and terrible service.",
    "The product is frustrating and defective.",
    "One star, I would not recommend it.",
]
labels = ["positive"] * 8 + ["negative"] * 8

X_train, X_test, y_train, y_test = train_test_split(
    reviews,
    labels,
    test_size=0.25,
    random_state=123,
    stratify=labels,
)
model = make_pipeline(
    TfidfVectorizer(stop_words="english"),
    LogisticRegression(C=1.0, max_iter=1000),
)
model.fit(X_train, y_train)

y_predicted = model.predict(X_test)
print("Training accuracy:", model.score(X_train, y_train))
print("Test accuracy:", accuracy_score(y_test, y_predicted))
print("Confusion matrix:\n", confusion_matrix(
    y_test, y_predicted, labels=model.classes_
))
print(classification_report(y_test, y_predicted, zero_division=0))
```

Accuracy is the fraction of labels predicted correctly; training accuracy is
not a substitute for performance on held-out data. In a confusion matrix,
rows are true labels and columns are predicted labels. For imbalanced classes,
also inspect per-class precision, recall, and F1 rather than relying on
accuracy alone. A confusion matrix can be normalized by true class with
`confusion_matrix(y_test, y_predicted, labels=model.classes_, normalize="true")`.

Logistic regression regularization controls model flexibility. With the
default L2 penalty, coefficients are shrunk toward zero; smaller `C` means
stronger regularization, while larger `C` means weaker regularization. Tune
`C` using training data or cross-validation, not the held-out test set.

`predict()` returns class labels. `predict_proba()` returns one probability
column per class, in the order shown by `model.classes_`:

```python
probabilities = model.predict_proba(X_test)
print("Probability columns:", model.classes_)
print("First review probabilities:", probabilities[0])

positive_column = list(model.classes_).index("positive")
positive_probabilities = probabilities[:, positive_column]
print("Positive-class probabilities:", positive_probabilities)
```

For binary classification, the default decision boundary is generally 0.5
for the positive class. Choose another threshold only when the application
requires a particular precision/recall tradeoff, and select it using training
or validation data. For multiclass sentiment, train with three target labels
(`positive`, `neutral`, and `negative`); `predict_proba()` still returns one
column for each class. Do not pass probability arrays to metrics such as
`accuracy_score` or `confusion_matrix` that expect predicted labels.

If a dataset already contains **numeric feature columns**, separate the target
label before splitting. This example assumes every remaining column is a
usable numeric feature; text and categorical columns need preprocessing, and
the target must not be included in `X`:

```python
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split

y = movies["label"]
X = movies.drop(columns=["label"])
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
numeric_model = LogisticRegression(max_iter=1000).fit(X_train, y_train)
y_predicted = numeric_model.predict(X_test)
print("Training accuracy:", numeric_model.score(X_train, y_train))
print("Test accuracy:", accuracy_score(y_test, y_predicted))
print("Row-normalized confusion matrix:\n", confusion_matrix(
    y_test, y_predicted, labels=numeric_model.classes_, normalize="true"
))
```

For regularization tuning, compare values of `C` with cross-validation on the
training split. Do not select `C` based on repeated test-set comparisons:

```python
from sklearn.model_selection import GridSearchCV

search = GridSearchCV(
    LogisticRegression(max_iter=1000),
    param_grid={"C": [0.001, 0.1, 1.0, 100.0]},
    cv=5,
)
search.fit(X_train, y_train)
print("Best C:", search.best_params_["C"])
print("Held-out test accuracy:", search.score(X_test, y_test))
```

For a real review DataFrame with enough examples in each class, keep the
target in its own Series and pass the text column to a vectorizer pipeline.
Do not try to read the target (for example, `score`) from a DataFrame
containing only TF-IDF features. This example assumes `review_data` is your
loaded dataset:

```python
review_data = review_data.dropna(subset=["review", "label"])
X_train, X_test, y_train, y_test = train_test_split(
    review_data["review"],
    review_data["label"],
    test_size=0.2,
    random_state=456,
    stratify=review_data["label"],
)
text_model = make_pipeline(
    TfidfVectorizer(stop_words="english", ngram_range=(1, 2)),
    LogisticRegression(max_iter=1000),
)
text_model.fit(X_train, y_train)
y_predicted = text_model.predict(X_test)
print("Test accuracy:", accuracy_score(y_test, y_predicted))
print("Test confusion matrix:\n", confusion_matrix(
    y_test, y_predicted, labels=text_model.classes_
))
```

TextBlob offers a simple lexicon-style polarity example. Install it separately
with `python -m pip install textblob`:

```python
from textblob import TextBlob

text = "Today was a good day."
print(TextBlob(text).sentiment)
```

Polarity scores are not universal ground truth; inspect what the library's
score means before using it as a decision.

## 7. Optional transformer pipelines

Hugging Face pipelines provide a concise interface to pretrained models.
Install the optional packages with `python -m pip install transformers torch`.
Model weights are downloaded the first time a pipeline is created, so use one
example at a time and allow for memory, network, and model-license constraints.
These examples are separate on purpose: constructing each pipeline may load a
large model.

### Sentiment and zero-shot classification

```python
from transformers import pipeline

sentiment = pipeline(
    "sentiment-analysis",
    model="distilbert/distilbert-base-uncased-finetuned-sst-2-english",
)
print(sentiment("I really liked the movie!"))
print(sentiment(["Great service.", "The delivery was late."]))

zero_shot = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
print(zero_shot(
    "The national football team won the cup.",
    candidate_labels=["sports", "technology", "health"],
))
```

Zero-shot classification compares the input to candidate labels; it is not
training a new classifier on those labels. The output is a ranking, not a
guarantee that the labels or scores are correct.

### Natural-language inference and question similarity

QNLI asks whether a passage contains information that answers a question.
Question-pair classification (QQP) predicts whether two questions are
duplicates or paraphrases. Pass both texts to the text-classification pipeline:

```python
from transformers import pipeline

qnli = pipeline("text-classification", model="cross-encoder/qnli-electra-base")
passage = "Penguins are found primarily in the Southern Hemisphere."
question = "Where do penguins live?"
print(qnli({"text": question, "text_pair": passage}))

qqp = pipeline("text-classification", model="textattack/bert-base-uncased-QQP")
print(qqp({
    "text": "How can I learn Python?",
    "text_pair": "What is the best way to study Python?",
}))
```

The exact label names and their meanings depend on the selected model. Check
the model card and its label configuration rather than assuming `LABEL_0`
means a particular class.

### Grammatical acceptability

CoLA models predict whether a sentence is linguistically acceptable according
to their training labels; this is not a complete grammar checker.

```python
from transformers import pipeline

cola = pipeline(
    "text-classification",
    model="textattack/distilbert-base-uncased-CoLA",
)
print(cola("The cat sat on the mat."))
print(cola("The cat on sat mat the."))
```

### Token classification: named entities and part of speech

Text classification assigns labels to a full input. Token classification
assigns labels to spans or tokens, for example named entities (NER) or parts
of speech (POS). Grouping adjacent token predictions makes entity spans easier
to read.

```python
from transformers import pipeline

ner = pipeline(
    "token-classification",
    model="dslim/bert-base-NER",
    aggregation_strategy="simple",
)
headline = "Apple plans to open an office in San Francisco next year."
for entity in ner(headline):
    print(entity["entity_group"], entity["word"])

pos = pipeline(
    "token-classification",
    model="vblagoje/bert-english-uncased-finetuned-pos",
    aggregation_strategy="simple",
)
print(pos("The quick fox jumps over the dog."))
```

### Question answering and text generation

Extractive question answering selects an answer span from the provided context.
Text generation can produce a paraphrased or summarized answer, but may add
unsupported information; verify generated claims against the source.

```python
from transformers import pipeline

context = (
    "This phone has a 6.5-inch OLED display, 128GB of storage, and 5G. "
    "Its battery lasts up to 24 hours."
)
qa = pipeline(
    "question-answering",
    model="distilbert/distilbert-base-cased-distilled-squad",
)
print(qa(question="How large is the display?", context=context))

generator = pipeline("text2text-generation", model="google/flan-t5-small")
prompt = f"Answer using only the context. Context: {context} Question: How large is the display?"
print(generator(prompt, max_new_tokens=40))
```

### Summarization, translation, and next-token generation

```python
from transformers import pipeline

article = (
    "A research team completed a field study. The results will be reviewed "
    "before the team publishes its findings."
)
summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
print(summarizer(article, max_new_tokens=50, min_new_tokens=10))

translator = pipeline("translation_en_to_fr", model="Helsinki-NLP/opus-mt-en-fr")
print(translator("The hotel was clean and the staff were friendly."))

generator = pipeline("text-generation", model="distilgpt2")
print(generator(
    "Books can help us learn because",
    max_new_tokens=30,
    num_return_sequences=2,
))
```

Generation is probabilistic: outputs can vary, continue beyond the intended
point, or contain errors. Summarization can omit important qualifications.

## 8. NLP fundamentals and spaCy

Natural language processing (NLP) is a subfield of artificial intelligence that
helps computers work with human language. It combines linguistic knowledge,
statistics, machine learning, and sometimes deep learning to extract useful
information from text. Common tasks include:

- **Sentiment analysis:** identify the opinion or emotional tone of text.
- **Named entity recognition (NER):** find real-world entities such as people,
  organizations, locations, dates, and time expressions.
- **Text generation:** produce text in response to a prompt or prior context.

spaCy is an open-source, production-oriented Python NLP library. It provides
tokenization, sentence segmentation, part-of-speech (POS) tagging,
lemmatization, dependency parsing, named entity recognition, and visualization.

Install spaCy and a small English trained pipeline:

```bash
python -m pip install spacy
python -m spacy download en_core_web_sm
```

Then load the trained pipeline and apply it to text:

```python
import spacy

nlp = spacy.load("en_core_web_sm")
text = "A spaCy pipeline object is created."
doc = nlp(text)
print(doc)
```

Calling `nlp(text)` returns a `Doc`. A `Doc` is the container for the processed
text and linguistic annotations. It contains `Token` objects and may contain
`Span` objects, which represent slices of a `Doc`. Tokens can be words,
numbers, punctuation, or whitespace.

### Tokenization

Tokenization is the first operation in a spaCy pipeline. It divides text into
its smallest meaningful units:

```python
doc = nlp("Tokenization splits a sentence into its tokens.")
print([token.text for token in doc])
```

Later components can refer to the resulting tokens. Removing or changing
tokens manually can invalidate the pipeline's annotations, so inspect or
create a new processed `Doc` rather than modifying token objects in place.

For a reusable `Doc`, iterate over its tokens to collect their text:

```python
text = "spaCy processes text into useful tokens."
document = nlp(text)
tokens = [token.text for token in document]
print("Tokens:", tokens)
```

For several texts, `nlp.pipe()` processes the inputs as a stream and yields one
`Doc` per input. It is generally preferable to calling `nlp()` repeatedly for
larger collections:

```python
texts = [
    "The first sentence contains several tokens.",
    "This second text has two sentences. Here is the next one.",
    "spaCy creates a Doc for each text.",
]
documents = list(nlp.pipe(texts))

for document in documents:
    print([token.text for token in document])
```

### Sentence segmentation

Sentence boundaries are more complex than word boundaries and are usually
handled by a model component such as the dependency parser:

```python
text = "We are learning NLP. This course introduces spaCy."
doc = nlp(text)
for sentence in doc.sents:
    print(sentence.text)
```

For a collection of documents, collect each document's sentence spans and
count them. These spans refer to their original `Doc` objects:

```python
texts = [
    "First sentence. Second sentence.",
    "One sentence here.",
    "This document has two sentences. This is the second.",
]
documents = list(nlp.pipe(texts))
sentences = [[sentence for sentence in doc.sents] for doc in documents]
print("Sentences per document:", [len(items) for items in sentences])
```

You can combine sentence counts with entity and POS inspection over the same
set of `Doc` objects. This example examines the third document's entities and
its first ten tokens:

```python
texts = [
    "The team arrived in London.",
    "Maya works at a research company in Toronto.",
    (
        "On Tuesday, Serena Williams visited the National Museum in Paris. "
        "She spoke about the exhibition."
    ),
]
documents = list(nlp.pipe(texts))

sentences = [[sentence for sentence in doc.sents] for doc in documents]
num_sentences = [len(items) for items in sentences]
print("Number of sentences in documents:", num_sentences)

third_text_entities = [
    (entity.text, entity.label_) for entity in documents[2].ents
]
print("Third text entities:", third_text_entities)

third_text_10_pos = [
    (token.text, token.pos_) for token in documents[2]
][:10]
print("First ten tokens of third text:", third_text_10_pos)
```

### Lemmatization

A lemma is a token's base or dictionary form. For example, `eats` and `ate`
have the base form `eat`. spaCy exposes lemmas through `token.lemma_`:

```python
doc = nlp("We are seeing her after one year.")
print([(token.text, token.lemma_) for token in doc])
```

Compare a document's token text to its lemmas:

```python
text = "The children were running toward the buses."
document = nlp(text)
tokens = [token.text for token in document]
lemmas = [token.lemma_ for token in document]
print("Tokens:", tokens)
print("Lemmas:", lemmas)
```

Lemmatization is often useful for grouping inflected forms, but it is not
always necessary. The appropriate preprocessing depends on the model and task.

### Part-of-speech tagging

POS tagging classifies tokens by grammatical role and context. Common spaCy
tags include:

| Tag | Meaning | Examples |
| --- | --- | --- |
| `VERB` | Verb | run, eat, ate |
| `NOUN` | Noun | man, airplane, tree |
| `ADJ` | Adjective | big, old, incompatible |
| `ADV` | Adverb | very, down, tomorrow |
| `CONJ` | Conjunction | and, or, but |

The same word can have different roles in different contexts. spaCy uses
`token.pos_` for the coarse POS tag and `spacy.explain()` for a description:

```python
verb_sentence = "I watch TV."
noun_sentence = "I left without my watch."

for sentence in (verb_sentence, noun_sentence):
    doc = nlp(sentence)
    print([
        (token.text, token.pos_, spacy.explain(token.pos_))
        for token in doc
    ])
```

`spacy.explain()` returns explanations for spaCy tags, but not every string
or domain-specific label necessarily has an explanation.

Context can change a word's POS tag. For example, `jam` is a verb in the first
sentence and a noun in the second:

```python
texts = [
    "This device is used to jam the signal.",
    "I am stuck in a traffic jam.",
]
documents = list(nlp.pipe(texts))

for index, doc in enumerate(documents, start=1):
    jam_tokens = [
        (token.text, token.pos_)
        for token in doc
        if token.text.lower() == "jam"
    ]
    print(f"Sentence {index}:", jam_tokens)
```

To inspect POS tags for every token across multiple texts, process the texts
with `nlp.pipe()` and iterate over each resulting `Doc`:

```python
texts = [
    "The company hired a new engineer.",
    "A small bird flew over the garden.",
]
documents = list(nlp.pipe(texts))

for doc in documents:
    for token in doc:
        print("Text:", token.text, "| POS tag:", token.pos_)
    print()
```

### Named entity recognition

NER finds named-entity spans in text and assigns an entity label. `doc.ents`
contains the recognized entity spans, while `token.ent_type_` is the
entity label for an individual token.

Common entity types include:

| Label | Meaning |
| --- | --- |
| `PERSON` | Person or family name |
| `ORG` | Company or institution |
| `GPE` | Country, city, or political region |
| `LOC` | Location that is not a GPE |
| `DATE` | Absolute or relative date |
| `TIME` | Time shorter than a day |

```python
text = "Albert Einstein was a genius."
doc = nlp(text)

print([
    (entity.text, entity.start_char, entity.end_char, entity.label_)
    for entity in doc.ents
])
print([(token.text, token.ent_type_) for token in doc])
```

For several documents, print each document's entities and inspect an entity
label on a specific token. In this example, the second document's sixth token
is `Alice`:

```python
texts = [
    "Microsoft opened an office in Seattle.",
    "In 2024, Google hired Alice in Paris.",
]
documents = list(nlp.pipe(texts))

for doc in documents:
    print([(entity.text, entity.label_) for entity in doc.ents])

token = documents[1][5]
print("Text:", token.text, "| Entity type:", token.ent_type_)
```

Entity spans and character offsets belong to the original text. Entity labels
depend on the trained model; a model may omit, merge, or mislabel entities.

### Dependency parsing

The dependency parser identifies grammatical relationships between tokens.
`token.dep_` gives a dependency label, and `spacy.explain()` provides a short
description when one is available:

```python
texts = [
    "The curious cat chased a small mouse.",
    "A bright red kite flew over the quiet park.",
]
documents = list(nlp.pipe(texts))

for doc in documents:
    print([
        (token.text, token.dep_, spacy.explain(token.dep_))
        for token in doc
    ])
```

Dependency labels describe each token's relation to another token in the
sentence; they are not POS tags. The exact parse can vary with the text and
trained model.

### Visualizing entities with displaCy

displaCy is spaCy's visualization interface. In a notebook or browser-based
environment, `displacy.render()` is usually more convenient than `serve()`:

```python
from spacy import displacy

doc = nlp("Albert Einstein was born in Germany.")
html = displacy.render(doc, style="ent", jupyter=True)
```

Outside a notebook, start a local visualization server with:

```python
displacy.serve(doc, style="ent")
```

Stop the server with `Ctrl+C`. Model predictions should be reviewed rather than
treated as definitive knowledge.

### spaCy pipeline components

The exact components and names depend on the loaded trained pipeline. A typical
English pipeline includes:

| Container or component | Purpose |
| --- | --- |
| `Doc` | Stores the processed text and its annotations |
| `Span` | Represents a slice of a `Doc` |
| `Token` | Represents an individual token |
| `tokenizer` | Segments text into tokens and creates the `Doc` |
| `tagger` | Assigns POS tags |
| `lemmatizer` | Reduces inflected forms to lemmas |
| `parser` | Adds dependency relations and supports sentence segmentation |
| `ner` | Finds and labels named entities |

Inspect a loaded pipeline with `nlp.pipe_names`:

```python
print(nlp.pipe_names)
```

## 9. Word clouds

A word cloud draws frequent terms larger than less frequent terms. It can give
a quick visual overview but hides counts, phrase context, and comparisons;
always pair it with more precise analysis.

Install the optional library with `python -m pip install wordcloud`:

```python
import matplotlib.pyplot as plt
from wordcloud import STOPWORDS, WordCloud

two_cities_excerpt = """
It was the best of times, it was the worst of times,
it was the age of wisdom, it was the age of foolishness,
it was the epoch of belief, it was the epoch of incredulity.
I watched the movie, and the film was wonderful.
"""
custom_stopwords = set(STOPWORDS)
custom_stopwords.update({"movie", "movies", "film", "films", "watch", "br"})
cloud = WordCloud(
    width=800,
    height=400,
    background_color="white",
    stopwords=custom_stopwords | {"it", "was", "of", "the"},
).generate(two_cities_excerpt)

plt.imshow(cloud, interpolation="bilinear")
plt.axis("off")
plt.tight_layout()
plt.show()
```

Use text you have permission to analyze and share. The stopword list is
customizable; choose it for the task instead of removing words blindly.

To visualize only positive reviews, filter by the label before joining their
text. This assumes `data` is a review DataFrame with `review` and `label`
columns and at least one positive review:

```python
positive_reviews = " ".join(
    data.loc[data["label"] == "positive", "review"].dropna()
)
positive_cloud = WordCloud(
    background_color="white",
    stopwords=set(STOPWORDS),
).generate(positive_reviews)

plt.imshow(positive_cloud, interpolation="bilinear")
plt.axis("off")
plt.show()
```

## 10. Quick comparison

| Method | What it represents or predicts | Main limitation |
| --- | --- | --- |
| Bag of words | Term counts per document | Ignores word order and semantic similarity |
| TF-IDF | Term importance within a document collection | Still does not encode meaning or context |
| Static embeddings | Dense vector per word | Same vector for a word in different contexts |
| Transformer pipeline | Task-specific prediction or generated text | Model/data limitations, cost, and possible errors |
| spaCy pipeline | Tokenization and linguistic annotations | Trained-pipeline coverage and model errors |
| Word cloud | Relative term frequency as a picture | Visual summary, not a quantitative evaluation |
