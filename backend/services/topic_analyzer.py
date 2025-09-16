import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.decomposition import LatentDirichletAllocation, NMF
from sklearn.cluster import KMeans
from gensim import corpora, models
from gensim.models import LdaModel
import logging
from typing import List, Dict, Any
from collections import Counter

logger = logging.getLogger(__name__)

class TopicAnalyzer:
    def __init__(self):
        """Initialize topic analyzer with various algorithms"""
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2),
            stop_words='english'
        )
        self.count_vectorizer = CountVectorizer(
            max_features=1000,
            ngram_range=(1, 2),
            stop_words='english'
        )
        logger.info("TopicAnalyzer initialized successfully")

    async def extract_topics(self, processed_text: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract topics using multiple algorithms
        
        Args:
            processed_text: Output from TextProcessor
            
        Returns:
            List of topics with scores and keywords
        """
        try:
            # Prepare text data
            sentences = processed_text['sentences']
            lemmatized_words = processed_text['lemmatized_words']
            cleaned_text = processed_text['cleaned_text']
            
            if len(sentences) < 2:
                return self._create_fallback_topics(processed_text)
            
            # Method 1: LDA with scikit-learn
            sklearn_topics = await self._extract_topics_sklearn_lda(sentences)
            
            # Method 2: NMF with scikit-learn
            nmf_topics = await self._extract_topics_nmf(sentences)
            
            # Method 3: Gensim LDA (if sufficient data)
            gensim_topics = []
            if len(sentences) > 5:
                gensim_topics = await self._extract_topics_gensim(sentences)
            
            # Method 4: TF-IDF based clustering
            tfidf_topics = await self._extract_topics_tfidf_clustering(sentences)
            
            # Method 5: Simple keyword extraction
            keyword_topics = await self._extract_keyword_topics(processed_text)
            
            # Combine and rank topics
            all_topics = sklearn_topics + nmf_topics + gensim_topics + tfidf_topics + keyword_topics
            
            # Remove duplicates and rank by relevance
            final_topics = self._rank_and_filter_topics(all_topics)
            
            return final_topics[:10]  # Return top 10 topics
            
        except Exception as e:
            logger.error(f"Error in topic extraction: {str(e)}")
            return self._create_fallback_topics(processed_text)

    async def _extract_topics_sklearn_lda(self, sentences: List[str]) -> List[Dict[str, Any]]:
        """Extract topics using scikit-learn LDA"""
        try:
            # Vectorize the text
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(sentences)
            
            # Determine optimal number of topics (between 2 and 8)
            n_topics = min(max(2, len(sentences) // 3), 8)
            
            # Apply LDA
            lda = LatentDirichletAllocation(
                n_components=n_topics,
                random_state=42,
                max_iter=10
            )
            lda.fit(tfidf_matrix)
            
            # Extract topics
            feature_names = self.tfidf_vectorizer.get_feature_names_out()
            topics = []
            
            for topic_idx, topic in enumerate(lda.components_):
                top_words_idx = topic.argsort()[-10:][::-1]
                top_words = [feature_names[i] for i in top_words_idx]
                top_scores = [topic[i] for i in top_words_idx]
                
                topics.append({
                    'id': f"sklearn_lda_{topic_idx}",
                    'method': 'Scikit-learn LDA',
                    'keywords': top_words[:5],
                    'scores': top_scores[:5],
                    'confidence': float(np.mean(top_scores[:3])),
                    'topic_name': self._generate_topic_name(top_words[:3])
                })
            
            return topics
            
        except Exception as e:
            logger.error(f"Error in sklearn LDA: {str(e)}")
            return []

    async def _extract_topics_nmf(self, sentences: List[str]) -> List[Dict[str, Any]]:
        """Extract topics using Non-negative Matrix Factorization"""
        try:
            # Vectorize the text
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(sentences)
            
            # Determine optimal number of topics
            n_topics = min(max(2, len(sentences) // 4), 6)
            
            # Apply NMF
            nmf = NMF(n_components=n_topics, random_state=42, max_iter=50)
            nmf.fit(tfidf_matrix)
            
            # Extract topics
            feature_names = self.tfidf_vectorizer.get_feature_names_out()
            topics = []
            
            for topic_idx, topic in enumerate(nmf.components_):
                top_words_idx = topic.argsort()[-10:][::-1]
                top_words = [feature_names[i] for i in top_words_idx]
                top_scores = [topic[i] for i in top_words_idx]
                
                topics.append({
                    'id': f"nmf_{topic_idx}",
                    'method': 'NMF',
                    'keywords': top_words[:5],
                    'scores': top_scores[:5],
                    'confidence': float(np.mean(top_scores[:3])),
                    'topic_name': self._generate_topic_name(top_words[:3])
                })
            
            return topics
            
        except Exception as e:
            logger.error(f"Error in NMF: {str(e)}")
            return []

    async def _extract_topics_gensim(self, sentences: List[str]) -> List[Dict[str, Any]]:
        """Extract topics using Gensim LDA"""
        try:
            # Tokenize sentences
            texts = [sentence.lower().split() for sentence in sentences]
            
            # Create dictionary and corpus
            dictionary = corpora.Dictionary(texts)
            dictionary.filter_extremes(no_below=1, no_above=0.8)
            corpus = [dictionary.doc2bow(text) for text in texts]
            
            if len(dictionary) < 5 or len(corpus) < 3:
                return []
            
            # Determine number of topics
            n_topics = min(max(2, len(sentences) // 5), 5)
            
            # Train LDA model
            lda_model = LdaModel(
                corpus=corpus,
                id2word=dictionary,
                num_topics=n_topics,
                random_state=42,
                passes=2,
                alpha='auto',
                per_word_topics=True
            )
            
            # Extract topics
            topics = []
            for topic_id in range(n_topics):
                topic_words = lda_model.show_topic(topic_id, topn=10)
                keywords = [word for word, prob in topic_words]
                scores = [prob for word, prob in topic_words]
                
                topics.append({
                    'id': f"gensim_lda_{topic_id}",
                    'method': 'Gensim LDA',
                    'keywords': keywords[:5],
                    'scores': scores[:5],
                    'confidence': float(np.mean(scores[:3])),
                    'topic_name': self._generate_topic_name(keywords[:3])
                })
            
            return topics
            
        except Exception as e:
            logger.error(f"Error in Gensim LDA: {str(e)}")
            return []

    async def _extract_topics_tfidf_clustering(self, sentences: List[str]) -> List[Dict[str, Any]]:
        """Extract topics using TF-IDF and K-means clustering"""
        try:
            # Vectorize text
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(sentences)
            
            # Determine number of clusters
            n_clusters = min(max(2, len(sentences) // 4), 5)
            
            # Apply K-means clustering
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            clusters = kmeans.fit_predict(tfidf_matrix)
            
            # Extract topics from cluster centers
            feature_names = self.tfidf_vectorizer.get_feature_names_out()
            topics = []
            
            for cluster_id in range(n_clusters):
                # Get sentences in this cluster
                cluster_sentences = [sentences[i] for i in range(len(sentences)) if clusters[i] == cluster_id]
                
                if len(cluster_sentences) == 0:
                    continue
                
                # Get cluster center
                center = kmeans.cluster_centers_[cluster_id]
                top_words_idx = center.argsort()[-10:][::-1]
                top_words = [feature_names[i] for i in top_words_idx]
                top_scores = [center[i] for i in top_words_idx]
                
                topics.append({
                    'id': f"tfidf_cluster_{cluster_id}",
                    'method': 'TF-IDF Clustering',
                    'keywords': top_words[:5],
                    'scores': top_scores[:5],
                    'confidence': float(np.mean(top_scores[:3])),
                    'topic_name': self._generate_topic_name(top_words[:3]),
                    'documents_count': len(cluster_sentences)
                })
            
            return topics
            
        except Exception as e:
            logger.error(f"Error in TF-IDF clustering: {str(e)}")
            return []

    async def _extract_keyword_topics(self, processed_text: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract topics based on keyword frequency and entities"""
        try:
            # Get most frequent words
            filtered_words = processed_text['filtered_words']
            word_freq = Counter(filtered_words)
            top_words = word_freq.most_common(20)
            
            # Get named entities
            entities = processed_text['entities']
            entity_texts = [ent['text'] for ent in entities]
            entity_freq = Counter(entity_texts)
            
            # Get bigrams and trigrams
            bigrams = processed_text['bigrams']
            trigrams = processed_text['trigrams']
            bigram_freq = Counter(bigrams)
            trigram_freq = Counter(trigrams)
            
            topics = []
            
            # Topic from most frequent words
            if top_words:
                words, scores = zip(*top_words[:5])
                topics.append({
                    'id': 'keyword_frequency',
                    'method': 'Keyword Frequency',
                    'keywords': list(words),
                    'scores': list(scores),
                    'confidence': float(scores[0] / sum(scores) if scores else 0),
                    'topic_name': self._generate_topic_name(list(words[:3]))
                })
            
            # Topic from named entities
            if entity_freq:
                entities, scores = zip(*entity_freq.most_common(5))
                topics.append({
                    'id': 'named_entities',
                    'method': 'Named Entities',
                    'keywords': list(entities),
                    'scores': list(scores),
                    'confidence': float(scores[0] / sum(scores) if scores else 0),
                    'topic_name': self._generate_topic_name(list(entities[:3]))
                })
            
            # Topic from bigrams
            if bigram_freq:
                bigrams, scores = zip(*bigram_freq.most_common(3))
                topics.append({
                    'id': 'bigrams',
                    'method': 'Bigrams',
                    'keywords': list(bigrams),
                    'scores': list(scores),
                    'confidence': float(scores[0] / sum(scores) if scores else 0),
                    'topic_name': self._generate_topic_name(list(bigrams[:2]))
                })
            
            return topics
            
        except Exception as e:
            logger.error(f"Error in keyword topics: {str(e)}")
            return []

    def _generate_topic_name(self, keywords: List[str]) -> str:
        """Generate a readable topic name from keywords"""
        if not keywords:
            return "General Topic"
        
        # Clean and join keywords
        clean_keywords = [kw.replace('_', ' ').title() for kw in keywords[:3]]
        return ' + '.join(clean_keywords)

    def _rank_and_filter_topics(self, topics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank topics by confidence and remove duplicates"""
        if not topics:
            return []
        
        # Sort by confidence score
        topics.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        
        # Remove similar topics (basic deduplication)
        unique_topics = []
        seen_keywords = set()
        
        for topic in topics:
            topic_keywords = set(topic['keywords'][:3])
            if not any(len(topic_keywords.intersection(seen)) > 1 for seen in seen_keywords):
                unique_topics.append(topic)
                seen_keywords.add(frozenset(topic_keywords))
        
        return unique_topics

    def _create_fallback_topics(self, processed_text: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create basic topics when advanced methods fail"""
        try:
            filtered_words = processed_text['filtered_words']
            if not filtered_words:
                return [{
                    'id': 'fallback',
                    'method': 'Fallback',
                    'keywords': ['text', 'content', 'document'],
                    'scores': [1.0, 0.8, 0.6],
                    'confidence': 0.5,
                    'topic_name': 'General Content'
                }]
            
            word_freq = Counter(filtered_words)
            top_words = word_freq.most_common(5)
            
            if top_words:
                words, scores = zip(*top_words)
                return [{
                    'id': 'fallback_frequency',
                    'method': 'Word Frequency (Fallback)',
                    'keywords': list(words),
                    'scores': list(scores),
                    'confidence': 0.7,
                    'topic_name': self._generate_topic_name(list(words[:3]))
                }]
            
            return []
            
        except Exception as e:
            logger.error(f"Error in fallback topics: {str(e)}")
            return []