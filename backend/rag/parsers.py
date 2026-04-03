from pathlib import Path
from typing import List, Dict, Any
from pypdf import PdfReader
from docx import Document
import openpyxl
import re


class StructuredChunk:
    """Represents a structured chunk with rich metadata"""
    def __init__(self, text: str, metadata: Dict[str, Any]):
        self.text = text.strip()
        self.metadata = metadata


def read_pdf_structured(file_path: str) -> List[StructuredChunk]:
    """Extract PDF with page numbers and structure preservation"""
    reader = PdfReader(file_path)
    chunks = []
    
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if not text or not text.strip():
            continue
            
        # Split by paragraphs (double newlines or significant breaks)
        paragraphs = re.split(r'\n\s*\n', text)
        
        for para_idx, para in enumerate(paragraphs):
            para = para.strip()
            if len(para) < 20:  # Skip very short fragments
                continue
                
            # Detect if this looks like a heading (short, capitalized, etc.)
            is_heading = (
                len(para) < 100 and 
                para.isupper() or 
                (para[0].isupper() and not para.endswith('.'))
            )
            
            chunks.append(StructuredChunk(
                text=para,
                metadata={
                    "page": page_num,
                    "paragraph_index": para_idx,
                    "is_heading": is_heading,
                    "file_type": "pdf"
                }
            ))
    
    return chunks


def read_docx_structured(file_path: str) -> List[StructuredChunk]:
    """Extract DOCX with headings, paragraphs, and bullet points preserved"""
    doc = Document(file_path)
    chunks = []
    current_section = "Document Start"
    
    for para_idx, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if not text:
            continue
        
        # Detect heading styles
        is_heading = False
        heading_level = None
        
        if para.style.name.startswith('Heading'):
            is_heading = True
            try:
                heading_level = int(para.style.name.split()[-1])
            except:
                heading_level = 1
            current_section = text
        
        # Detect bullet points or numbered lists
        is_list_item = para.style.name in ['List Bullet', 'List Number', 'List Paragraph']
        
        chunks.append(StructuredChunk(
            text=text,
            metadata={
                "paragraph_index": para_idx,
                "section": current_section,
                "is_heading": is_heading,
                "heading_level": heading_level,
                "is_list_item": is_list_item,
                "style": para.style.name,
                "file_type": "docx"
            }
        ))
    
    return chunks


def read_txt_structured(file_path: str) -> List[StructuredChunk]:
    """Extract TXT with paragraph preservation"""
    text = Path(file_path).read_text(encoding="utf-8", errors="ignore")
    chunks = []
    
    # Split by paragraphs
    paragraphs = re.split(r'\n\s*\n', text)
    current_section = "Document Start"
    
    for para_idx, para in enumerate(paragraphs):
        para = para.strip()
        if len(para) < 20:
            continue
        
        # Detect headings (short lines, possibly all caps or title case)
        is_heading = (
            len(para) < 100 and 
            (para.isupper() or para.istitle()) and
            not para.endswith('.')
        )
        
        if is_heading:
            current_section = para
        
        chunks.append(StructuredChunk(
            text=para,
            metadata={
                "paragraph_index": para_idx,
                "section": current_section,
                "is_heading": is_heading,
                "file_type": "txt"
            }
        ))
    
    return chunks


def read_xlsx_structured(file_path: str) -> List[StructuredChunk]:
    """Extract Excel with row-level understanding - improved for better readability"""
    wb = openpyxl.load_workbook(file_path, data_only=True)
    chunks = []
    
    for sheet_name in wb.sheetnames:
        sheet = wb[sheet_name]
        
        # Get headers from first row
        headers = []
        for cell in sheet[1]:
            headers.append(str(cell.value) if cell.value else "")
        
        # Process data rows
        for row_idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
            # Create structured text from row with better formatting
            row_data = []
            row_dict = {}
            
            for header, value in zip(headers, row):
                if value is not None and str(value).strip():
                    row_data.append(f"{header}: {value}")
                    row_dict[header] = value
            
            if not row_data:
                continue
            
            # Format text with line breaks for better readability
            text = "\n".join(row_data)
            
            # Add row identifier if Transaction_ID exists
            row_id = row_dict.get("Transaction_ID", f"Row_{row_idx}")
            
            chunks.append(StructuredChunk(
                text=f"[{row_id}]\n{text}",
                metadata={
                    "sheet": sheet_name,
                    "row": row_idx,
                    "row_id": str(row_id),
                    "file_type": "xlsx"
                }
            ))
    
    return chunks


def extract_structured(file_path: str) -> List[StructuredChunk]:
    """Main extraction function that returns structured chunks"""
    suffix = Path(file_path).suffix.lower()
    
    if suffix == ".pdf":
        return read_pdf_structured(file_path)
    elif suffix == ".docx":
        return read_docx_structured(file_path)
    elif suffix == ".txt":
        return read_txt_structured(file_path)
    elif suffix in [".xlsx", ".xls"]:
        return read_xlsx_structured(file_path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")


# Legacy function for backward compatibility
def extract_text(file_path: str) -> str:
    """Legacy function - returns plain text"""
    chunks = extract_structured(file_path)
    return "\n\n".join([chunk.text for chunk in chunks])