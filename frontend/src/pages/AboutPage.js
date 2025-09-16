import React from 'react';
import { Brain, Target, Zap, Users } from 'lucide-react';

const AboutPage = () => {
  const features = [
    {
      icon: Brain,
      title: 'Advanced AI Technology',
      description: 'Leveraging state-of-the-art NLP models and machine learning algorithms for accurate text analysis.'
    },
    {
      icon: Target,
      title: 'Precise Topic Modeling',
      description: 'Multiple algorithms including LDA, NMF, and clustering to identify key themes with high accuracy.'
    },
    {
      icon: Zap,
      title: 'Real-time Processing',
      description: 'Fast analysis pipeline that delivers comprehensive results in seconds, not minutes.'
    },
    {
      icon: Users,
      title: 'User-Friendly Interface',
      description: 'Intuitive design with interactive visualizations that make complex data easy to understand.'
    }
  ];

  return (
    <div className="min-h-screen py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-16">
          <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
            About NarrativeNexus
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            The Dynamic Text Analysis Platform that transforms your text into actionable insights 
            using advanced AI and natural language processing technologies.
          </p>
        </div>

        {/* Mission Section */}
        <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-2xl p-8 md:p-12 mb-16">
          <div className="max-w-4xl mx-auto text-center">
            <h2 className="text-3xl font-bold text-gray-900 mb-6">Our Mission</h2>
            <p className="text-lg text-gray-700 leading-relaxed">
              We believe that every piece of text contains valuable insights waiting to be discovered. 
              NarrativeNexus empowers individuals and organizations to unlock the hidden patterns, 
              themes, and sentiments within their content, enabling data-driven decisions and 
              strategic insights that drive real value.
            </p>
          </div>
        </div>

        {/* Features Grid */}
        <div className="mb-16">
          <h2 className="text-3xl font-bold text-gray-900 text-center mb-12">
            What Makes Us Different
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {features.map((feature, index) => {
              const Icon = feature.icon;
              return (
                <div key={index} className="bg-white rounded-xl p-8 shadow-lg hover:shadow-xl transition-shadow">
                  <div className="bg-gradient-to-r from-blue-600 to-purple-600 w-14 h-14 rounded-lg flex items-center justify-center mb-6">
                    <Icon className="w-7 h-7 text-white" />
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-4">
                    {feature.title}
                  </h3>
                  <p className="text-gray-600 leading-relaxed">
                    {feature.description}
                  </p>
                </div>
              );
            })}
          </div>
        </div>

        {/* Technology Stack */}
        <div className="bg-white rounded-2xl p-8 md:p-12 shadow-lg">
          <h2 className="text-3xl font-bold text-gray-900 text-center mb-12">
            Powered by Advanced Technology
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            <div className="text-center">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Natural Language Processing
              </h3>
              <p className="text-gray-600">
                NLTK, spaCy, and transformer models for comprehensive text understanding
              </p>
            </div>
            <div className="text-center">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Machine Learning
              </h3>
              <p className="text-gray-600">
                Scikit-learn, Gensim, and custom algorithms for topic modeling and analysis
              </p>
            </div>
            <div className="text-center">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                AI Integration
              </h3>
              <p className="text-gray-600">
                Advanced language models for abstractive summarization and insights
              </p>
            </div>
            <div className="text-center">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Interactive Visualizations
              </h3>
              <p className="text-gray-600">
                Plotly, Chart.js, and D3.js for dynamic and engaging data presentation
              </p>
            </div>
            <div className="text-center">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Document Processing
              </h3>
              <p className="text-gray-600">
                Support for multiple file formats including PDF, DOCX, CSV, and more
              </p>
            </div>
            <div className="text-center">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Real-time Analysis
              </h3>
              <p className="text-gray-600">
                FastAPI backend with optimized processing pipeline for quick results
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AboutPage;