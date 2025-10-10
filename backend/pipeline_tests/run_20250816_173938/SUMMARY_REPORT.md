# Pipeline Comparison Test Report

**Test Date:** 2025-08-16T17:39:40.602860
**Test Name:** gemma_fixed
**Capture Mode:** full

## Performance Summary

- **PaddleOCR + GPT-OSS:** 49.73 seconds
- **Gemma3:27b:** 198.51 seconds
- **Faster Pipeline:** PaddleOCR + GPT-OSS
- **Speed Improvement:** 299.2%

## Pipeline 1: PaddleOCR + GPT-OSS

- **OCR Engine:** EasyOCR (Fallback)
- **OCR Time:** 8.81s
- **Text Extracted:** 5813 characters
- **LLM Model:** gpt-oss:20b
- **LLM Time:** 40.92s

## Pipeline 2: Gemma3:27b with Context

- **Model:** gemma3:27b
- **OCR Time:** 18.42s
- **Analysis Time:** 180.08s
- **Total Time:** 198.51s

## Files Generated

All test files are saved in: `pipeline_tests/run_20250816_173938`

- `capture_metadata.json` - Screenshot capture details
- `comparison_results.json` - Complete test results
- `[test_name]_paddle_gpt/` - PaddleOCR + GPT-OSS pipeline files
- `[test_name]_gemma3/` - Gemma3:27b analysis pipeline files
