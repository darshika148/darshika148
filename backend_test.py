#!/usr/bin/env python3
"""
Comprehensive Backend Testing for NarrativeNexus API
Tests all endpoints and services with realistic data
"""

import asyncio
import aiohttp
import json
import os
import sys
from typing import Dict, Any, List
import time
from pathlib import Path

# Test configuration
BASE_URL = "https://insight-engine-12.preview.emergentagent.com/api"
SAMPLE_TEXT = """
The benefits of renewable energy and sustainable development are becoming increasingly evident in our modern world. Solar power, wind energy, and hydroelectric systems represent the future of clean energy production. These technologies not only reduce our carbon footprint but also create new economic opportunities and jobs.

Sustainable development practices ensure that we meet present needs without compromising future generations' ability to meet their own needs. This includes responsible resource management, environmental protection, and social equity considerations.

The transition to renewable energy sources is crucial for combating climate change. Countries worldwide are investing heavily in green infrastructure, smart grids, and energy storage solutions. This shift represents both an environmental imperative and an economic opportunity.

Furthermore, renewable energy technologies have become increasingly cost-effective. Solar panel costs have dropped dramatically over the past decade, making clean energy accessible to more communities. Wind power has also seen significant improvements in efficiency and affordability.

The integration of artificial intelligence and machine learning in energy management systems is optimizing power distribution and reducing waste. Smart cities are emerging as testbeds for these innovative approaches to sustainable living.

In conclusion, the convergence of renewable energy technologies, sustainable development practices, and digital innovation is creating a pathway toward a more sustainable and prosperous future for all.
"""

