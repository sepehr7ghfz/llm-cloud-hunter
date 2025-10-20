#!/usr/bin/env python3
"""
Batch processing script for APT reports.
Processes all PDF files in APT28, APT29, and APT41 report folders
and saves generated rules in corresponding output directories.
"""

import os
import time
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

from utils import setup_logging, dump_yaml
from llm_cloud_hunter import LLMCloudHunter


def create_output_structure():
    """Create output directory structure for APT reports."""
    base_output_dir = Path("apt_output")
    apt_folders = ["APT28_reports", "APT29_reports", "APT41_reports"]
    
    for folder in apt_folders:
        output_path = base_output_dir / folder
        output_path.mkdir(parents=True, exist_ok=True)
        print(f"Created output directory: {output_path}")
    
    return base_output_dir


def get_pdf_files_by_apt_group():
    """Get all PDF files organized by APT group."""
    apt_groups = {
        "APT28": "APT28 reports",
        "APT29": "APT29 reports", 
        "APT41": "APT41 Reports"  
    }
    
    pdf_files = {}
    total_files = 0
    
    for apt_name, folder_name in apt_groups.items():
        folder_path = Path(folder_name)
        if folder_path.exists():
            pdf_list = list(folder_path.glob("*.pdf"))
            pdf_files[apt_name] = pdf_list
            total_files += len(pdf_list)
            print(f"Found {len(pdf_list)} PDF files in {folder_name}")
        else:
            pdf_files[apt_name] = []
            print(f"Warning: Folder '{folder_name}' not found")
    
    print(f"Total PDF files found: {total_files}")
    return pdf_files


def save_result(apt_group: str, pdf_file: Path, rules: dict | list[dict] | None, 
                case_number: int | None, base_output_dir: Path):
    """Save processing result to appropriate output directory."""
    
    # Create filename based on PDF name and case number
    pdf_name = pdf_file.stem  # filename without extension
    if case_number is not None:
        output_filename = f"{pdf_name}_case_{case_number}.yaml"
    else:
        output_filename = f"{pdf_name}.yaml"
    
    # Determine output directory
    output_dir = base_output_dir / f"{apt_group}_reports"
    output_path = output_dir / output_filename
    
    # Prepare content
    if rules is not None:
        content = dump_yaml(rules)
        status = "SUCCESS"
    else:
        content = "# No rules generated\n# The PDF content did not contain extractable cloud-based attack patterns\n"
        content += f"# Source: {pdf_file}\n"
        content += f"# Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        status = "NO_RULES"
    
    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  [{status}] Saved: {output_path}")
    return status


