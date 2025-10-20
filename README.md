# LLM Cloud Hunter

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

## Overview

LLM Cloud Hunter automatically extracts detection rules from Cloud-based Cyber Threat Intelligence (CTI) reports. It supports both web URLs and PDF files as input sources.

## Running Instructions

### Processing URLs
To run LLM-Cloud-Hunter with web URLs, use the main.py file and add URLs to the sources list:

```python
if __name__ == '__main__':
    sources = []
    sources.append('https://sysdig.com/blog/cloud-breach-terraform-data-theft/')
```

### Processing PDF Files (New Feature)
LLM Cloud Hunter now supports PDF files as input! You can process threat intelligence reports in PDF format:

```python
if __name__ == '__main__':
    sources = []
    # Add PDF files
    sources.append('path/to/threat_report.pdf')
    sources.append('C:/Users/user/Documents/incident_report.pdf')
    
    # You can also mix URLs and PDF files
    sources.append('https://permiso.io/blog/s/anatomy-of-attack-exposed-keys-to-crypto-mining/')
```

### Using the PDF Processing Helper
For easier PDF processing, use the provided helper script:

```bash
# Process specific PDF files
python process_pdfs.py report1.pdf report2.pdf

# Process all PDFs in current directory (if any)
python process_pdfs.py
```

### Requirements for PDF Processing
Make sure to install the additional PDF processing dependencies:

```bash
pip install -r requirements.txt
```

The new requirements include:
- PyPDF2
- pdfplumber  
- pillow
- pymupdf

### Supported Input Types
- **Web URLs**: Cybersecurity blog posts, incident reports, threat analysis articles
- **PDF Files**: Threat intelligence reports, incident response documents, security research papers

### Output:
Detection rules are saved in the `output` folder using the source name (URL domain or PDF filename)


## 📄 Citation and DOI

If you use this repository, please cite it using the following DOI:

[![DOI](https://zenodo.org/badge/DOI/14884182.svg)](https://zenodo.org/records/14884182)

### 📑 Citation (BibTeX)
For citing the **artifact**, use:

```bibtex
@article{schwartz2024llmcloudhunter,
  title={Llmcloudhunter: Harnessing llms for automated extraction of detection rules from cloud-based cti},
  author={Schwartz, Yuval and Benshimol, Lavi and Mimran, Dudu and Elovici, Yuval and Shabtai, Asaf},
  journal={arXiv preprint arXiv:2407.05194},
  year={2024}
}
```
