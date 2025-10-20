#!/usr/bin/env python3
"""
Example script demonstrating how to use LLM Cloud Hunter with PDF files.
This script shows various ways to process PDF-based threat intelligence reports.
"""

import os
import sys
from main import main

def process_pdf_examples():
    """
    Example function showing how to process different types of PDF files.
    """
    
    sources = []
    
    # Example 1: Process a single PDF file (replace with actual path)
    pdf_file = "example_threat_report.pdf"
    if os.path.exists(pdf_file):
        sources.append(pdf_file)
        print(f"Added PDF: {pdf_file}")
    
    # Example 2: Process multiple PDF files from a directory
    pdf_directory = "pdf_reports"  # Replace with actual directory
    if os.path.exists(pdf_directory):
        for file in os.listdir(pdf_directory):
            if file.lower().endswith('.pdf'):
                full_path = os.path.join(pdf_directory, file)
                sources.append(full_path)
                print(f"Added PDF: {full_path}")
    
    # Example 3: Mix URLs and PDF files
    sources.extend([
        # URLs
        'https://permiso.io/blog/s/anatomy-of-attack-exposed-keys-to-crypto-mining/',
        
        # PDF files (add your actual PDF paths here)
        # 'path/to/incident_report.pdf',
        # 'path/to/threat_analysis.pdf',
    ])
    
    if not sources:
        print("No sources found. Please add PDF files or URLs to process.")
        print("Usage examples:")
        print("1. Place PDF files in the same directory as this script")
        print("2. Create a 'pdf_reports' directory with PDF files")
        print("3. Modify the sources list in this script with your file paths")
        return
    
    print(f"\nProcessing {len(sources)} sources:")
    for i, source in enumerate(sources, 1):
        source_type = "PDF" if source.lower().endswith('.pdf') else "URL"
        print(f"{i}. {source_type}: {source}")
    
    print("\nStarting processing...")
    main(sources)
    print("Processing completed!")

def validate_pdf_file(pdf_path: str) -> bool:
    """
    Validate if a PDF file exists and is readable.
    """
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file '{pdf_path}' not found.")
        return False
    
    if not pdf_path.lower().endswith('.pdf'):
        print(f"Error: '{pdf_path}' is not a PDF file.")
        return False
    
    try:
        # Try to open the file to check if it's readable
        with open(pdf_path, 'rb') as f:
            # Read first few bytes to check if it's a PDF
            header = f.read(4)
            if header != b'%PDF':
                print(f"Error: '{pdf_path}' is not a valid PDF file.")
                return False
    except Exception as e:
        print(f"Error: Cannot read PDF file '{pdf_path}': {e}")
        return False
    
    return True

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Process PDF files provided as command line arguments
        sources = []
        for pdf_path in sys.argv[1:]:
            if validate_pdf_file(pdf_path):
                sources.append(pdf_path)
                print(f"✓ Added: {pdf_path}")
            else:
                print(f"✗ Skipped: {pdf_path}")
        
        if sources:
            print(f"\nProcessing {len(sources)} PDF file(s)...")
            main(sources)
        else:
            print("No valid PDF files to process.")
    else:
        # Run example processing
        process_pdf_examples()