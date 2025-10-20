import os
import logging
import fitz  # PyMuPDF
from typing import List, Tuple, Optional
import base64
from io import BytesIO
from PIL import Image


class PDFProcessor:
    """
    Processes PDF files to extract text content and images in a format
    similar to HTML processing for threat intelligence reports.
    """
    
    def __init__(self):
        self.supported_extensions = ['.pdf']
    
    @staticmethod
    def is_pdf_file(file_path: str) -> bool:
        """Check if the given path is a PDF file."""
        return os.path.isfile(file_path) and file_path.lower().endswith('.pdf')
    
    def extract_text_and_images(self, pdf_path: str) -> Optional[str]:
        """
        Extract text content and images from PDF file.
        Returns HTML-like structure similar to web scraping output.
        """
        if not self.is_pdf_file(pdf_path):
            logging.error(f"File {pdf_path} is not a valid PDF file")
            return None
            
        doc = None
        try:
            logging.info(f'\t\t\tOpening PDF file: {os.path.basename(pdf_path)}')
            doc = fitz.open(pdf_path)
            
            html_content = []
            html_content.append('<body>')
            
            # Process each page
            page_count = len(doc)
            for page_num in range(page_count):
                logging.info(f'\t\t\tProcessing page {page_num + 1}/{page_count}')
                page = doc.load_page(page_num)
                
                # Extract text blocks with formatting
                text_blocks = page.get_text("dict")
                page_content = self._process_text_blocks(text_blocks, page_num)
                
                # Extract images from the page
                image_content = self._extract_page_images(page, page_num)
                
                # Combine text and images for this page
                if page_content or image_content:
                    html_content.append(f'<div class="page" data-page="{page_num + 1}">')
                    html_content.extend(page_content)
                    html_content.extend(image_content)
                    html_content.append('</div>')
            
            html_content.append('</body>')
            
            result = '\n'.join(html_content)
            logging.info(f'\t\t\tSuccessfully processed PDF with {page_count} pages')
            return result
            
        except Exception as e:
            logging.error(f'\t\t\tFailed to process PDF file {pdf_path}: {str(e)}')
            return None
        finally:
            if doc:
                doc.close()
    
    def _process_text_blocks(self, text_dict: dict, page_num: int) -> List[str]:
        """Process text blocks and convert to HTML-like structure."""
        html_blocks = []
        
        for block in text_dict.get("blocks", []):
            if "lines" not in block:
                continue
                
            block_text = []
            
            for line in block["lines"]:
                line_text = []
                
                for span in line.get("spans", []):
                    text = span.get("text", "").strip()
                    if text:
                        # Determine if this might be a heading based on font size
                        font_size = span.get("size", 12)
                        flags = span.get("flags", 0)
                        
                        # Check for bold text (flag 16) or larger font size
                        is_bold = (flags & 16) != 0
                        is_large = font_size > 14
                        
                        if is_bold and is_large:
                            text = f'<h1>{text}</h1>'
                        elif is_bold or is_large:
                            text = f'<h2>{text}</h2>'
                        elif is_bold:
                            text = f'<strong>{text}</strong>'
                        
                        line_text.append(text)
                
                if line_text:
                    block_text.append(' '.join(line_text))
            
            if block_text:
                # Join lines and wrap in paragraph
                paragraph_text = '\n'.join(block_text)
                if paragraph_text.strip():
                    html_blocks.append(f'<p>{paragraph_text}</p>')
        
        return html_blocks
    
    def _extract_page_images(self, page, page_num: int) -> List[str]:
        """Extract images from a PDF page."""
        image_list = []
        
        try:
            images = page.get_images()
            
            for img_index, img in enumerate(images):
                try:
                    # Get image data
                    xref = img[0]
                    pix = fitz.Pixmap(page.parent, xref)
                    
                    # Skip very small images (likely icons or decorations)
                    if pix.width < 100 or pix.height < 100:
                        pix = None
                        continue
                    
                    # Convert to PIL Image
                    img_data = pix.tobytes("png")
                    
                    # Create a data URL for the image
                    img_b64 = base64.b64encode(img_data).decode()
                    data_url = f"data:image/png;base64,{img_b64}"
                    
                    # Create image info structure similar to web scraping
                    image_info = f'[Image Info:\n- Page: {page_num + 1}\n- Index: {img_index + 1}\n{data_url}]'
                    image_list.append(f'<div class="image-container">{image_info}</div>')
                    
                    pix = None  # Clean up
                    
                except Exception as e:
                    logging.warning(f'\t\t\tFailed to extract image {img_index} from page {page_num + 1}: {str(e)}')
                    continue
                    
        except Exception as e:
            logging.warning(f'\t\t\tFailed to extract images from page {page_num + 1}: {str(e)}')
        
        return image_list
    
    def get_pdf_metadata(self, pdf_path: str) -> dict:
        """Extract metadata from PDF file."""
        doc = None
        try:
            doc = fitz.open(pdf_path)
            metadata = doc.metadata
            page_count = len(doc)
            result = {
                'title': metadata.get('title', os.path.basename(pdf_path)),
                'author': metadata.get('author', 'Unknown'),
                'subject': metadata.get('subject', ''),
                'creator': metadata.get('creator', ''),
                'producer': metadata.get('producer', ''),
                'creation_date': metadata.get('creationDate', ''),
                'modification_date': metadata.get('modDate', ''),
                'page_count': page_count
            }
            return result
        except Exception as e:
            logging.error(f"Failed to extract metadata from {pdf_path}: {str(e)}")
            return {'title': os.path.basename(pdf_path), 'page_count': 0}
        finally:
            if doc:
                doc.close()