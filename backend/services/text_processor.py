import re
import string
import nltk
import spacy
from typing import List, Dict, Any
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.stem import PorterStemmer, WordNetLemmatizer
import logging

logger = logging.getLogger(__name__)

class TextProcessor:
    def __init__(self):
        """Initialize the text processor with required NLP tools"""
        try:
            # Initialize NLTK components
            self.stemmer = PorterStemmer()
            self.lemmatizer = WordNetLemmatizer()
            self.stop_words = set(stopwords.words('english'))
            
            # Load spaCy model
            self.nlp = spacy.load('en_core_web_sm')
            
            logger.info("TextProcessor initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing TextProcessor: {str(e)}")
            raise

    async def process_text(self, text: str) -> Dict[str, Any]:
        """
        Comprehensive text processing pipeline
        
        Args:
            text (str): Raw text input
            
        Returns:
            Dict containing processed text components
        """
        try:
            # Step 1: Basic cleaning
            cleaned_text = self._clean_text(text)
            
            # Step 2: Tokenization
            sentences = self._tokenize_sentences(cleaned_text)
            words = self._tokenize_words(cleaned_text)
            
            # Step 3: Remove stop words and filter
            filtered_words = self._remove_stop_words(words)
            
            # Step 4: Stemming and Lemmatization
            stemmed_words = self._stem_words(filtered_words)
            lemmatized_words = self._lemmatize_words(filtered_words)
            
            # Step 5: Named Entity Recognition with spaCy
            entities = self._extract_entities(cleaned_text)
            
            # Step 6: Part-of-speech tagging
            pos_tags = self._get_pos_tags(filtered_words)
            
            # Step 7: Generate n-grams
            bigrams = self._generate_ngrams(filtered_words, 2)
            trigrams = self._generate_ngrams(filtered_words, 3)
            
            # Step 8: Text statistics
            stats = self._calculate_text_stats(text, cleaned_text, words, sentences)
            
            return {
                'original_text': text,
                'cleaned_text': cleaned_text,
                'sentences': sentences,
                'words': words,
                'filtered_words': filtered_words,
                'stemmed_words': stemmed_words,
                'lemmatized_words': lemmatized_words,
                'entities': entities,
                'pos_tags': pos_tags,
                'bigrams': bigrams,
                'trigrams': trigrams,
                'statistics': stats
            }
            
        except Exception as e:
            logger.error(f"Error in text processing: {str(e)}")
            raise

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?;:-]', '', text)
        
        return text.strip()

    def _tokenize_sentences(self, text: str) -> List[str]:
        """Tokenize text into sentences"""
        return sent_tokenize(text)

    def _tokenize_words(self, text: str) -> List[str]:
        """Tokenize text into words"""
        words = word_tokenize(text)
        # Remove punctuation and short words
        words = [word for word in words if word not in string.punctuation and len(word) > 2]
        return words

    def _remove_stop_words(self, words: List[str]) -> List[str]:
        """Remove stop words from word list"""
        return [word for word in words if word.lower() not in self.stop_words]

    def _stem_words(self, words: List[str]) -> List[str]:
        """Apply stemming to words"""
        return [self.stemmer.stem(word) for word in words]

    def _lemmatize_words(self, words: List[str]) -> List[str]:
        """Apply lemmatization to words"""
        return [self.lemmatizer.lemmatize(word) for word in words]

    def _extract_entities(self, text: str) -> List[Dict[str, str]]:
        """Extract named entities using spaCy"""
        doc = self.nlp(text)
        entities = []
        
        for ent in doc.ents:
            entities.append({
                'text': ent.text,
                'label': ent.label_,
                'description': spacy.explain(ent.label_)
            })
        
        return entities

    def _get_pos_tags(self, words: List[str]) -> List[Dict[str, str]]:
        """Get part-of-speech tags for words"""
        pos_tags = nltk.pos_tag(words)
        return [{'word': word, 'pos': pos} for word, pos in pos_tags]

    def _generate_ngrams(self, words: List[str], n: int) -> List[str]:
        """Generate n-grams from words"""
        ngrams = []
        for i in range(len(words) - n + 1):
            ngram = ' '.join(words[i:i + n])
            ngrams.append(ngram)
        return ngrams

    def _calculate_text_stats(self, original_text: str, cleaned_text: str, 
                            words: List[str], sentences: List[str]) -> Dict[str, Any]:
        """Calculate various text statistics"""
        return {
            'original_length': len(original_text),
            'cleaned_length': len(cleaned_text),
            'word_count': len(words),
            'sentence_count': len(sentences),
            'avg_sentence_length': len(words) / len(sentences) if sentences else 0,
            'unique_words': len(set(words)),
            'lexical_diversity': len(set(words)) / len(words) if words else 0
        }