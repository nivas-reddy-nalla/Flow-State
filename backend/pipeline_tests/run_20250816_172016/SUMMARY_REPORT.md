# Pipeline Comparison Test Report

**Test Date:** 2025-08-16T17:20:19.039729
**Test Name:** cursor_test
**Capture Mode:** full

## Performance Summary

- **PaddleOCR + GPT-OSS:** 67.87 seconds
- **Gemma3 Vision:** 0.04 seconds
- **Faster Pipeline:** Gemma Vision
- **Speed Improvement:** 99.9%

## Pipeline 1: PaddleOCR + GPT-OSS

- **OCR Engine:** EasyOCR (Fallback)
- **OCR Time:** 10.75s
- **Text Extracted:** 6022 characters
- **LLM Model:** gpt-oss:20b
- **LLM Time:** 57.12s

## Pipeline 2: Gemma3 Vision

- **Model:** gemma2:27b (fallback)
- **Processing Time:** 0.04s
- **Fallback Used:** True

## Files Generated

All test files are saved in: `pipeline_tests/run_20250816_172016`

- `capture_metadata.json` - Screenshot capture details
- `comparison_results.json` - Complete test results
- `[test_name]_paddle_gpt/` - PaddleOCR + GPT-OSS pipeline files
- `[test_name]_gemma_vision/` - Gemma3 Vision pipeline files