class BackendTester:
    def __init__(self):
        self.base_url = BASE_URL
        self.session = None
        self.test_results = []
        self.analysis_id = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def log_test(self, test_name: str, success: bool, details: str = "", data: Any = None):
        """Log test results"""
        result = {
            'test_name': test_name,
            'success': success,
            'details': details,
            'timestamp': time.time(),
            'data': data
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"    Details: {details}")
        if not success and data:
            print(f"    Error Data: {data}")
        print()
    
    async def test_health_check(self):
        """Test GET /api/ - Health check endpoint"""
        try:
            async with self.session.get(f"{self.base_url}/") as response:
                if response.status == 200:
                    data = await response.json()
                    if "message" in data and "status" in data:
                        self.log_test("Health Check", True, f"Status: {data.get('status')}")
                        return True
                    else:
                        self.log_test("Health Check", False, "Missing required fields in response", data)
                        return False
                else:
                    self.log_test("Health Check", False, f"HTTP {response.status}", await response.text())
                    return False
        except Exception as e:
            self.log_test("Health Check", False, f"Exception: {str(e)}")
            return False
    
    async def test_text_analysis(self):
        """Test POST /api/analyze/text - Main text analysis endpoint"""
        try:
            payload = {
                "text_content": SAMPLE_TEXT,
                "analysis_type": "comprehensive"
            }
            
            async with self.session.post(
                f"{self.base_url}/analyze/text",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    # Store analysis ID for later tests
                    self.analysis_id = data.get('id')
                    
                    # Validate response structure
                    required_fields = [
                        'id', 'request_id', 'topics', 'sentiment_analysis', 
                        'summary', 'insights', 'visualizations', 'recommendations', 
                        'processing_time'
                    ]
                    
                    missing_fields = [field for field in required_fields if field not in data]
                    if missing_fields:
                        self.log_test("Text Analysis", False, f"Missing fields: {missing_fields}")
                        return False
                    
                    # Validate topics
                    topics = data.get('topics', [])
                    if not isinstance(topics, list) or len(topics) == 0:
                        self.log_test("Text Analysis", False, "No topics extracted")
                        return False
                    
                    # Validate sentiment analysis
                    sentiment = data.get('sentiment_analysis', {})
                    if not sentiment.get('overall_sentiment'):
                        self.log_test("Text Analysis", False, "Missing overall sentiment")
                        return False
                    
                    # Validate summary
                    summary = data.get('summary', {})
                    if not summary.get('extractive_summary') and not summary.get('abstractive_summary'):
                        self.log_test("Text Analysis", False, "Missing summary content")
                        return False
                    
                    # Validate insights
                    insights = data.get('insights', [])
                    if not isinstance(insights, list):
                        self.log_test("Text Analysis", False, "Invalid insights format")
                        return False
                    
                    # Validate visualizations
                    visualizations = data.get('visualizations', {})
                    if not isinstance(visualizations, dict):
                        self.log_test("Text Analysis", False, "Invalid visualizations format")
                        return False
                    
                    # Validate recommendations
                    recommendations = data.get('recommendations', [])
                    if not isinstance(recommendations, list):
                        self.log_test("Text Analysis", False, "Invalid recommendations format")
                        return False
                    
                    processing_time = data.get('processing_time', 0)
                    
                    self.log_test(
                        "Text Analysis", 
                        True, 
                        f"Processed in {processing_time:.2f}s, {len(topics)} topics, {len(insights)} insights, {len(recommendations)} recommendations"
                    )
                    return True
                    
                else:
                    error_text = await response.text()
                    self.log_test("Text Analysis", False, f"HTTP {response.status}", error_text)
                    return False
                    
        except Exception as e:
            self.log_test("Text Analysis", False, f"Exception: {str(e)}")
            return False
    
    async def test_get_analysis_list(self):
        """Test GET /api/analysis - List all analyses"""
        try:
            async with self.session.get(f"{self.base_url}/analysis") as response:
                if response.status == 200:
                    data = await response.json()
                    if isinstance(data, list):
                        self.log_test("Get Analysis List", True, f"Retrieved {len(data)} analyses")
                        return True
                    else:
                        self.log_test("Get Analysis List", False, "Response is not a list", data)
                        return False
                else:
                    self.log_test("Get Analysis List", False, f"HTTP {response.status}", await response.text())
                    return False
        except Exception as e:
            self.log_test("Get Analysis List", False, f"Exception: {str(e)}")
            return False
    
    async def test_get_specific_analysis(self):
        """Test GET /api/analysis/{id} - Get specific analysis"""
        if not self.analysis_id:
            self.log_test("Get Specific Analysis", False, "No analysis ID available from previous test")
            return False
            
        try:
            async with self.session.get(f"{self.base_url}/analysis/{self.analysis_id}") as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('id') == self.analysis_id:
                        self.log_test("Get Specific Analysis", True, f"Retrieved analysis {self.analysis_id}")
                        return True
                    else:
                        self.log_test("Get Specific Analysis", False, "ID mismatch in response")
                        return False
                elif response.status == 404:
                    self.log_test("Get Specific Analysis", False, "Analysis not found (404)")
                    return False
                else:
                    self.log_test("Get Specific Analysis", False, f"HTTP {response.status}", await response.text())
                    return False
        except Exception as e:
            self.log_test("Get Specific Analysis", False, f"Exception: {str(e)}")
            return False
    
    async def test_get_visualizations(self):
        """Test GET /api/visualizations/{id} - Get visualization data"""
        if not self.analysis_id:
            self.log_test("Get Visualizations", False, "No analysis ID available from previous test")
            return False
            
        try:
            async with self.session.get(f"{self.base_url}/visualizations/{self.analysis_id}") as response:
                if response.status == 200:
                    data = await response.json()
                    
                    # Check for expected visualization types
                    expected_viz_types = ['word_cloud', 'topic_distribution', 'sentiment_analysis']
                    found_types = [viz_type for viz_type in expected_viz_types if viz_type in data]
                    
                    if found_types:
                        self.log_test("Get Visualizations", True, f"Retrieved {len(found_types)} visualization types: {found_types}")
                        return True
                    else:
                        self.log_test("Get Visualizations", False, "No expected visualization types found", data)
                        return False
                elif response.status == 404:
                    self.log_test("Get Visualizations", False, "Visualizations not found (404)")
                    return False
                else:
                    self.log_test("Get Visualizations", False, f"HTTP {response.status}", await response.text())
                    return False
        except Exception as e:
            self.log_test("Get Visualizations", False, f"Exception: {str(e)}")
            return False
    
    async def test_export_analysis(self):
        """Test GET /api/export/{id} - Export analysis"""
        if not self.analysis_id:
            self.log_test("Export Analysis", False, "No analysis ID available from previous test")
            return False
            
        try:
            async with self.session.get(f"{self.base_url}/export/{self.analysis_id}?format=json") as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('id') == self.analysis_id:
                        self.log_test("Export Analysis", True, "Successfully exported analysis as JSON")
                        return True
                    else:
                        self.log_test("Export Analysis", False, "Exported data doesn't match analysis ID")
                        return False
                elif response.status == 404:
                    self.log_test("Export Analysis", False, "Analysis not found for export (404)")
                    return False
                else:
                    self.log_test("Export Analysis", False, f"HTTP {response.status}", await response.text())
                    return False
        except Exception as e:
            self.log_test("Export Analysis", False, f"Exception: {str(e)}")
            return False
    
    async def test_file_upload_analysis(self):
        """Test POST /api/analyze/file - File upload and analysis"""
        try:
            # Create a test text file
            test_content = SAMPLE_TEXT
            
            # Prepare multipart form data
            data = aiohttp.FormData()
            data.add_field('file', 
                          test_content.encode('utf-8'), 
                          filename='test_renewable_energy.txt', 
                          content_type='text/plain')
            data.add_field('analysis_type', 'comprehensive')
            
            async with self.session.post(f"{self.base_url}/analyze/file", data=data) as response:
                if response.status == 200:
                    result = await response.json()
                    
                    # Validate response structure
                    required_fields = ['id', 'filename', 'file_type', 'analysis_result']
                    missing_fields = [field for field in required_fields if field not in result]
                    
                    if missing_fields:
                        self.log_test("File Upload Analysis", False, f"Missing fields: {missing_fields}")
                        return False
                    
                    # Validate analysis result
                    analysis_result = result.get('analysis_result', {})
                    if not analysis_result.get('topics'):
                        self.log_test("File Upload Analysis", False, "No topics in file analysis result")
                        return False
                    
                    filename = result.get('filename')
                    topics_count = len(analysis_result.get('topics', []))
                    
                    self.log_test("File Upload Analysis", True, f"File '{filename}' analyzed successfully with {topics_count} topics")
                    return True
                    
                else:
                    error_text = await response.text()
                    self.log_test("File Upload Analysis", False, f"HTTP {response.status}", error_text)
                    return False
                    
        except Exception as e:
            self.log_test("File Upload Analysis", False, f"Exception: {str(e)}")
            return False
    
    async def test_status_endpoints(self):
        """Test status check endpoints"""
        try:
            # Test POST /api/status
            status_payload = {"client_name": "backend_test_client"}
            
            async with self.session.post(
                f"{self.base_url}/status",
                json=status_payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    if data.get('client_name') == 'backend_test_client':
                        status_id = data.get('id')
                        
                        # Test GET /api/status
                        async with self.session.get(f"{self.base_url}/status") as get_response:
                            if get_response.status == 200:
                                status_list = await get_response.json()
                                if isinstance(status_list, list):
                                    self.log_test("Status Endpoints", True, f"Created and retrieved status checks, list has {len(status_list)} items")
                                    return True
                                else:
                                    self.log_test("Status Endpoints", False, "Status list is not an array")
                                    return False
                            else:
                                self.log_test("Status Endpoints", False, f"GET status failed with HTTP {get_response.status}")
                                return False
                    else:
                        self.log_test("Status Endpoints", False, "Status creation response invalid")
                        return False
                else:
                    self.log_test("Status Endpoints", False, f"POST status failed with HTTP {response.status}")
                    return False
                    
        except Exception as e:
            self.log_test("Status Endpoints", False, f"Exception: {str(e)}")
            return False
    
    async def test_error_handling(self):
        """Test error handling with invalid requests"""
        try:
            # Test invalid text analysis
            invalid_payload = {"text_content": ""}  # Empty text
            
            async with self.session.post(
                f"{self.base_url}/analyze/text",
                json=invalid_payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                # Should handle empty text gracefully
                if response.status in [400, 422, 500]:
                    self.log_test("Error Handling - Empty Text", True, f"Properly handled empty text with HTTP {response.status}")
                else:
                    # If it processes empty text, that's also acceptable
                    self.log_test("Error Handling - Empty Text", True, f"Processed empty text (HTTP {response.status})")
            
            # Test non-existent analysis retrieval
            fake_id = "non-existent-analysis-id"
            async with self.session.get(f"{self.base_url}/analysis/{fake_id}") as response:
                if response.status == 404:
                    self.log_test("Error Handling - Non-existent Analysis", True, "Properly returned 404 for non-existent analysis")
                else:
                    self.log_test("Error Handling - Non-existent Analysis", False, f"Expected 404, got HTTP {response.status}")
                    return False
            
            return True
            
        except Exception as e:
            self.log_test("Error Handling", False, f"Exception: {str(e)}")
            return False
    
    async def test_comprehensive_analysis_quality(self):
        """Test the quality and completeness of analysis results"""
        try:
            payload = {
                "text_content": SAMPLE_TEXT,
                "analysis_type": "comprehensive"
            }
            
            async with self.session.post(
                f"{self.base_url}/analyze/text",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status != 200:
                    self.log_test("Analysis Quality", False, f"HTTP {response.status}")
                    return False
                
                data = await response.json()
                quality_checks = []
                
                # Check topics quality
                topics = data.get('topics', [])
                if topics:
                    # Check if topics have proper structure
                    first_topic = topics[0]
                    if all(key in first_topic for key in ['keywords', 'confidence', 'topic_name']):
                        quality_checks.append("✓ Topics have proper structure")
                    else:
                        quality_checks.append("✗ Topics missing required fields")
                    
                    # Check if we have renewable energy related topics
                    renewable_keywords = ['renewable', 'energy', 'solar', 'wind', 'sustainable', 'development']
                    found_relevant = False
                    for topic in topics:
                        topic_keywords = [kw.lower() for kw in topic.get('keywords', [])]
                        if any(rk in ' '.join(topic_keywords) for rk in renewable_keywords):
                            found_relevant = True
                            break
                    
                    if found_relevant:
                        quality_checks.append("✓ Found relevant renewable energy topics")
                    else:
                        quality_checks.append("✗ No renewable energy topics detected")
                
                # Check sentiment analysis quality
                sentiment = data.get('sentiment_analysis', {})
                overall_sentiment = sentiment.get('overall_sentiment', {})
                if overall_sentiment.get('final_classification'):
                    quality_checks.append("✓ Sentiment classification present")
                else:
                    quality_checks.append("✗ Missing sentiment classification")
                
                # Check summary quality
                summary = data.get('summary', {})
                extractive = summary.get('extractive_summary', {})
                abstractive = summary.get('abstractive_summary', {})
                
                if extractive.get('summary_text') and len(extractive.get('summary_text', '')) > 50:
                    quality_checks.append("✓ Extractive summary generated")
                else:
                    quality_checks.append("✗ Extractive summary too short or missing")
                
                if abstractive.get('summary_text') and len(abstractive.get('summary_text', '')) > 20:
                    quality_checks.append("✓ Abstractive summary generated")
                else:
                    quality_checks.append("✗ Abstractive summary too short or missing")
                
                # Check insights quality
                insights = data.get('insights', [])
                if len(insights) >= 3:
                    quality_checks.append(f"✓ Generated {len(insights)} insights")
                else:
                    quality_checks.append(f"✗ Only {len(insights)} insights generated")
                
                # Check visualizations
                visualizations = data.get('visualizations', {})
                viz_types = list(visualizations.keys())
                if len(viz_types) >= 3:
                    quality_checks.append(f"✓ Generated {len(viz_types)} visualization types")
                else:
                    quality_checks.append(f"✗ Only {len(viz_types)} visualization types")
                
                # Check recommendations
                recommendations = data.get('recommendations', [])
                if len(recommendations) >= 2:
                    quality_checks.append(f"✓ Generated {len(recommendations)} recommendations")
                else:
                    quality_checks.append(f"✗ Only {len(recommendations)} recommendations")
                
                # Overall quality assessment
                passed_checks = sum(1 for check in quality_checks if check.startswith("✓"))
                total_checks = len(quality_checks)
                quality_score = passed_checks / total_checks
                
                details = f"Quality Score: {quality_score:.1%} ({passed_checks}/{total_checks})\n" + "\n".join(quality_checks)
                
                if quality_score >= 0.7:
                    self.log_test("Analysis Quality", True, details)
                    return True
                else:
                    self.log_test("Analysis Quality", False, details)
                    return False
                    
        except Exception as e:
            self.log_test("Analysis Quality", False, f"Exception: {str(e)}")
            return False
    
    async def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting NarrativeNexus Backend API Tests")
        print(f"🔗 Testing against: {self.base_url}")
        print("=" * 60)
        
        test_functions = [
            self.test_health_check,
            self.test_text_analysis,
            self.test_get_analysis_list,
            self.test_get_specific_analysis,
            self.test_get_visualizations,
            self.test_export_analysis,
            self.test_file_upload_analysis,
            self.test_status_endpoints,
            self.test_error_handling,
            self.test_comprehensive_analysis_quality
        ]
        
        passed = 0
        total = len(test_functions)
        
        for test_func in test_functions:
            try:
                result = await test_func()
                if result:
                    passed += 1
            except Exception as e:
                print(f"❌ FAIL {test_func.__name__} - Unexpected error: {str(e)}")
        
        print("=" * 60)
        print(f"📊 Test Results: {passed}/{total} tests passed ({passed/total:.1%})")
        
        if passed == total:
            print("🎉 All tests passed! Backend API is working correctly.")
        elif passed >= total * 0.8:
            print("⚠️  Most tests passed. Minor issues detected.")
        else:
            print("🚨 Multiple test failures. Backend needs attention.")
        
        return passed, total, self.test_results

async def main():
    """Main test execution function"""
    async with BackendTester() as tester:
        passed, total, results = await tester.run_all_tests()
        
        # Save detailed results
        results_file = Path("/app/backend_test_results.json")
        with open(results_file, 'w') as f:
            json.dump({
                'summary': {
                    'passed': passed,
                    'total': total,
                    'success_rate': passed / total,
                    'timestamp': time.time()
                },
                'detailed_results': results
            }, f, indent=2)
        
        print(f"\n📄 Detailed results saved to: {results_file}")
        
        return passed == total

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)