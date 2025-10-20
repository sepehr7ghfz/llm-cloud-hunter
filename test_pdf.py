#!/usr/bin/env python3
"""
Test script to verify PDF processing functionality.
This script tests the PDF processor with existing PDF files in the project.
"""

import os
import sys
from pdf_processor import PDFProcessor
from main import main

def test_pdf_processor():
    """Test the PDF processor with a sample PDF file."""
    
    # Find the first available PDF file
    pdf_directories = [
        "APT28 reports",
        "APT29 reports", 
        "APT41 Reports"
    ]
    
    test_pdf = None
    for directory in pdf_directories:
        if os.path.exists(directory):
            for file in os.listdir(directory):
                if file.lower().endswith('.pdf'):
                    test_pdf = os.path.join(directory, file)
                    break
            if test_pdf:
                break
    
    if not test_pdf:
        print("No PDF files found for testing.")
        return False
    
    print(f"Testing PDF processor with: {test_pdf}")
    
    # Test PDF processor directly
    processor = PDFProcessor()
    
    # Test metadata extraction
    print("\n1. Testing metadata extraction...")
    metadata = processor.get_pdf_metadata(test_pdf)
    print(f"   Title: {metadata.get('title', 'N/A')}")
    print(f"   Author: {metadata.get('author', 'N/A')}")
    print(f"   Pages: {metadata.get('page_count', 'N/A')}")
    
    # Test content extraction
    print("\n2. Testing content extraction...")
    content = processor.extract_text_and_images(test_pdf)
    
    if content:
        print(f"   ✓ Successfully extracted content ({len(content)} characters)")
        # Show a small preview
        preview = content[:500] + "..." if len(content) > 500 else content
        print(f"   Preview: {preview}")
        return True
    else:
        print("   ✗ Failed to extract content")
        return False

def test_full_pipeline():
    """Test the full pipeline with a PDF file."""
    
    # Find a small PDF file for testing
    test_files = []
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.lower().endswith('.pdf'):
                file_path = os.path.join(root, file)
                file_size = os.path.getsize(file_path)
                # Prefer smaller files for testing (under 5MB)
                if file_size < 5 * 1024 * 1024:
                    test_files.append((file_path, file_size))
    
    if not test_files:
        print("No suitable PDF files found for full pipeline testing.")
        return
    
    # Sort by size and pick the smallest
    test_files.sort(key=lambda x: x[1])
    test_pdf = test_files[0][0]
    
    print(f"\n3. Testing full pipeline with: {test_pdf}")
    print(f"   File size: {test_files[0][1] / 1024:.1f} KB")
    
    # Test with a single PDF
    try:
        main([test_pdf])
        print("   ✓ Full pipeline test completed successfully")
    except Exception as e:
        print(f"   ✗ Full pipeline test failed: {e}")

if __name__ == "__main__":
    print("=== LLM Cloud Hunter PDF Processing Test ===")
    
    # Test 1: PDF Processor functionality
    success = test_pdf_processor()
    
    if success:
        print("\n" + "="*50)
        response = input("PDF processor test passed! Run full pipeline test? (y/n): ")
        if response.lower() in ['y', 'yes']:
            test_full_pipeline()
    else:
        print("\nPDF processor test failed. Please check the PDF processing setup.")
    
    print("\n=== Test Complete ===")