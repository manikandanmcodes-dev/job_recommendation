import pandas as pd
import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Download NLTK resources
nltk.download('stopwords')

# Text preprocessing setup
stop_words = set(stopwords.words('english'))
stemmer = PorterStemmer()

def preprocess_text(text):
    if isinstance(text, list):
        text = " ".join(text)
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    words = text.split()
    cleaned = [stemmer.stem(word) for word in words if word not in stop_words]
    return ' '.join(cleaned)

def recommend_career(resume_text, df, top_n=3):
    if not resume_text or len(resume_text.strip()) < 10:
        return pd.DataFrame()  # Return empty if resume text is too short

    processed_resume = preprocess_text(resume_text)
    corpus = df['Combined_Text'].tolist()
    corpus.append(processed_resume)

    tfidf = TfidfVectorizer()
    vectors = tfidf.fit_transform(corpus)

    similarity = cosine_similarity(vectors[-1], vectors[:-1])
    scores = similarity.flatten()

    df['Similarity'] = scores
    top = df.sort_values(by='Similarity', ascending=False).head(top_n)
    return top  # Return full row so you can access company, skills, etc.
