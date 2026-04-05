from textblob import TextBlob

def vocab_score(text):

    blob = TextBlob(text)

    words = blob.words
    if len(words) == 0:
        return 0

    unique_words = len(set(words))
    return unique_words / len(words)