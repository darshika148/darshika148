import logging
from typing import List, Dict, Any
from textblob import TextBlob
from nltk.sentiment import SentimentIntensityAnalyzer
from transformers import pipeline
import numpy as np

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    def __init__(self):
        """Initialize sentiment analyzer with multiple approaches"""
        try:
            # Initialize NLTK VADER
            self.vader_analyzer = SentimentIntensityAnalyzer()
            
            # Initialize transformer-based sentiment pipeline (lightweight model)
            try:
                self.transformer_analyzer = pipeline(
                    "sentiment-analysis",
                    model="distilbert-base-uncased-finetuned-sst-2-english",
                    return_all_scores=True
                )
            except Exception as e:
                logger.warning(f"Could not load transformer model: {str(e)}")
                self.transformer_analyzer = None
            
            logger.info("SentimentAnalyzer initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing SentimentAnalyzer: {str(e)}")
            raise

    async def analyze_sentiment(self, text: str, topics: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Comprehensive sentiment analysis
        
        Args:
            text: Input text to analyze
            topics: Optional list of topics for topic-specific sentiment
            
        Returns:
            Dict containing sentiment analysis results
        """
        try:
            # Overall text sentiment
            overall_sentiment = await self._analyze_overall_sentiment(text)
            
            # Sentence-level sentiment
            sentence_sentiments = await self._analyze_sentence_sentiment(text)
            
            # Topic-specific sentiment (if topics provided)
            topic_sentiments = []
            if topics:
                topic_sentiments = await self._analyze_topic_sentiment(text, topics)
            
            # Emotion analysis
            emotions = await self._analyze_emotions(text)
            
            # Sentiment distribution
            sentiment_distribution = self._calculate_sentiment_distribution(sentence_sentiments)
            
            # Sentiment trend (if multiple sentences)
            sentiment_trend = self._calculate_sentiment_trend(sentence_sentiments)
            
            return {
                'overall_sentiment': overall_sentiment,
                'sentence_sentiments': sentence_sentiments,
                'topic_sentiments': topic_sentiments,
                'emotions': emotions,
                'sentiment_distribution': sentiment_distribution,
                'sentiment_trend': sentiment_trend,
                'analysis_summary': self._generate_sentiment_summary(overall_sentiment, sentiment_distribution)
            }
            
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {str(e)}")
            return self._create_fallback_sentiment()

    async def _analyze_overall_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze overall sentiment using multiple methods"""
        try:
            results = {}
            
            # Method 1: TextBlob
            blob = TextBlob(text)
            textblob_polarity = blob.sentiment.polarity
            textblob_subjectivity = blob.sentiment.subjectivity
            
            results['textblob'] = {
                'polarity': float(textblob_polarity),  # -1 (negative) to 1 (positive)
                'subjectivity': float(textblob_subjectivity),  # 0 (objective) to 1 (subjective)
                'classification': self._classify_sentiment(textblob_polarity)
            }
            
            # Method 2: VADER
            vader_scores = self.vader_analyzer.polarity_scores(text)
            results['vader'] = {
                'compound': float(vader_scores['compound']),
                'positive': float(vader_scores['pos']),
                'neutral': float(vader_scores['neu']),
                'negative': float(vader_scores['neg']),
                'classification': self._classify_sentiment_vader(vader_scores['compound'])
            }
            
            # Method 3: Transformer-based (if available)
            if self.transformer_analyzer:
                try:
                    transformer_result = self.transformer_analyzer(text[:512])  # Limit text length
                    results['transformer'] = {
                        'scores': transformer_result[0],
                        'classification': transformer_result[0][0]['label'] if transformer_result[0] else 'NEUTRAL'
                    }
                except Exception as e:
                    logger.warning(f"Transformer analysis failed: {str(e)}")
            
            # Combine results
            combined_score = self._combine_sentiment_scores(results)
            
            return {
                'individual_methods': results,
                'combined_score': combined_score,
                'final_classification': self._classify_sentiment(combined_score),
                'confidence': self._calculate_confidence(results)
            }
            
        except Exception as e:
            logger.error(f"Error in overall sentiment analysis: {str(e)}")
            return {'classification': 'NEUTRAL', 'combined_score': 0.0, 'confidence': 0.5}

    async def _analyze_sentence_sentiment(self, text: str) -> List[Dict[str, Any]]:
        """Analyze sentiment for each sentence"""
        try:
            from nltk.tokenize import sent_tokenize
            sentences = sent_tokenize(text)
            
            sentence_sentiments = []
            for i, sentence in enumerate(sentences):
                if len(sentence.strip()) < 5:  # Skip very short sentences
                    continue
                
                # TextBlob analysis
                blob = TextBlob(sentence)
                polarity = blob.sentiment.polarity
                
                # VADER analysis
                vader_scores = self.vader_analyzer.polarity_scores(sentence)
                
                sentence_sentiments.append({
                    'sentence_index': i,
                    'sentence': sentence,
                    'textblob_polarity': float(polarity),
                    'vader_compound': float(vader_scores['compound']),
                    'classification': self._classify_sentiment(polarity),
                    'length': len(sentence)
                })
            
            return sentence_sentiments
            
        except Exception as e:
            logger.error(f"Error in sentence sentiment analysis: {str(e)}")
            return []

    async def _analyze_topic_sentiment(self, text: str, topics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze sentiment for specific topics"""
        try:
            topic_sentiments = []
            
            for topic in topics[:5]:  # Limit to top 5 topics
                topic_keywords = topic.get('keywords', [])
                topic_name = topic.get('topic_name', 'Unknown Topic')
                
                # Find sentences containing topic keywords
                topic_sentences = []
                from nltk.tokenize import sent_tokenize
                sentences = sent_tokenize(text)
                
                for sentence in sentences:
                    sentence_lower = sentence.lower()
                    if any(keyword.lower() in sentence_lower for keyword in topic_keywords):
                        topic_sentences.append(sentence)
                
                if topic_sentences:
                    # Analyze sentiment of topic-related sentences
                    topic_text = ' '.join(topic_sentences)
                    blob = TextBlob(topic_text)
                    vader_scores = self.vader_analyzer.polarity_scores(topic_text)
                    
                    topic_sentiments.append({
                        'topic_id': topic.get('id'),
                        'topic_name': topic_name,
                        'keywords': topic_keywords,
                        'sentences_count': len(topic_sentences),
                        'textblob_polarity': float(blob.sentiment.polarity),
                        'vader_compound': float(vader_scores['compound']),
                        'classification': self._classify_sentiment(blob.sentiment.polarity),
                        'sample_sentences': topic_sentences[:2]  # Sample sentences
                    })
            
            return topic_sentiments
            
        except Exception as e:
            logger.error(f"Error in topic sentiment analysis: {str(e)}")
            return []

    async def _analyze_emotions(self, text: str) -> Dict[str, Any]:
        """Basic emotion analysis using keyword matching and sentiment patterns"""
        try:
            # Define emotion keywords
            emotion_keywords = {
                'joy': ['happy', 'joy', 'excited', 'pleased', 'delighted', 'cheerful', 'glad', 'wonderful', 'amazing', 'fantastic'],
                'anger': ['angry', 'mad', 'furious', 'rage', 'annoyed', 'irritated', 'frustrated', 'outraged'],
                'sadness': ['sad', 'depressed', 'unhappy', 'miserable', 'grief', 'sorrow', 'disappointed', 'heartbroken'],
                'fear': ['afraid', 'scared', 'terrified', 'anxious', 'worried', 'nervous', 'panic', 'frightened'],
                'surprise': ['surprised', 'shocked', 'amazed', 'astonished', 'stunned', 'unexpected'],
                'disgust': ['disgusted', 'revolted', 'repulsed', 'sickened', 'appalled']
            }
            
            text_lower = text.lower()
            emotion_scores = {}
            
            for emotion, keywords in emotion_keywords.items():
                score = sum(1 for keyword in keywords if keyword in text_lower)
                emotion_scores[emotion] = score
            
            # Normalize scores
            total_score = sum(emotion_scores.values())
            if total_score > 0:
                emotion_percentages = {emotion: (score / total_score) * 100 
                                     for emotion, score in emotion_scores.items()}
            else:
                emotion_percentages = {emotion: 0 for emotion in emotion_keywords}
            
            # Find dominant emotion
            dominant_emotion = max(emotion_percentages, key=emotion_percentages.get)
            
            return {
                'emotion_scores': emotion_scores,
                'emotion_percentages': emotion_percentages,
                'dominant_emotion': dominant_emotion,
                'emotion_intensity': emotion_percentages[dominant_emotion]
            }
            
        except Exception as e:
            logger.error(f"Error in emotion analysis: {str(e)}")
            return {'dominant_emotion': 'neutral', 'emotion_intensity': 0}

    def _classify_sentiment(self, polarity: float) -> str:
        """Classify sentiment based on polarity score"""
        if polarity > 0.1:
            return 'POSITIVE'
        elif polarity < -0.1:
            return 'NEGATIVE'
        else:
            return 'NEUTRAL'

    def _classify_sentiment_vader(self, compound: float) -> str:
        """Classify sentiment based on VADER compound score"""
        if compound >= 0.05:
            return 'POSITIVE'
        elif compound <= -0.05:
            return 'NEGATIVE'
        else:
            return 'NEUTRAL'

    def _combine_sentiment_scores(self, results: Dict[str, Any]) -> float:
        """Combine sentiment scores from different methods"""
        scores = []
        
        if 'textblob' in results:
            scores.append(results['textblob']['polarity'])
        
        if 'vader' in results:
            scores.append(results['vader']['compound'])
        
        if 'transformer' in results and results['transformer']['scores']:
            # Convert transformer scores to polarity-like scale
            transformer_scores = results['transformer']['scores']
            if transformer_scores[0]['label'] == 'POSITIVE':
                scores.append(transformer_scores[0]['score'] - 0.5)
            else:
                scores.append(-(transformer_scores[1]['score'] - 0.5))
        
        return float(np.mean(scores)) if scores else 0.0

    def _calculate_confidence(self, results: Dict[str, Any]) -> float:
        """Calculate confidence score based on agreement between methods"""
        classifications = []
        
        for method, result in results.items():
            if 'classification' in result:
                classifications.append(result['classification'])
        
        if not classifications:
            return 0.5
        
        # Calculate agreement
        most_common = max(set(classifications), key=classifications.count)
        agreement_ratio = classifications.count(most_common) / len(classifications)
        
        return float(agreement_ratio)

    def _calculate_sentiment_distribution(self, sentence_sentiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate sentiment distribution across sentences"""
        if not sentence_sentiments:
            return {'positive': 0, 'neutral': 0, 'negative': 0}
        
        classifications = [s['classification'] for s in sentence_sentiments]
        total = len(classifications)
        
        return {
            'positive': classifications.count('POSITIVE') / total * 100,
            'neutral': classifications.count('NEUTRAL') / total * 100,
            'negative': classifications.count('NEGATIVE') / total * 100,
            'total_sentences': total
        }

    def _calculate_sentiment_trend(self, sentence_sentiments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Calculate sentiment trend across the document"""
        if not sentence_sentiments:
            return []
        
        trend = []
        for i, sentiment in enumerate(sentence_sentiments):
            trend.append({
                'position': i + 1,
                'sentiment_score': sentiment['textblob_polarity'],
                'classification': sentiment['classification']
            })
        
        return trend

    def _generate_sentiment_summary(self, overall_sentiment: Dict[str, Any], 
                                  sentiment_distribution: Dict[str, Any]) -> str:
        """Generate a human-readable sentiment summary"""
        classification = overall_sentiment.get('final_classification', 'NEUTRAL')
        confidence = overall_sentiment.get('confidence', 0.5)
        
        confidence_text = "high" if confidence > 0.8 else "moderate" if confidence > 0.6 else "low"
        
        summary = f"Overall sentiment is {classification.lower()} with {confidence_text} confidence. "
        
        if sentiment_distribution.get('total_sentences', 0) > 1:
            pos_pct = sentiment_distribution.get('positive', 0)
            neg_pct = sentiment_distribution.get('negative', 0)
            neu_pct = sentiment_distribution.get('neutral', 0)
            
            summary += f"Sentiment distribution: {pos_pct:.1f}% positive, {neu_pct:.1f}% neutral, {neg_pct:.1f}% negative."
        
        return summary

    def _create_fallback_sentiment(self) -> Dict[str, Any]:
        """Create fallback sentiment analysis result"""
        return {
            'overall_sentiment': {
                'final_classification': 'NEUTRAL',
                'combined_score': 0.0,
                'confidence': 0.5
            },
            'sentence_sentiments': [],
            'topic_sentiments': [],
            'emotions': {'dominant_emotion': 'neutral', 'emotion_intensity': 0},
            'sentiment_distribution': {'positive': 0, 'neutral': 100, 'negative': 0},
            'sentiment_trend': [],
            'analysis_summary': 'Unable to perform detailed sentiment analysis.'
        }