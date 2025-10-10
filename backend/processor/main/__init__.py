"""
FlowState Processor Module - Intelligent Text Processing with LLM

This module provides intelligent text processing capabilities using DeepSeek-R1
via Ollama, integrating LLM analysis with OCR results and database operations.

Public API:
- get_llm_engine(): Get LLM engine for direct text processing
- get_processor_service(): Get processor service for integrated pipeline

Example Usage:
    from processor.main.service import get_processor_service
    from processor.main.engine import get_llm_engine
    
    # Process activity with LLM
    processor = get_processor_service()
    result = processor.process_activity_with_llm(activity_id)
    
    # Direct LLM usage
    llm = get_llm_engine()
    analysis = llm.analyze_text("Your text here")

Features:
- DeepSeek-R1 reasoning capabilities via Ollama
- Comprehensive text analysis (summary, sentiment, classification)
- Actionable insights extraction
- Title and description generation
- Batch processing support
- Integration with FlowState pipeline
"""

# Import main components (avoid circular imports by using strings)
# Direct imports should be used as:
# from processor.main.engine import get_llm_engine
# from processor.main.service import get_processor_service
