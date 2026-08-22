# treasury-ai-label-verification

AI-powered alcohol label verification prototype that extracts and validates label information, checks government warning requirements, and provides automated verification results with human-review indicators.



1\. Approach

The goal of this prototype is to help TTB analysts quickly verify whether an alcohol beverage label matches the information submitted in an application. The system follows a simple, modular pipeline designed for clarity, speed, and extensibility:



Image Upload  

The user uploads a label image through a Streamlit interface.



OCR Extraction  

The system extracts raw text from the image using a lightweight OCR engine.

The output is intentionally unprocessed to preserve all visible text.



Text Parsing \& Normalization  

The raw OCR text is cleaned, normalized, and segmented into meaningful fields such as brand name, class/type, ABV, net contents, and government warning.



Field Matching  

Parsed text is compared against expected TTB-required fields.

Each field is assigned:



A match status (match / mismatch / not found)



A confidence score



The extracted value used for comparison



JSON Output  

The final result is returned as structured JSON for easy review by analysts.



This approach prioritizes clarity, modularity, and fast iteration. Each step can be independently improved (e.g., better OCR, more robust parsing, fuzzy matching).



2\. Tools Used

Python 3.10+ — Core language for the backend logic



Streamlit — Front-end UI for image upload and result visualization



Pytesseract / EasyOCR — OCR extraction from label images



Regex + custom parsing rules — For text segmentation and normalization



FuzzyWuzzy / RapidFuzz — For approximate string matching



Pillow — Image preprocessing



JSON — Structured output format



Git + GitHub — Version control and repository hosting



These tools were selected for simplicity, transparency, and ease of deployment.



3\. Assumptions Made

Images are reasonably legible  

The prototype assumes labels are not heavily distorted, blurred, or obstructed.



Government warning must match exactly  

The standard TTB government warning text is treated as a strict match requirement.



OCR errors may occur  

Minor OCR mistakes (e.g., punctuation, capitalization) are expected and handled through normalization and fuzzy matching.



Prototype scope is limited  

The system does not validate:



Font sizes



Layout requirements



Color contrast



COLA integration



Multi-language labels



Single-label processing  

Batch processing is possible but not included in this prototype.



No external APIs  

All processing is done locally for simplicity and portability.



4\. System Architecture

app.py — Streamlit UI and pipeline orchestration



app/ocr.py — OCR extraction logic



app/parsing.py — Text normalization and segmentation



app/matching.py — Field comparison and confidence scoring



requirements.txt — Dependency list



README.md — Setup and run instructions



docs/APPROACH.md — This document



The architecture is intentionally simple and easy to extend.



5\. Future Improvements

Add image preprocessing (deskewing, denoising)



Improve parsing with NLP models



Add batch label verification



Add COLA database integration



Add confidence heatmaps for OCR text



Add multi-language support