def process_apt_reports():
    """Main function to process all APT reports."""
    
    print("=" * 60)
    print("APT Reports Batch Processing Script")
    print("=" * 60)
    
    # Setup
    setup_logging()
    load_dotenv()
    
    # Create output structure
    base_output_dir = create_output_structure()
    
    # Get all PDF files
    pdf_files_by_group = get_pdf_files_by_apt_group()
    
    # Initialize LLM Cloud Hunter
    llm_cloud_hunter = LLMCloudHunter()
    
    # Statistics tracking
    stats = {
        "total_processed": 0,
        "total_success": 0,
        "total_no_rules": 0,
        "total_errors": 0,
        "by_group": {}
    }
    
    overall_start_time = time.time()
    
    # Process each APT group
    for apt_group, pdf_list in pdf_files_by_group.items():
        if not pdf_list:
            print(f"\nSkipping {apt_group} - no PDF files found")
            continue
            
        print(f"\n{'='*40}")
        print(f"Processing {apt_group} Reports ({len(pdf_list)} files)")
        print(f"{'='*40}")
        
        group_stats = {"processed": 0, "success": 0, "no_rules": 0, "errors": 0}
        
        for i, pdf_file in enumerate(pdf_list, 1):
            print(f"\n[{i}/{len(pdf_list)}] Processing: {pdf_file.name}")
            
            try:
                start_time = time.time()
                
                # Process the PDF
                attack_cases = llm_cloud_hunter.process_source(str(pdf_file))
                
                # Save results for each case
                case_count = 0
                for rules, case_number in attack_cases:
                    status = save_result(apt_group, pdf_file, rules, case_number, base_output_dir)
                    case_count += 1
                    
                    if status == "SUCCESS":
                        group_stats["success"] += 1
                    else:
                        group_stats["no_rules"] += 1
                
                # If no cases were returned, save an empty result
                if case_count == 0:
                    status = save_result(apt_group, pdf_file, None, None, base_output_dir)
                    group_stats["no_rules"] += 1
                
                group_stats["processed"] += 1
                
                elapsed = time.time() - start_time
                print(f"  Completed in {elapsed:.1f}s")
                
            except Exception as e:
                print(f"  [ERROR] Failed to process {pdf_file.name}: {str(e)}")
                group_stats["errors"] += 1
                
                # Save error result
                error_content = f"# Processing failed\n# Error: {str(e)}\n"
                error_content += f"# Source: {pdf_file}\n"
                error_content += f"# Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                
                output_dir = base_output_dir / f"{apt_group}_reports"
                error_path = output_dir / f"{pdf_file.stem}_ERROR.yaml"
                with open(error_path, 'w', encoding='utf-8') as f:
                    f.write(error_content)
        
        # Update overall stats
        stats["by_group"][apt_group] = group_stats
        stats["total_processed"] += group_stats["processed"]
        stats["total_success"] += group_stats["success"]
        stats["total_no_rules"] += group_stats["no_rules"] 
        stats["total_errors"] += group_stats["errors"]
        
        print(f"\n{apt_group} Summary:")
        print(f"  Processed: {group_stats['processed']}")
        print(f"  Success: {group_stats['success']}")
        print(f"  No Rules: {group_stats['no_rules']}")
        print(f"  Errors: {group_stats['errors']}")
    
    # Final summary
    overall_elapsed = time.time() - overall_start_time
    minutes = int(overall_elapsed / 60)
    seconds = int(overall_elapsed % 60)
    
    print("\n" + "="*60)
    print("FINAL SUMMARY")
    print("="*60)
    print(f"Total files processed: {stats['total_processed']}")
    print(f"Rules generated: {stats['total_success']}")
    print(f"No rules generated: {stats['total_no_rules']}")
    print(f"Processing errors: {stats['total_errors']}")
    print(f"Total processing time: {minutes:02d}:{seconds:02d}")
    print(f"\nResults saved in: {base_output_dir.absolute()}")
    
    # Detailed breakdown
    print(f"\nBreakdown by APT Group:")
    for apt_group, group_stats in stats["by_group"].items():
        success_rate = (group_stats["success"] / max(group_stats["processed"], 1)) * 100
        print(f"  {apt_group}: {group_stats['success']}/{group_stats['processed']} ({success_rate:.1f}% success rate)")
    
    return stats


if __name__ == "__main__":
    try:
        stats = process_apt_reports()
        
        # Save processing summary
        summary_file = Path("apt_output") / "processing_summary.txt"
        with open(summary_file, 'w') as f:
            f.write(f"APT Reports Processing Summary\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"Total files processed: {stats['total_processed']}\n")
            f.write(f"Rules generated: {stats['total_success']}\n")
            f.write(f"No rules generated: {stats['total_no_rules']}\n")
            f.write(f"Processing errors: {stats['total_errors']}\n\n")
            
            f.write("Breakdown by APT Group:\n")
            for apt_group, group_stats in stats["by_group"].items():
                success_rate = (group_stats["success"] / max(group_stats["processed"], 1)) * 100
                f.write(f"  {apt_group}: {group_stats['success']}/{group_stats['processed']} ({success_rate:.1f}% success rate)\n")
        
        print(f"\nProcessing summary saved to: {summary_file.absolute()}")
        
    except KeyboardInterrupt:
        print("\n\nProcessing interrupted by user.")
    except Exception as e:
        print(f"\nFatal error: {e}")