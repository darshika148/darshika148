import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, FileText, Loader2, CheckCircle } from 'lucide-react';
import { useToast } from '../components/ui/toast';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const AnalysisPage = () => {
  const [analysisType, setAnalysisType] = useState('text');
  const [textContent, setTextContent] = useState('');
  const [file, setFile] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const navigate = useNavigate();
  const { toast } = useToast();

  const handleTextAnalysis = async () => {
    if (!textContent.trim()) {
      toast.error('Please enter some text to analyze');
      return;
    }

    setIsAnalyzing(true);
    try {
      const response = await fetch(`${API}/analyze/text`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text_content: textContent,
          analysis_type: 'comprehensive'
        }),
      });

      if (!response.ok) {
        throw new Error(`Analysis failed: ${response.statusText}`);
      }

      const result = await response.json();
      toast.success('Analysis completed successfully!');
      navigate(`/results/${result.id}`);
    } catch (error) {
      console.error('Analysis error:', error);
      toast.error(`Analysis failed: ${error.message}`);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleFileAnalysis = async () => {
    if (!file) {
      toast.error('Please select a file to analyze');
      return;
    }

    setIsAnalyzing(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('analysis_type', 'comprehensive');

      const response = await fetch(`${API}/analyze/file`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`File analysis failed: ${response.statusText}`);
      }

      const result = await response.json();
      toast.success('File analysis completed successfully!');
      navigate(`/results/${result.analysis_result.id}`);
    } catch (error) {
      console.error('File analysis error:', error);
      toast.error(`File analysis failed: ${error.message}`);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0];
    if (selectedFile) {
      // Check file size (limit to 10MB)
      if (selectedFile.size > 10 * 1024 * 1024) {
        toast.error('File size should be less than 10MB');
        return;
      }

      // Check file type
      const allowedTypes = ['text/plain', 'text/csv', 'application/pdf', 
                           'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                           'application/json', 'application/xml'];
      
      if (!allowedTypes.includes(selectedFile.type) && 
          !selectedFile.name.match(/\.(txt|csv|pdf|docx|json|xml)$/i)) {
        toast.error('Please select a supported file type (TXT, CSV, PDF, DOCX, JSON, XML)');
        return;
      }

      setFile(selectedFile);
    }
  };

  return (
    <div className="min-h-screen py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
            Text Analysis Platform
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Upload a document or paste text to get comprehensive analysis including 
            topic modeling, sentiment analysis, and actionable insights.
          </p>
        </div>

        {/* Analysis Type Selector */}
        <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
          <div className="flex flex-col sm:flex-row gap-4 mb-6">
            <button
              onClick={() => setAnalysisType('text')}
              className={`flex-1 flex items-center justify-center p-4 rounded-lg border-2 transition-all ${
                analysisType === 'text'
                  ? 'border-blue-500 bg-blue-50 text-blue-700'
                  : 'border-gray-200 hover:border-gray-300'
              }`}
            >
              <FileText className="w-6 h-6 mr-2" />
              Analyze Text
            </button>
            <button
              onClick={() => setAnalysisType('file')}
              className={`flex-1 flex items-center justify-center p-4 rounded-lg border-2 transition-all ${
                analysisType === 'file'
                  ? 'border-blue-500 bg-blue-50 text-blue-700'
                  : 'border-gray-200 hover:border-gray-300'
              }`}
            >
              <Upload className="w-6 h-6 mr-2" />
              Upload File
            </button>
          </div>

          {/* Text Analysis */}
          {analysisType === 'text' && (
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Enter your text content
                </label>
                <textarea
                  value={textContent}
                  onChange={(e) => setTextContent(e.target.value)}
                  placeholder="Paste or type your text here for analysis..."
                  className="w-full h-64 p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                />
                <div className="flex justify-between text-sm text-gray-500 mt-2">
                  <span>Minimum 50 characters recommended</span>
                  <span>{textContent.length} characters</span>
                </div>
              </div>

              <button
                onClick={handleTextAnalysis}
                disabled={isAnalyzing || !textContent.trim()}
                className="w-full flex items-center justify-center px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold rounded-lg hover:from-blue-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                    Analyzing Text...
                  </>
                ) : (
                  <>
                    <CheckCircle className="w-5 h-5 mr-2" />
                    Analyze Text
                  </>
                )}
              </button>
            </div>
          )}

          {/* File Upload */}
          {analysisType === 'file' && (
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Upload your document
                </label>
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-blue-400 transition-colors">
                  <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <div className="space-y-2">
                    <p className="text-lg font-medium text-gray-900">
                      {file ? file.name : 'Drop your file here or click to browse'}
                    </p>
                    <p className="text-sm text-gray-500">
                      Supports TXT, CSV, PDF, DOCX, JSON, XML (Max 10MB)
                    </p>
                  </div>
                  <input
                    type="file"
                    onChange={handleFileChange}
                    accept=".txt,.csv,.pdf,.docx,.json,.xml"
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                  />
                </div>
                
                {file && (
                  <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-center">
                      <CheckCircle className="w-5 h-5 text-green-600 mr-2" />
                      <div>
                        <p className="text-sm font-medium text-green-800">
                          File selected: {file.name}
                        </p>
                        <p className="text-sm text-green-600">
                          Size: {(file.size / 1024).toFixed(1)} KB
                        </p>
                      </div>
                    </div>
                  </div>
                )}
              </div>

              <button
                onClick={handleFileAnalysis}
                disabled={isAnalyzing || !file}
                className="w-full flex items-center justify-center px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold rounded-lg hover:from-blue-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                    Analyzing File...
                  </>
                ) : (
                  <>
                    <Upload className="w-5 h-5 mr-2" />
                    Analyze File
                  </>
                )}
              </button>
            </div>
          )}
        </div>

        {/* Analysis Info */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white rounded-lg p-6 shadow-md">
            <div className="text-blue-600 text-2xl font-bold mb-2">5+</div>
            <h3 className="font-semibold text-gray-900 mb-1">Analysis Methods</h3>
            <p className="text-sm text-gray-600">
              LDA, NMF, clustering, and AI-powered insights
            </p>
          </div>
          <div className="bg-white rounded-lg p-6 shadow-md">
            <div className="text-purple-600 text-2xl font-bold mb-2">Real-time</div>
            <h3 className="font-semibold text-gray-900 mb-1">Processing</h3>
            <p className="text-sm text-gray-600">
              Get results in seconds, not minutes
            </p>
          </div>
          <div className="bg-white rounded-lg p-6 shadow-md">
            <div className="text-green-600 text-2xl font-bold mb-2">Interactive</div>
            <h3 className="font-semibold text-gray-900 mb-1">Visualizations</h3>
            <p className="text-sm text-gray-600">
              Charts, graphs, and word clouds
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalysisPage;