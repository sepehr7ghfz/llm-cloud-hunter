#!/usr/bin/env python3
"""
Quick test script for APT reports processing.
Processes a few files from each APT group for testing purposes.
"""

import os
import time
from pathlib import Path
from dotenv import load_dotenv

from utils import setup_logging, dump_yaml
from llm_cloud_hunter import LLMCloudHunter


def quick_test_apt_processing():
    """Test processing with a few files from each APT group."""
    
    print("Quick Test: APT Reports Processing")
    print("="*50)
    
    # Setup
    setup_logging()
    load_dotenv()
    
    # Create test output directory
    test_output_dir = Path("apt_test_output")
    test_output_dir.mkdir(exist_ok=True)
    
    # Define APT folders and select first file from each
    apt_groups = {
        "APT28": "APT28 reports",
        "APT29": "APT29 reports", 
        "APT41": "APT41 Reports"
    }
    
    llm_cloud_hunter = LLMCloudHunter()
    
    for apt_name, folder_name in apt_groups.items():
        folder_path = Path(folder_name)
        
        if not folder_path.exists():
            print(f"⚠️  Folder '{folder_name}' not found, skipping {apt_name}")
            continue
            
        pdf_files = list(folder_path.glob("*.pdf"))
        
        if not pdf_files:
            print(f"⚠️  No PDF files found in '{folder_name}', skipping {apt_name}")
            continue
        
        # Take first PDF file for testing
        test_file = pdf_files[0]
        print(f"\n📄 Testing {apt_name}: {test_file.name}")
        
        try:
            start_time = time.time()
            
            # Process the PDF
            attack_cases = llm_cloud_hunter.process_source(str(test_file))
            
            elapsed = time.time() - start_time
            print(f"   ⏱️  Processed in {elapsed:.1f}s")
            
            # Save results
            if attack_cases:
                for i, (rules, case_number) in enumerate(attack_cases):
                    if case_number is not None:
                        output_file = test_output_dir / f"{apt_name}_{test_file.stem}_case_{case_number}.yaml"
                    else:
                        output_file = test_output_dir / f"{apt_name}_{test_file.stem}.yaml"
                    
                    if rules is not None:
                        content = dump_yaml(rules)
                        print(f"   ✅ Rules generated: {output_file.name}")
                    else:
                        content = f"# No rules generated for {test_file.name}\n"
                        print(f"   ⭕ No rules generated: {output_file.name}")
                    
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(content)
            else:
                output_file = test_output_dir / f"{apt_name}_{test_file.stem}_EMPTY.yaml"
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(f"# No attack cases found in {test_file.name}\n")
                print(f"   ⭕ No attack cases found: {output_file.name}")
                
        except Exception as e:
            print(f"   ❌ Error processing {test_file.name}: {str(e)}")
            
            # Save error info
            error_file = test_output_dir / f"{apt_name}_{test_file.stem}_ERROR.yaml"
            with open(error_file, 'w', encoding='utf-8') as f:
                f.write(f"# Error processing {test_file.name}\n# Error: {str(e)}\n")
    
    print(f"\n📁 Test results saved in: {test_output_dir.absolute()}")
    print("💡 If results look good, run 'python process_all_apt_reports.py' for full processing")


if __name__ == "__main__":
    quick_test_apt_processing()