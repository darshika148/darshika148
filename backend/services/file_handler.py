import logging
from typing import Optional
from fastapi import UploadFile
import docx
import PyPDF2
import pandas as pd
import io
import mimetypes

logger = logging.getLogger(__name__)

class FileHandler:
    def __init__(self):
        """Initialize file handler with supported file types"""
        self.supported_extensions = {
            '.txt': 'text/plain',
            '.csv': 'text/csv',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.pdf': 'application/pdf',
            '.json': 'application/json',
            '.xml': 'application/xml'
        }
        logger.info("FileHandler initialized successfully")

    def is_supported_file(self, filename: str) -> bool:
        """Check if file type is supported"""
        try:
            if not filename:
                return False
            
            # Get file extension
            extension = '.' + filename.split('.')[-1].lower() if '.' in filename else ''
            return extension in self.supported_extensions
            
        except Exception as e:
            logger.error(f"Error checking file support: {str(e)}")
            return False

    async def extract_text_from_file(self, file: UploadFile) -> str:
        """
        Extract text content from uploaded file
        
        Args:
            file: FastAPI UploadFile object
            
        Returns:
            Extracted text content
        """
        try:
            if not file.filename:
                raise ValueError("File has no filename")
            
            # Get file extension
            extension = '.' + file.filename.split('.')[-1].lower()
            
            # Read file content
            file_content = await file.read()
            
            # Extract text based on file type
            if extension == '.txt':
                return await self._extract_from_txt(file_content)
            elif extension == '.csv':
                return await self._extract_from_csv(file_content)
            elif extension == '.docx':
                return await self._extract_from_docx(file_content)
            elif extension == '.pdf':
                return await self._extract_from_pdf(file_content)
            elif extension == '.json':
                return await self._extract_from_json(file_content)
            elif extension == '.xml':
                return await self._extract_from_xml(file_content)
            else:
                raise ValueError(f"Unsupported file type: {extension}")
                
        except Exception as e:
            logger.error(f"Error extracting text from file: {str(e)}")
            raise

    async def _extract_from_txt(self, file_content: bytes) -> str:
        """Extract text from TXT file"""
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    text = file_content.decode(encoding)
                    return text.strip()
                except UnicodeDecodeError:
                    continue
            
            # If all encodings fail, use utf-8 with error handling
            return file_content.decode('utf-8', errors='ignore').strip()
            
        except Exception as e:
            logger.error(f"Error extracting from TXT file: {str(e)}")
            raise

    async def _extract_from_csv(self, file_content: bytes) -> str:
        """Extract text from CSV file"""
        try:
            # Convert bytes to string
            csv_text = file_content.decode('utf-8', errors='ignore')
            
            # Read CSV into DataFrame
            df = pd.read_csv(io.StringIO(csv_text))
            
            # Convert all columns to string and concatenate
            text_parts = []
            
            # Add column headers
            headers = ' '.join(df.columns.astype(str))
            text_parts.append(f"Column Headers: {headers}")
            
            # Add row data
            for index, row in df.iterrows():
                row_text = ' '.join(row.astype(str).values)
                text_parts.append(row_text)
                
                # Limit to first 1000 rows to avoid memory issues
                if index >= 1000:
                    text_parts.append("... (truncated due to size)")
                    break
            
            return '\n'.join(text_parts)
            
        except Exception as e:
            logger.error(f"Error extracting from CSV file: {str(e)}")
            # Fallback: return raw text
            return file_content.decode('utf-8', errors='ignore')

    async def _extract_from_docx(self, file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            # Create BytesIO object from file content
            doc_stream = io.BytesIO(file_content)
            
            # Load document
            doc = docx.Document(doc_stream)
            
            # Extract text from paragraphs
            text_parts = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text.strip())
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_parts.append(cell.text.strip())
            
            return '\n'.join(text_parts)
            
        except Exception as e:
            logger.error(f"Error extracting from DOCX file: {str(e)}")
            raise

    async def _extract_from_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            # Create BytesIO object from file content
            pdf_stream = io.BytesIO(file_content)
            
            # Read PDF
            pdf_reader = PyPDF2.PdfReader(pdf_stream)
            
            # Extract text from all pages
            text_parts = []
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_parts.append(f"Page {page_num + 1}:\n{page_text.strip()}")
                except Exception as page_error:
                    logger.warning(f"Error extracting page {page_num + 1}: {str(page_error)}")
                    continue
            
            if not text_parts:
                raise ValueError("No text could be extracted from PDF")
            
            return '\n\n'.join(text_parts)
            
        except Exception as e:
            logger.error(f"Error extracting from PDF file: {str(e)}")
            raise

    async def _extract_from_json(self, file_content: bytes) -> str:
        """Extract text from JSON file"""
        try:
            import json
            
            # Parse JSON
            json_text = file_content.decode('utf-8', errors='ignore')
            json_data = json.loads(json_text)
            
            # Extract text content recursively
            text_parts = []
            self._extract_text_from_json_recursive(json_data, text_parts)
            
            return '\n'.join(text_parts) if text_parts else json_text
            
        except Exception as e:
            logger.error(f"Error extracting from JSON file: {str(e)}")
            # Fallback: return raw JSON as text
            return file_content.decode('utf-8', errors='ignore')

    async def _extract_from_xml(self, file_content: bytes) -> str:
        """Extract text from XML file"""
        try:
            import xml.etree.ElementTree as ET
            
            # Parse XML
            xml_text = file_content.decode('utf-8', errors='ignore')
            root = ET.fromstring(xml_text)
            
            # Extract all text content
            text_parts = []
            for elem in root.iter():
                if elem.text and elem.text.strip():
                    text_parts.append(elem.text.strip())
                if elem.tail and elem.tail.strip():
                    text_parts.append(elem.tail.strip())
            
            return '\n'.join(text_parts) if text_parts else xml_text
            
        except Exception as e:
            logger.error(f"Error extracting from XML file: {str(e)}")
            # Fallback: return raw XML as text
            return file_content.decode('utf-8', errors='ignore')

    def _extract_text_from_json_recursive(self, data, text_parts, max_depth=10, current_depth=0):
        """Recursively extract text from JSON data"""
        if current_depth > max_depth:
            return
        
        try:
            if isinstance(data, dict):
                for key, value in data.items():
                    # Add key as context
                    if isinstance(key, str) and len(key.strip()) > 0:
                        text_parts.append(f"Key: {key}")
                    
                    # Process value
                    if isinstance(value, str) and len(value.strip()) > 0:
                        text_parts.append(value.strip())
                    elif isinstance(value, (dict, list)):
                        self._extract_text_from_json_recursive(value, text_parts, max_depth, current_depth + 1)
                    else:
                        # Convert other types to string
                        text_parts.append(str(value))
                        
            elif isinstance(data, list):
                for item in data:
                    if isinstance(item, str) and len(item.strip()) > 0:
                        text_parts.append(item.strip())
                    elif isinstance(item, (dict, list)):
                        self._extract_text_from_json_recursive(item, text_parts, max_depth, current_depth + 1)
                    else:
                        text_parts.append(str(item))
                        
            elif isinstance(data, str) and len(data.strip()) > 0:
                text_parts.append(data.strip())
                
        except Exception as e:
            logger.warning(f"Error in recursive JSON extraction: {str(e)}")

    def get_file_info(self, filename: str) -> dict:
        """Get information about the file"""
        try:
            extension = '.' + filename.split('.')[-1].lower() if '.' in filename else ''
            mime_type = self.supported_extensions.get(extension, 'unknown')
            
            return {
                'filename': filename,
                'extension': extension,
                'mime_type': mime_type,
                'is_supported': extension in self.supported_extensions
            }
            
        except Exception as e:
            logger.error(f"Error getting file info: {str(e)}")
            return {
                'filename': filename,
                'extension': 'unknown',
                'mime_type': 'unknown',
                'is_supported': False
            }