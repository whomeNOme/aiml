import csv
import io
import math
import re
from collections import Counter

sample = """Document,Text,Class
D1,team wins match,Sports
D2,team plays match,Sports
D3,player wins game,Sports
D4,government wins election,Politics
D5,government passes law,Politics
D6,election law policy,Politics
"""


def read_documents(stream):
    reader = csv.DictReader(stream)

    def identify(aliases):
        # Schema convention: choose exactly one known text column and one label column.
        matches = [name for name in (reader.fieldnames or [])
                   if name.strip().casefold() in aliases]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one column from {sorted(aliases)}")
        return matches[0]

    text = identify({"text", "documenttext"})
    label = identify({"class", "label"})
    return [(row[text], row[label].strip()) for row in reader]


STOP = set("a an and are as at be by for from in is it of on or the to was were with".split())


def tokenize(text):
    # Lowercase, split into letter-only words, and drop stop words.
    words = re.findall(r"[^\W\d_]+", text.lower())
    return [word for word in words if word not in STOP]


training = read_documents(io.StringIO(sample))  # or pass an opened CSV file
print("Training examples:", training)
print("Preprocessing example:", tokenize("The TEAM, in a match!"))

# Next cell

def fit(documents):
    class_docs = Counter()  # Number of documents in each class.
    word_counts = {}
    vocab = set()
    for text, label in documents:
        class_docs[label] += 1
        words = tokenize(text)
        vocab.update(words)  # Vocabulary comes from training text only.
        word_counts.setdefault(label, Counter()).update(words)
    if not class_docs:
        raise ValueError("Provide at least one labeled training document")

    vocab = sorted(vocab)
    n_docs = sum(class_docs.values())
    # P(class) = documents of that class / all documents.
    priors = {label: count / n_docs for label, count in class_docs.items()}
    likelihoods = {}
    for label, counts in word_counts.items():
        # Laplace smoothing (alpha=1): add 1 to every word and |vocab| to denominator.
        denominator = sum(counts.values()) + len(vocab)
        likelihoods[label] = {word: (counts[word] + 1) / denominator for word in vocab}
    return vocab, class_docs, word_counts, priors, likelihoods


model = fit(training)
vocab, class_docs, word_counts, priors, likelihoods = model
print("Class labels:", ", ".join(class_docs))
print("Training documents per class:", dict(class_docs))
print("Vocabulary:", ", ".join(vocab))
print("Priors:", priors)
print(f"{'word':<12}" + "".join(f"{label:>22}" for label in class_docs))
print("Each entry: count / P(word | class)")
for word in vocab:
    print(f"{word:<12}" + "".join(
        f"{word_counts[label][word]:>12} / {likelihoods[label][word]:.6f}"
        for label in class_docs
    ))

# Next cell

def predict(text, model):
    vocab, _, _, priors, likelihoods = model
    counts = Counter(tokenize(text))
    # Word-frequency vector over the training vocabulary; unseen words are ignored.
    vector = {word: counts[word] for word in vocab}
    log_scores = {
        # Repeated words multiply their probability once per occurrence.
        label: math.log(prior) + sum(
            count * math.log(likelihoods[label][word])
            for word, count in vector.items() if count
        )
        for label, prior in priors.items()
    }
    return vector, log_scores, max(log_scores, key=log_scores.get)


# Print the test vector, unnormalized posterior scores, and predicted class.
text = "team wins game"
vector, log_scores, winner = predict(text, model)
print("Test document:", text)
print("Test word-frequency vector:", vector)
for label, score in log_scores.items():
    print(f"{label:>8} posterior score: {math.exp(score):.9f} (log score: {score:.6f})")
print("Predicted class:", winner)
