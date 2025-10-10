# EasyOCR Pipeline Test Report

**Test Date:** 2025-08-21T20:32:01.351634
**Test Name:** edge_browser_test
**Capture Mode:** full
**Capture Time:** 0.335s

## Performance Summary

- **Screenshot Capture:** 0.335s
- **OCR Processing:** 4.22s
- **LLM Analysis:** 120.40s
- **Total Pipeline Time:** 124.62s

## Text Extraction Results

- **Characters Extracted:** 1480
- **OCR Engine:** EasyOCR
- **OCR Success:** ✅

## LLM Analysis

- **Model Used:** gpt-oss:20b
- **Prompt Length:** 2040 characters
- **Analysis Success:** ❌

## Files Generated

All test files are saved in: `pipeline_tests/easyocr_test_20250821_203159`

- `capture_metadata.json` - Screenshot capture details
- `test_results.json` - Complete test results
- `edge_browser_test/` - Pipeline files:
  - `1_screenshot.png` - Captured screenshot
  - `2_ocr_output.json` - OCR results
  - `3_extracted_text.txt` - Extracted text
  - `4_llm_prompt.txt` - GPT-OSS prompt
  - `5_llm_response.json` - GPT-OSS analysis
  - `pipeline_results.json` - Pipeline summary
