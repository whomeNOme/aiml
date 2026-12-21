# %% 1. Read and tokenize documents
# Use csv to read columns by name.
import csv
# Use io to read a string like a file.
import io
# Use log and exp to switch between log scores and products.
import math
# Use regular expressions to find words in text.
import re
# Counter keeps a running total for each distinct item.
from collections import Counter

# Triple quotes keep the CSV header and all six rows in one string.
sample = """Document,Text,Class
D1,team wins match,Sports
D2,team plays match,Sports
D3,player wins game,Sports
D4,government wins election,Politics
D5,government passes law,Politics
D6,election law policy,Politics
"""


# Read (document text, class label) pairs from a CSV stream.
def read_documents(stream):
    # The first row supplies the dictionary keys for each later row.
    reader = csv.DictReader(stream)

    # This helper can use the reader above to look up a column by any accepted name.
    def identify(aliases):
        # Collect original header names; use an empty list if there is no header.
        matches = [name for name in (reader.fieldnames or [])
                   # Ignore outer spaces and case when checking the accepted names.
                   if name.strip().casefold() in aliases]
        # Zero matches means a missing column; several leave the choice unclear.
        if len(matches) != 1:
            # The f-string inserts the accepted names in alphabetical order.
            raise ValueError(f"Expected exactly one column from {sorted(aliases)}")
        # Index 0 gives the only match, spelled exactly as in the CSV.
        return matches[0]

    # Braces group the two accepted text headers into a set.
    text = identify({"text", "documenttext"})
    # Look up the class column separately so column order doesn't matter.
    label = identify({"class", "label"})
    # Take only these two fields from each row and trim spaces around the label.
    return [(row[text], row[label].strip()) for row in reader]


# split() separates common words at whitespace; a set makes lookup fast.
STOP = set("a an and are as at be by for from in is it of on or the to was were with".split())


# Apply the same cleanup to training and test text.
def tokenize(text):
    # Lowercase first; [^...] excludes non-word characters (\W), digits (\d) and _.
    # The raw string keeps backslashes; + groups consecutive matches into one word.
    words = re.findall(r"[^\W\d_]+", text.lower())
    # Keep every occurrence except words in the stop set.
    return [word for word in words if word not in STOP]


# StringIO lets the CSV reader use the sample instead of an open file.
training = read_documents(io.StringIO(sample))
# Check that each document is paired with its class, not its ID.
print("Training examples:", training)
# Only 'team' and 'match' survive the cleanup.
print("Preprocessing example:", tokenize("The TEAM, in a match!"))

# %% 2. Count words and apply Laplace smoothing
# Learn class and word probabilities from labeled documents.
def fit(documents):
    # Count documents per class, starting each new label at zero.
    class_docs = Counter()
    # This dictionary will hold a separate word counter for each class.
    word_counts = {}
    # A set keeps just one copy of each training word.
    vocab = set()
    # Unpack each training pair into its text and class.
    for text, label in documents:
        # Add one document, regardless of how many words it contains.
        class_docs[label] += 1
        # Turn the document into a list of words, keeping repeats.
        words = tokenize(text)
        # Add any new words to the shared vocabulary.
        vocab.update(words)
        # Get or create this class's counter, then count every occurrence.
        word_counts.setdefault(label, Counter()).update(words)
    # An empty counter means there were no training documents.
    if not class_docs:
        # Stop because we cannot estimate class shares from zero documents.
        raise ValueError("Provide at least one labeled training document")

    # Fix one alphabetical word order for the table and test vector.
    vocab = sorted(vocab)
    # Add the document counts across all classes.
    n_docs = sum(class_docs.values())
    # Map each class to its share of documents, e.g. Sports gets 3/6.
    priors = {label: count / n_docs for label, count in class_docs.items()}
    # Store word probabilities by class, then by word.
    likelihoods = {}
    # items() pairs each class label with its word counter.
    for label, counts in word_counts.items():
        # Adding one count per vocabulary word raises the Sports total from 9 to 20.
        denominator = sum(counts.values()) + len(vocab)
        # Even a word absent from this class gets (0 + 1) divided by the total.
        likelihoods[label] = {word: (counts[word] + 1) / denominator for word in vocab}
    # Return the word list, raw counts and probabilities together as a tuple.
    return vocab, class_docs, word_counts, priors, likelihoods


# Train once and keep the whole tuple for prediction.
model = fit(training)
# Unpack the five parts in the same order that fit returned them.
vocab, class_docs, word_counts, priors, likelihoods = model
# join() puts a comma and space between the counter's keys.
print("Class labels:", ", ".join(class_docs))
# Show the document counts as a plain dictionary.
print("Training documents per class:", dict(class_docs))
# Display each distinct training word once.
print("Vocabulary:", ", ".join(vocab))
# Show the class probabilities before considering any test words.
print("Priors:", priors)
# <12 aligns the word heading left in 12 spaces; >22 aligns each class right in 22.
print(f"{'word':<12}" + "".join(f"{label:>22}" for label in class_docs))
# The slash separates the raw count from the smoothed probability.
print("Each entry: count / P(word | class)")
# Print one row per vocabulary word.
for word in vocab:
    # Start with the word and join the class entries without extra separators.
    print(f"{word:<12}" + "".join(
        # Right-align the count in 12 spaces and show six decimal places.
        f"{word_counts[label][word]:>12} / {likelihoods[label][word]:.6f}"
        # Follow the class order used in the heading.
        for label in class_docs
    ))

# %% 3. Score the test document
# Score the same test text against every trained class.
def predict(text, model):
    # The two underscores mark training counts we no longer need.
    vocab, _, _, priors, likelihoods = model
    # Count how often each cleaned word appears in the test text.
    counts = Counter(tokenize(text))
    # Keep only training words; Counter gives zero for missing test words.
    vector = {word: counts[word] for word in vocab}
    # Store one log score per class to avoid multiplying tiny numbers.
    log_scores = {
        # A product becomes a sum of logs, starting with the class prior.
        label: math.log(prior) + sum(
            # Two copies of 'team' add its log probability twice.
            count * math.log(likelihoods[label][word])
            # Skip zero counts because they add nothing.
            for word, count in vector.items() if count
        )
        # Repeat the calculation for each class and its prior.
        for label, prior in priors.items()
    }
    # Compare labels by score; max keeps the first label in a tie.
    return vector, log_scores, max(log_scores, key=log_scores.get)


# Try three words that each occur once in this test document.
text = "team wins game"
# Unpack the word counts, class scores and winning label.
vector, log_scores, winner = predict(text, model)
# Show the original text beside its results.
print("Test document:", text)
# Show counts in training vocabulary order, including zeros.
print("Test word-frequency vector:", vector)
# Pair each class with its log score.
for label, score in log_scores.items():
    # exp undoes log; show the product to nine decimals and the log to six.
    print(f"{label:>8} posterior score: {math.exp(score):.9f} (log score: {score:.6f})")
# Report the class with the highest log score.
print("Predicted class:", winner)
