import logging
from typing import List, Dict, Any
from dotenv import load_dotenv
import os
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json

load_dotenv()
logger = logging.getLogger(__name__)

class InsightGenerator:
    def __init__(self):
        """Initialize insight generator with LLM integration"""
        try:
            self.llm_key = os.environ.get('EMERGENT_LLM_KEY')
            if not self.llm_key:
                logger.warning("EMERGENT_LLM_KEY not found. AI-powered insights will be limited.")
                self.llm_available = False
            else:
                self.llm_available = True
                logger.info("InsightGenerator initialized with LLM support")
        except Exception as e:
            logger.error(f"Error initializing InsightGenerator: {str(e)}")
            self.llm_available = False

    async def generate_summary(self, original_text: str, topics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate both extractive and abstractive summaries
        
        Args:
            original_text: Original input text
            topics: Extracted topics
            
        Returns:
            Dict containing different types of summaries
        """
        try:
            # Extractive summary
            extractive_summary = await self._generate_extractive_summary(original_text)
            
            # Abstractive summary using LLM
            abstractive_summary = await self._generate_abstractive_summary(original_text, topics)
            
            # Key points extraction
            key_points = await self._extract_key_points(original_text, topics)
            
            return {
                'extractive_summary': extractive_summary,
                'abstractive_summary': abstractive_summary,
                'key_points': key_points,
                'summary_stats': self._calculate_summary_stats(original_text, extractive_summary, abstractive_summary)
            }
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return self._create_fallback_summary(original_text)

    async def generate_insights(self, topics: List[Dict[str, Any]], 
                               sentiment: Dict[str, Any], 
                               original_text: str) -> List[Dict[str, Any]]:
        """
        Generate actionable insights from analysis results
        
        Args:
            topics: Extracted topics
            sentiment: Sentiment analysis results
            original_text: Original text
            
        Returns:
            List of insights with categories and importance scores
        """
        try:
            insights = []
            
            # Topic-based insights
            topic_insights = await self._generate_topic_insights(topics, original_text)
            insights.extend(topic_insights)
            
            # Sentiment-based insights
            sentiment_insights = await self._generate_sentiment_insights(sentiment, original_text)
            insights.extend(sentiment_insights)
            
            # Content structure insights
            structure_insights = await self._generate_structure_insights(original_text, topics)
            insights.extend(structure_insights)
            
            # AI-powered insights (if LLM available)
            if self.llm_available:
                ai_insights = await self._generate_ai_insights(topics, sentiment, original_text)
                insights.extend(ai_insights)
            
            # Rank insights by importance
            ranked_insights = self._rank_insights(insights)
            
            return ranked_insights[:10]  # Return top 10 insights
            
        except Exception as e:
            logger.error(f"Error generating insights: {str(e)}")
            return self._create_fallback_insights()

    async def generate_recommendations(self, insights: List[Dict[str, Any]], 
                                     topics: List[Dict[str, Any]], 
                                     sentiment: Dict[str, Any]]) -> List[str]:
        """
        Generate actionable recommendations based on insights
        
        Args:
            insights: Generated insights
            topics: Extracted topics
            sentiment: Sentiment analysis
            
        Returns:
            List of actionable recommendations
        """
        try:
            recommendations = []
            
            # Content-based recommendations
            content_recs = await self._generate_content_recommendations(topics, sentiment)
            recommendations.extend(content_recs)
            
            # Insight-based recommendations
            insight_recs = await self._generate_insight_recommendations(insights)
            recommendations.extend(insight_recs)
            
            # AI-powered recommendations (if available)
            if self.llm_available:
                ai_recs = await self._generate_ai_recommendations(insights, topics, sentiment)
                recommendations.extend(ai_recs)
            
            # Remove duplicates and rank
            unique_recommendations = list(dict.fromkeys(recommendations))
            
            return unique_recommendations[:8]  # Return top 8 recommendations
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            return ["Consider reviewing the content for key themes and sentiment patterns."]

    async def _generate_extractive_summary(self, text: str) -> Dict[str, Any]:
        """Generate extractive summary by selecting key sentences"""
        try:
            from nltk.tokenize import sent_tokenize
            from sklearn.feature_extraction.text import TfidfVectorizer
            import numpy as np
            
            sentences = sent_tokenize(text)
            
            if len(sentences) <= 3:
                return {
                    'sentences': sentences,
                    'summary_text': text,
                    'compression_ratio': 1.0
                }
            
            # Use TF-IDF to score sentences
            vectorizer = TfidfVectorizer(stop_words='english')
            tfidf_matrix = vectorizer.fit_transform(sentences)
            
            # Calculate sentence scores (sum of TF-IDF scores)
            sentence_scores = np.array(tfidf_matrix.sum(axis=1)).flatten()
            
            # Select top sentences (about 30% of original)
            num_sentences = max(2, int(len(sentences) * 0.3))
            top_indices = sentence_scores.argsort()[-num_sentences:][::-1]
            top_indices = sorted(top_indices)  # Maintain original order
            
            summary_sentences = [sentences[i] for i in top_indices]
            summary_text = ' '.join(summary_sentences)
            
            return {
                'sentences': summary_sentences,
                'summary_text': summary_text,
                'compression_ratio': len(summary_text) / len(text),
                'selected_indices': top_indices.tolist()
            }
            
        except Exception as e:
            logger.error(f"Error in extractive summary: {str(e)}")
            return {'summary_text': text[:500] + '...', 'compression_ratio': 0.5}

    async def _generate_abstractive_summary(self, text: str, topics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate abstractive summary using LLM"""
        try:
            if not self.llm_available:
                return {'summary_text': 'AI-powered abstractive summary not available.', 'method': 'fallback'}
            
            # Prepare context for LLM
            topic_names = [topic.get('topic_name', 'Unknown') for topic in topics[:5]]
            topic_context = ', '.join(topic_names) if topic_names else 'general content'
            
            # Create LLM chat instance
            chat = LlmChat(
                api_key=self.llm_key,
                session_id=f"summary_{hash(text[:100])}",
                system_message="You are an expert text summarizer. Create concise, coherent summaries that capture the essence of the content."
            ).with_model("openai", "gpt-4o-mini")
            
            # Prepare prompt
            prompt = f"""Please provide a concise abstractive summary of the following text. The text appears to cover topics related to: {topic_context}.

Text to summarize:
{text[:2000]}  # Limit text length for API

Requirements:
- Maximum 3-4 sentences
- Capture key themes and main points
- Write in clear, accessible language
- Focus on the most important information

Summary:"""
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            return {
                'summary_text': response.strip(),
                'method': 'AI-powered abstractive',
                'topics_considered': topic_context
            }
            
        except Exception as e:
            logger.error(f"Error in abstractive summary: {str(e)}")
            return {'summary_text': 'Unable to generate AI summary.', 'method': 'fallback'}

    async def _extract_key_points(self, text: str, topics: List[Dict[str, Any]]) -> List[str]:
        """Extract key points from the text"""
        try:
            from nltk.tokenize import sent_tokenize
            
            sentences = sent_tokenize(text)
            key_points = []
            
            # Look for sentences containing topic keywords
            topic_keywords = set()
            for topic in topics[:3]:
                topic_keywords.update(topic.get('keywords', [])[:3])
            
            for sentence in sentences:
                sentence_lower = sentence.lower()
                # Check if sentence contains important keywords
                if any(keyword.lower() in sentence_lower for keyword in topic_keywords):
                    if len(sentence) > 20 and len(sentence) < 200:  # Reasonable length
                        key_points.append(sentence.strip())
                
                if len(key_points) >= 5:  # Limit to 5 key points
                    break
            
            # If no topic-based points found, extract first few meaningful sentences
            if not key_points:
                key_points = [s.strip() for s in sentences[:3] if len(s.strip()) > 20]
            
            return key_points[:5]
            
        except Exception as e:
            logger.error(f"Error extracting key points: {str(e)}")
            return []

    async def _generate_topic_insights(self, topics: List[Dict[str, Any]], text: str) -> List[Dict[str, Any]]:
        """Generate insights based on topics"""
        insights = []
        
        try:
            if not topics:
                return insights
            
            # Insight: Topic diversity
            insights.append({
                'category': 'Content Analysis',
                'title': 'Topic Diversity',
                'description': f"The content covers {len(topics)} distinct topics, indicating {'high' if len(topics) > 5 else 'moderate' if len(topics) > 2 else 'low'} thematic diversity.",
                'importance_score': min(len(topics) * 0.2, 1.0),
                'data': {'topic_count': len(topics)}
            })
            
            # Insight: Dominant topics
            if topics:
                top_topic = topics[0]
                insights.append({
                    'category': 'Content Focus',
                    'title': 'Primary Theme',
                    'description': f"The dominant theme is '{top_topic.get('topic_name', 'Unknown')}' with high relevance.",
                    'importance_score': top_topic.get('confidence', 0.5),
                    'data': {'primary_topic': top_topic.get('topic_name'), 'keywords': top_topic.get('keywords', [])}
                })
            
            # Insight: Topic coherence
            if len(topics) > 3:
                avg_confidence = sum(topic.get('confidence', 0) for topic in topics) / len(topics)
                insights.append({
                    'category': 'Content Quality',
                    'title': 'Topic Coherence',
                    'description': f"Topics show {'high' if avg_confidence > 0.7 else 'moderate' if avg_confidence > 0.5 else 'low'} coherence and clarity.",
                    'importance_score': avg_confidence,
                    'data': {'average_confidence': avg_confidence}
                })
            
            return insights
            
        except Exception as e:
            logger.error(f"Error generating topic insights: {str(e)}")
            return insights

    async def _generate_sentiment_insights(self, sentiment: Dict[str, Any], text: str) -> List[Dict[str, Any]]:
        """Generate insights based on sentiment analysis"""
        insights = []
        
        try:
            overall_sentiment = sentiment.get('overall_sentiment', {})
            classification = overall_sentiment.get('final_classification', 'NEUTRAL')
            confidence = overall_sentiment.get('confidence', 0.5)
            
            # Overall sentiment insight
            insights.append({
                'category': 'Sentiment Analysis',
                'title': 'Overall Tone',
                'description': f"The content has a {classification.lower()} tone with {'high' if confidence > 0.8 else 'moderate' if confidence > 0.6 else 'low'} confidence.",
                'importance_score': confidence,
                'data': {'sentiment': classification, 'confidence': confidence}
            })
            
            # Sentiment distribution insight
            distribution = sentiment.get('sentiment_distribution', {})
            if distribution.get('total_sentences', 0) > 1:
                pos_pct = distribution.get('positive', 0)
                neg_pct = distribution.get('negative', 0)
                
                if pos_pct > 60:
                    insights.append({
                        'category': 'Sentiment Pattern',
                        'title': 'Predominantly Positive',
                        'description': f"{pos_pct:.1f}% of sentences express positive sentiment.",
                        'importance_score': 0.8,
                        'data': distribution
                    })
                elif neg_pct > 60:
                    insights.append({
                        'category': 'Sentiment Pattern',
                        'title': 'Predominantly Negative',
                        'description': f"{neg_pct:.1f}% of sentences express negative sentiment.",
                        'importance_score': 0.8,
                        'data': distribution
                    })
            
            # Emotion insight
            emotions = sentiment.get('emotions', {})
            dominant_emotion = emotions.get('dominant_emotion', 'neutral')
            if dominant_emotion != 'neutral':
                intensity = emotions.get('emotion_intensity', 0)
                insights.append({
                    'category': 'Emotional Tone',
                    'title': f'Emotional Undertone: {dominant_emotion.title()}',
                    'description': f"The content shows {dominant_emotion} emotional patterns with {intensity:.1f}% intensity.",
                    'importance_score': intensity / 100,
                    'data': emotions
                })
            
            return insights
            
        except Exception as e:
            logger.error(f"Error generating sentiment insights: {str(e)}")
            return insights

    async def _generate_structure_insights(self, text: str, topics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate insights about content structure"""
        insights = []
        
        try:
            from nltk.tokenize import sent_tokenize, word_tokenize
            
            sentences = sent_tokenize(text)
            words = word_tokenize(text)
            
            # Length insights
            word_count = len(words)
            sentence_count = len(sentences)
            avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
            
            if word_count > 1000:
                insights.append({
                    'category': 'Content Structure',
                    'title': 'Comprehensive Content',
                    'description': f"This is a substantial document with {word_count} words across {sentence_count} sentences.",
                    'importance_score': 0.7,
                    'data': {'word_count': word_count, 'sentence_count': sentence_count}
                })
            elif word_count < 100:
                insights.append({
                    'category': 'Content Structure',
                    'title': 'Brief Content',
                    'description': f"This is a concise piece with {word_count} words.",
                    'importance_score': 0.5,
                    'data': {'word_count': word_count}
                })
            
            # Sentence complexity
            if avg_sentence_length > 25:
                insights.append({
                    'category': 'Writing Style',
                    'title': 'Complex Sentences',
                    'description': f"Average sentence length is {avg_sentence_length:.1f} words, indicating detailed, complex writing.",
                    'importance_score': 0.6,
                    'data': {'avg_sentence_length': avg_sentence_length}
                })
            elif avg_sentence_length < 10:
                insights.append({
                    'category': 'Writing Style',
                    'title': 'Concise Writing',
                    'description': f"Average sentence length is {avg_sentence_length:.1f} words, indicating concise, direct writing.",
                    'importance_score': 0.6,
                    'data': {'avg_sentence_length': avg_sentence_length}
                })
            
            return insights
            
        except Exception as e:
            logger.error(f"Error generating structure insights: {str(e)}")
            return insights

    async def _generate_ai_insights(self, topics: List[Dict[str, Any]], 
                                   sentiment: Dict[str, Any], 
                                   text: str) -> List[Dict[str, Any]]:
        """Generate AI-powered insights using LLM"""
        insights = []
        
        try:
            if not self.llm_available:
                return insights
            
            # Prepare context
            topic_summary = ', '.join([topic.get('topic_name', '') for topic in topics[:3]])
            sentiment_summary = sentiment.get('analysis_summary', 'Neutral sentiment')
            
            # Create LLM chat instance
            chat = LlmChat(
                api_key=self.llm_key,
                session_id=f"insights_{hash(text[:100])}",
                system_message="You are an expert content analyst. Provide actionable insights about text content."
            ).with_model("openai", "gpt-4o-mini")
            
            prompt = f"""Analyze this content and provide 2-3 unique, actionable insights:

Content Summary:
- Topics: {topic_summary}
- Sentiment: {sentiment_summary}
- Length: {len(text)} characters

Text sample:
{text[:1000]}

Please provide insights in this JSON format:
[
  {{
    "category": "Category Name",
    "title": "Insight Title",
    "description": "Detailed description",
    "importance_score": 0.8
  }}
]

Focus on patterns, opportunities, or recommendations that would be valuable for content strategy or decision-making."""
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            # Parse JSON response
            try:
                ai_insights = json.loads(response)
                if isinstance(ai_insights, list):
                    for insight in ai_insights:
                        if all(key in insight for key in ['category', 'title', 'description']):
                            insights.append({
                                'category': insight['category'],
                                'title': insight['title'],
                                'description': insight['description'],
                                'importance_score': insight.get('importance_score', 0.7),
                                'data': {'source': 'AI Analysis'}
                            })
            except json.JSONDecodeError:
                logger.warning("Could not parse AI insights JSON response")
            
            return insights[:3]  # Limit to 3 AI insights
            
        except Exception as e:
            logger.error(f"Error generating AI insights: {str(e)}")
            return insights

    async def _generate_content_recommendations(self, topics: List[Dict[str, Any]], 
                                              sentiment: Dict[str, Any]]) -> List[str]:
        """Generate content-based recommendations"""
        recommendations = []
        
        try:
            # Topic-based recommendations
            if len(topics) > 5:
                recommendations.append("Consider focusing on the top 3-4 themes to improve content clarity and impact.")
            elif len(topics) < 2:
                recommendations.append("Consider expanding the content to cover additional relevant topics and themes.")
            
            # Sentiment-based recommendations
            overall_sentiment = sentiment.get('overall_sentiment', {})
            classification = overall_sentiment.get('final_classification', 'NEUTRAL')
            
            if classification == 'NEGATIVE':
                recommendations.append("Consider balancing negative content with positive perspectives or solutions.")
            elif classification == 'NEUTRAL':
                recommendations.append("Consider adding more engaging, emotionally resonant content to increase impact.")
            
            # Distribution-based recommendations
            distribution = sentiment.get('sentiment_distribution', {})
            neg_pct = distribution.get('negative', 0)
            if neg_pct > 70:
                recommendations.append("High negative sentiment detected. Consider reviewing content tone and messaging.")
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating content recommendations: {str(e)}")
            return recommendations

    async def _generate_insight_recommendations(self, insights: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on insights"""
        recommendations = []
        
        try:
            high_importance_insights = [i for i in insights if i.get('importance_score', 0) > 0.7]
            
            if high_importance_insights:
                recommendations.append("Focus on addressing the high-importance insights identified in the analysis.")
            
            categories = set(insight.get('category', '') for insight in insights)
            if len(categories) > 4:
                recommendations.append("The analysis reveals multiple areas of focus. Prioritize based on your strategic objectives.")
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating insight recommendations: {str(e)}")
            return recommendations

    async def _generate_ai_recommendations(self, insights: List[Dict[str, Any]], 
                                         topics: List[Dict[str, Any]], 
                                         sentiment: Dict[str, Any]]) -> List[str]:
        """Generate AI-powered recommendations"""
        try:
            if not self.llm_available:
                return []
            
            # Prepare context
            insight_summary = '; '.join([f"{insight.get('title', '')}: {insight.get('description', '')}" 
                                       for insight in insights[:3]])
            
            chat = LlmChat(
                api_key=self.llm_key,
                session_id=f"recommendations_{hash(str(insights)[:100])}",
                system_message="You are a strategic content advisor. Provide actionable recommendations."
            ).with_model("openai", "gpt-4o-mini")
            
            prompt = f"""Based on the following content analysis, provide 3-4 specific, actionable recommendations:

Key Insights:
{insight_summary}

Provide recommendations as a simple list, one per line, focused on content improvement, strategy, or next steps."""
            
            user_message = UserMessage(text=prompt)
            response = await chat.send_message(user_message)
            
            # Parse recommendations
            recommendations = [line.strip() for line in response.split('\n') if line.strip() and not line.strip().startswith('*')]
            return recommendations[:4]
            
        except Exception as e:
            logger.error(f"Error generating AI recommendations: {str(e)}")
            return []

    def _calculate_summary_stats(self, original: str, extractive: Dict[str, Any], abstractive: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate summary statistics"""
        try:
            return {
                'original_length': len(original),
                'extractive_length': len(extractive.get('summary_text', '')),
                'abstractive_length': len(abstractive.get('summary_text', '')),
                'extractive_compression': extractive.get('compression_ratio', 0),
                'abstractive_compression': len(abstractive.get('summary_text', '')) / len(original) if original else 0
            }
        except Exception as e:
            logger.error(f"Error calculating summary stats: {str(e)}")
            return {}

    def _rank_insights(self, insights: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank insights by importance score"""
        try:
            return sorted(insights, key=lambda x: x.get('importance_score', 0), reverse=True)
        except Exception as e:
            logger.error(f"Error ranking insights: {str(e)}")
            return insights

    def _create_fallback_summary(self, text: str) -> Dict[str, Any]:
        """Create fallback summary when generation fails"""
        truncated = text[:300] + '...' if len(text) > 300 else text
        return {
            'extractive_summary': {'summary_text': truncated, 'compression_ratio': 0.5},
            'abstractive_summary': {'summary_text': 'Summary generation unavailable.', 'method': 'fallback'},
            'key_points': [truncated[:100] + '...'] if len(truncated) > 100 else [truncated],
            'summary_stats': {'original_length': len(text)}
        }

    def _create_fallback_insights(self) -> List[Dict[str, Any]]:
        """Create fallback insights when generation fails"""
        return [{
            'category': 'General',
            'title': 'Content Analysis',
            'description': 'Content has been processed and basic analysis completed.',
            'importance_score': 0.5,
            'data': {}
        }]