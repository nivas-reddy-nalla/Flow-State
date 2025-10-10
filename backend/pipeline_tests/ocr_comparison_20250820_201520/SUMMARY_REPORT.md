# OCR Engine Comparison Test Report

**Test Date:** 2025-08-20T20:15:23.241527
**Test Name:** flowstate_test
**Capture Mode:** full
**Capture Time:** 0.509s

## Performance Summary

### Total Pipeline Time
- **PaddleOCR + GPT-OSS:** 119.17 seconds
- **EasyOCR + GPT-OSS:** 72.58 seconds
- **Faster Pipeline:** EasyOCR
- **Time Difference:** 46.59 seconds

### OCR Processing Time
- **PaddleOCR:** 8.79 seconds
- **EasyOCR:** 20.01 seconds
- **OCR Speed Improvement:** 56.1%

## Text Extraction Comparison

- **PaddleOCR Text Length:** 6257 characters
- **EasyOCR Text Length:** 6257 characters
- **Text Difference:** 0 characters

## Engine Configuration

- **PaddleOCR:** EasyOCR (Fallback)
- **EasyOCR:** EasyOCR

## Pipeline 1: PaddleOCR + GPT-OSS

- **OCR Engine:** EasyOCR (Fallback)
- **OCR Time:** 8.79s
- **Text Extracted:** 6257 characters
- **LLM Model:** gpt-oss:20b
- **LLM Time:** 110.38s
- **Total Time:** 119.17s

## Pipeline 2: EasyOCR + GPT-OSS

- **OCR Engine:** EasyOCR
- **OCR Time:** 20.01s
- **Text Extracted:** 6257 characters
- **LLM Model:** gpt-oss:20b
- **LLM Time:** 52.57s
- **Total Time:** 72.58s

## Files Generated

All test files are saved in: `pipeline_tests/ocr_comparison_20250820_201520`

- `capture_metadata.json` - Screenshot capture details
- `comparison_results.json` - Complete test results
- `[test_name]_paddle_gpt/` - PaddleOCR + GPT-OSS pipeline files
- `[test_name]_easyocr_gpt/` - EasyOCR + GPT-OSS pipeline files

## Recommendations

⚠️ **EasyOCR is currently faster** - Check if Docker PaddleOCR is running
- PaddleOCR may be falling back to EasyOCR if Docker service is not available
