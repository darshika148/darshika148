import logging
from typing import List, Dict, Any
import numpy as np
from collections import Counter
import json

logger = logging.getLogger(__name__)

class Visualizer:
    def __init__(self):
        """Initialize visualization data generator"""
        logger.info("Visualizer initialized successfully")

    async def prepare_visualization_data(self, topics: List[Dict[str, Any]], 
                                       sentiment: Dict[str, Any], 
                                       processed_text: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare data for various visualizations
        
        Args:
            topics: Extracted topics
            sentiment: Sentiment analysis results
            processed_text: Processed text data
            
        Returns:
            Dict containing data for different chart types
        """
        try:
            visualization_data = {}
            
            # Word cloud data
            visualization_data['word_cloud'] = await self._prepare_word_cloud_data(processed_text)
            
            # Topic distribution chart
            visualization_data['topic_distribution'] = await self._prepare_topic_distribution_data(topics)
            
            # Sentiment analysis charts
            visualization_data['sentiment_analysis'] = await self._prepare_sentiment_charts_data(sentiment)
            
            # N-grams analysis
            visualization_data['ngrams'] = await self._prepare_ngrams_data(processed_text)
            
            # Entity visualization
            visualization_data['entities'] = await self._prepare_entity_data(processed_text)
            
            # Text statistics
            visualization_data['text_stats'] = await self._prepare_text_stats_data(processed_text)
            
            # Sentiment timeline
            visualization_data['sentiment_timeline'] = await self._prepare_sentiment_timeline_data(sentiment)
            
            return visualization_data
            
        except Exception as e:
            logger.error(f"Error preparing visualization data: {str(e)}")
            return self._create_fallback_visualization_data()

    async def _prepare_word_cloud_data(self, processed_text: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare data for word cloud visualization"""
        try:
            # Use lemmatized words for better visualization
            words = processed_text.get('lemmatized_words', [])
            
            if not words:
                words = processed_text.get('filtered_words', [])
            
            # Count word frequencies
            word_freq = Counter(words)
            
            # Convert to format expected by frontend word cloud libraries
            word_cloud_data = []
            for word, count in word_freq.most_common(50):  # Top 50 words
                word_cloud_data.append({
                    'text': word,
                    'value': count,
                    'size': min(max(count * 5, 12), 60)  # Scale size between 12-60
                })
            
            return {
                'data': word_cloud_data,
                'total_words': len(words),
                'unique_words': len(word_freq),
                'chart_type': 'wordcloud'
            }
            
        except Exception as e:
            logger.error(f"Error preparing word cloud data: {str(e)}")
            return {'data': [], 'chart_type': 'wordcloud'}

    async def _prepare_topic_distribution_data(self, topics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Prepare data for topic distribution charts"""
        try:
            if not topics:
                return {'data': [], 'chart_type': 'bar'}
            
            # Prepare bar chart data
            bar_data = []
            for i, topic in enumerate(topics[:8]):  # Top 8 topics
                bar_data.append({
                    'topic': topic.get('topic_name', f'Topic {i+1}'),
                    'confidence': round(topic.get('confidence', 0) * 100, 1),
                    'method': topic.get('method', 'Unknown'),
                    'keywords': topic.get('keywords', [])[:3]  # Top 3 keywords
                })
            
            # Prepare pie chart data
            pie_data = []
            total_confidence = sum(topic.get('confidence', 0) for topic in topics[:5])
            
            if total_confidence > 0:
                for i, topic in enumerate(topics[:5]):  # Top 5 for pie chart
                    percentage = (topic.get('confidence', 0) / total_confidence) * 100
                    pie_data.append({
                        'name': topic.get('topic_name', f'Topic {i+1}'),
                        'value': round(percentage, 1),
                        'confidence': round(topic.get('confidence', 0) * 100, 1)
                    })
            
            return {
                'bar_chart': {
                    'data': bar_data,
                    'chart_type': 'bar',
                    'x_axis': 'topic',
                    'y_axis': 'confidence',
                    'title': 'Topic Confidence Scores'
                },
                'pie_chart': {
                    'data': pie_data,
                    'chart_type': 'pie',
                    'title': 'Topic Distribution'
                },
                'total_topics': len(topics)
            }
            
        except Exception as e:
            logger.error(f"Error preparing topic distribution data: {str(e)}")
            return {'data': [], 'chart_type': 'bar'}

    async def _prepare_sentiment_charts_data(self, sentiment: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare data for sentiment analysis charts"""
        try:
            charts_data = {}
            
            # Overall sentiment gauge
            overall_sentiment = sentiment.get('overall_sentiment', {})
            combined_score = overall_sentiment.get('combined_score', 0)
            classification = overall_sentiment.get('final_classification', 'NEUTRAL')
            confidence = overall_sentiment.get('confidence', 0.5)
            
            charts_data['sentiment_gauge'] = {
                'score': round(combined_score * 100, 1),  # Convert to -100 to 100 scale
                'classification': classification,
                'confidence': round(confidence * 100, 1),
                'chart_type': 'gauge',
                'title': 'Overall Sentiment Score'
            }
            
            # Sentiment distribution pie chart
            distribution = sentiment.get('sentiment_distribution', {})
            sentiment_pie_data = []
            
            for sentiment_type in ['positive', 'neutral', 'negative']:
                percentage = distribution.get(sentiment_type, 0)
                if percentage > 0:
                    sentiment_pie_data.append({
                        'name': sentiment_type.title(),
                        'value': round(percentage, 1),
                        'color': self._get_sentiment_color(sentiment_type)
                    })
            
            charts_data['sentiment_distribution'] = {
                'data': sentiment_pie_data,
                'chart_type': 'pie',
                'title': 'Sentiment Distribution',
                'total_sentences': distribution.get('total_sentences', 0)
            }
            
            # Emotion analysis radar chart
            emotions = sentiment.get('emotions', {})
            emotion_percentages = emotions.get('emotion_percentages', {})
            
            if emotion_percentages:
                emotion_radar_data = []
                for emotion, percentage in emotion_percentages.items():
                    if percentage > 0:
                        emotion_radar_data.append({
                            'emotion': emotion.title(),
                            'value': round(percentage, 1)
                        })
                
                charts_data['emotion_radar'] = {
                    'data': emotion_radar_data,
                    'chart_type': 'radar',
                    'title': 'Emotional Analysis',
                    'dominant_emotion': emotions.get('dominant_emotion', 'neutral')
                }
            
            # Sentiment timeline (if available)
            sentiment_trend = sentiment.get('sentiment_trend', [])
            if sentiment_trend:
                timeline_data = []
                for point in sentiment_trend:
                    timeline_data.append({
                        'position': point.get('position', 0),
                        'sentiment_score': round(point.get('sentiment_score', 0) * 100, 1),
                        'classification': point.get('classification', 'NEUTRAL')
                    })
                
                charts_data['sentiment_timeline'] = {
                    'data': timeline_data,
                    'chart_type': 'line',
                    'title': 'Sentiment Throughout Document',
                    'x_axis': 'position',
                    'y_axis': 'sentiment_score'
                }
            
            return charts_data
            
        except Exception as e:
            logger.error(f"Error preparing sentiment charts data: {str(e)}")
            return {}

    async def _prepare_ngrams_data(self, processed_text: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare data for n-grams visualization"""
        try:
            ngrams_data = {}
            
            # Bigrams
            bigrams = processed_text.get('bigrams', [])
            if bigrams:
                bigram_freq = Counter(bigrams)
                bigrams_chart_data = []
                
                for bigram, count in bigram_freq.most_common(10):
                    bigrams_chart_data.append({
                        'bigram': bigram,
                        'frequency': count
                    })
                
                ngrams_data['bigrams'] = {
                    'data': bigrams_chart_data,
                    'chart_type': 'bar',
                    'title': 'Most Frequent Bigrams',
                    'x_axis': 'bigram',
                    'y_axis': 'frequency'
                }
            
            # Trigrams
            trigrams = processed_text.get('trigrams', [])
            if trigrams:
                trigram_freq = Counter(trigrams)
                trigrams_chart_data = []
                
                for trigram, count in trigram_freq.most_common(8):
                    trigrams_chart_data.append({
                        'trigram': trigram,
                        'frequency': count
                    })
                
                ngrams_data['trigrams'] = {
                    'data': trigrams_chart_data,
                    'chart_type': 'bar',
                    'title': 'Most Frequent Trigrams',
                    'x_axis': 'trigram',
                    'y_axis': 'frequency'
                }
            
            return ngrams_data
            
        except Exception as e:
            logger.error(f"Error preparing n-grams data: {str(e)}")
            return {}

    async def _prepare_entity_data(self, processed_text: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare data for named entity visualization"""
        try:
            entities = processed_text.get('entities', [])
            
            if not entities:
                return {'data': [], 'chart_type': 'bar'}
            
            # Group entities by type
            entity_types = {}
            for entity in entities:
                entity_type = entity.get('label', 'OTHER')
                if entity_type not in entity_types:
                    entity_types[entity_type] = []
                entity_types[entity_type].append(entity.get('text', ''))
            
            # Prepare chart data
            entity_chart_data = []
            for entity_type, entity_list in entity_types.items():
                entity_chart_data.append({
                    'type': entity_type,
                    'count': len(entity_list),
                    'examples': list(set(entity_list))[:3],  # Unique examples, max 3
                    'description': entities[0].get('description', '') if entities else ''
                })
            
            # Sort by count
            entity_chart_data.sort(key=lambda x: x['count'], reverse=True)
            
            return {
                'data': entity_chart_data[:10],  # Top 10 entity types
                'chart_type': 'bar',
                'title': 'Named Entity Distribution',
                'x_axis': 'type',
                'y_axis': 'count',
                'total_entities': len(entities)
            }
            
        except Exception as e:
            logger.error(f"Error preparing entity data: {str(e)}")
            return {'data': [], 'chart_type': 'bar'}

    async def _prepare_text_stats_data(self, processed_text: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare text statistics for visualization"""
        try:
            stats = processed_text.get('statistics', {})
            
            # Key metrics
            metrics_data = [
                {'metric': 'Word Count', 'value': stats.get('word_count', 0)},
                {'metric': 'Unique Words', 'value': stats.get('unique_words', 0)},
                {'metric': 'Sentences', 'value': stats.get('sentence_count', 0)},
                {'metric': 'Avg Sentence Length', 'value': round(stats.get('avg_sentence_length', 0), 1)},
                {'metric': 'Lexical Diversity', 'value': round(stats.get('lexical_diversity', 0), 3)}
            ]
            
            # Reading level estimation (basic)
            avg_sentence_length = stats.get('avg_sentence_length', 0)
            reading_level = self._estimate_reading_level(avg_sentence_length)
            
            return {
                'metrics': metrics_data,
                'reading_level': reading_level,
                'chart_type': 'metrics',
                'title': 'Text Statistics'
            }
            
        except Exception as e:
            logger.error(f"Error preparing text stats data: {str(e)}")
            return {'metrics': [], 'chart_type': 'metrics'}

    async def _prepare_sentiment_timeline_data(self, sentiment: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare sentiment timeline data"""
        try:
            sentiment_trend = sentiment.get('sentiment_trend', [])
            
            if not sentiment_trend:
                return {'data': [], 'chart_type': 'line'}
            
            timeline_data = []
            for point in sentiment_trend:
                timeline_data.append({
                    'x': point.get('position', 0),
                    'y': round(point.get('sentiment_score', 0), 3),
                    'classification': point.get('classification', 'NEUTRAL'),
                    'color': self._get_sentiment_color(point.get('classification', 'NEUTRAL').lower())
                })
            
            return {
                'data': timeline_data,
                'chart_type': 'line',
                'title': 'Sentiment Timeline',
                'x_axis': 'Document Position',
                'y_axis': 'Sentiment Score',
                'description': 'How sentiment changes throughout the document'
            }
            
        except Exception as e:
            logger.error(f"Error preparing sentiment timeline data: {str(e)}")
            return {'data': [], 'chart_type': 'line'}

    def _get_sentiment_color(self, sentiment_type: str) -> str:
        """Get color for sentiment type"""
        color_map = {
            'positive': '#10B981',  # Green
            'neutral': '#6B7280',   # Gray
            'negative': '#EF4444'   # Red
        }
        return color_map.get(sentiment_type.lower(), '#6B7280')

    def _estimate_reading_level(self, avg_sentence_length: float) -> str:
        """Estimate reading level based on average sentence length"""
        if avg_sentence_length < 10:
            return 'Elementary'
        elif avg_sentence_length < 15:
            return 'Middle School'
        elif avg_sentence_length < 20:
            return 'High School'
        elif avg_sentence_length < 25:
            return 'College'
        else:
            return 'Graduate'

    def _create_fallback_visualization_data(self) -> Dict[str, Any]:
        """Create fallback visualization data when generation fails"""
        return {
            'word_cloud': {'data': [], 'chart_type': 'wordcloud'},
            'topic_distribution': {'data': [], 'chart_type': 'bar'},
            'sentiment_analysis': {},
            'ngrams': {},
            'entities': {'data': [], 'chart_type': 'bar'},
            'text_stats': {'metrics': [], 'chart_type': 'metrics'},
            'sentiment_timeline': {'data': [], 'chart_type': 'line'}
        }