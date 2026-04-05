from textblob import TextBlob
from nlp.grammar_check import check_grammar
from nlp.vocabulary_analysis import vocab_score
from nlp.sentiment_analysis import sentiment_score

def analyze_text(text):

    grammar_errors = check_grammar(text)
    vocab = vocab_score(text)
    sentiment = sentiment_score(text)

    return {
        "grammar_errors": grammar_errors,
        "vocab_score": vocab,
        "sentiment": sentiment
    }