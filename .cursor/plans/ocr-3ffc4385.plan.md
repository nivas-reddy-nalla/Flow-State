<!-- 3ffc4385-a303-4201-ad89-e4d1825ec826 7a580a87-64dd-44c7-be21-bf58e1085d60 -->
# FlowState OCR & LLM Modernization Plan

## Executive Summary

Transform FlowState's OCR and content analysis pipeline by replacing PaddleOCR with dots.ocr (a state-of-the-art vision-language model) and evaluating Microsoft's BitNet 1.58b for efficient content analysis.

## Phase 1: PaddleOCR Cleanup (Day 1)

### 1.1 Remove PaddleOCR Dependencies

**Files to clean:**

- `backend/docker/paddleocr/` - entire directory
- `backend/ocr/engines/docker_paddle_engine.py`
- `backend/test_paddleocr.py`
- `backend/test_paddleocr_updated.py`
- `PaddleOCR/` - entire cloned repository

**Config updates:**

- Remove Docker PaddleOCR references from `backend/config.yaml`
- Update `backend/requirements.txt` to remove PaddlePaddle dependencies

### 1.2 Clean Test Infrastructure

**Files to update:**

- `backend/test_ocr_comparison.py` - remove PaddleOCR comparison code
- `backend/test_complete_solution.py` - remove Docker PaddleOCR tests
- Clean up `backend/pipeline_tests/` results referencing PaddleOCR

### 1.3 Update Documentation

**Files to update:**

- `docs/development/compact-context.md` - remove PaddleOCR achievements
- `backend/IMPLEMENTATION_SUMMARY.md` - archive PaddleOCR results
- `tasks/todo.md` - mark PaddleOCR tasks as deprecated

## Phase 2: dots.ocr Evaluation & Integration (Days 2-4)

### 2.1 dots.ocr Analysis

**Key advantages ([source](https://github.com/rednote-hilab/dots.ocr)):**

- **Single unified model**: Combines layout detection + OCR in 1.7B parameters
- **SOTA performance**: Outperforms Doubao-1.5 and Gemini 2.5 Pro on benchmarks
- **Multilingual**: 100+ languages including low-resource ones
- **Rich extraction**: Text, tables, formulas, reading order preservation
- **Production-ready**: vLLM deployment, Docker support

### 2.2 Installation & Setup

```python
# backend/ocr/engines/dots_ocr_engine.py
class DotsOCREngine:
    """
    Integration with dots.ocr vision-language model
    - Direct image-to-structured-output pipeline
    - No separate OCR + layout detection needed
    - LaTeX formula extraction
    - HTML table extraction
    """
```

**Implementation steps:**

1. Clone and setup dots.ocr environment
2. Download model weights (requires ~5GB storage)
3. Create vLLM server deployment script
4. Implement client integration in `backend/ocr/engines/`

### 2.3 dots.ocr vs EasyOCR Comparison

| Feature | dots.ocr | EasyOCR | Winner |

|---------|----------|---------|---------|

| **Architecture** | Vision-Language Model (1.7B) | Traditional OCR | dots.ocr ✓ |

| **Layout Understanding** | Native (tables, formulas) | Text-only | dots.ocr ✓ |

| **Languages** | 100+ | 80+ | dots.ocr ✓ |

| **Formula Recognition** | LaTeX output | None | dots.ocr ✓ |

| **Table Recognition** | HTML output | None | dots.ocr ✓ |

| **Reading Order** | Preserved | Sequential | dots.ocr ✓ |

| **Setup Complexity** | Medium (vLLM) | Simple | EasyOCR ✓ |

| **Resource Usage** | ~5GB model | ~1GB | EasyOCR ✓ |

| **Processing Speed** | ~2-3s/page | ~2-4s/page | Comparable |

| **Accuracy** | SOTA on OmniDocBench | Good | dots.ocr ✓ |

**Recommendation**: dots.ocr for superior capabilities despite higher resource requirements.

### 2.4 Implementation Architecture

```yaml
Pipeline Options:
  Option A - Local vLLM Server:
    - Run: "vllm serve DotsOCR --gpu-memory-utilization 0.95"
    - Integrate via HTTP API
    - Best for: Production deployment
    
  Option B - Direct Transformers:
    - Use HuggingFace transformers integration
    - Direct Python API calls
    - Best for: Development/testing
    
  Option C - Docker Container:
    - Pre-built Docker image with vLLM
    - Isolated environment
    - Best for: Cross-platform compatibility
```

## Phase 3: Microsoft BitNet Integration (Days 5-6)

### 3.1 BitNet 1.58b Overview

**Key innovations:**

- **1-bit quantization**: Weights are {-1, 0, +1} only
- **90% memory reduction**: 1.58 bits per weight
- **4-8x faster inference**: Matrix operations become additions
- **Energy efficient**: 71.4x less energy consumption
- **Performance parity**: Matches FP16 models at same size

### 3.2 BitNet vs gpt-oss:20b Comparison

| Metric | BitNet 1.58b (~3B) | gpt-oss:20b | Analysis |

|--------|-------------------|-------------|-----------|

| **Model Size** | ~0.5GB | ~40GB | BitNet 80x smaller |

| **Inference Speed** | Sub-second | 2-4 seconds | BitNet 4x faster |

| **Memory Usage** | ~1GB RAM | ~40GB RAM | BitNet feasible on edge |

| **Accuracy** | Good for classification | Superior for complex reasoning | Task-dependent |

| **Use Case Fit** | Categorization, simple analysis | Deep insights, complex reasoning | Both needed |

### 3.3 Hybrid Approach

```yaml
Dual-Model Architecture:
  BitNet 1.58b:
    - Primary: Activity categorization
    - Quick classifications (learning/working/viewing)
    - Real-time feedback (<500ms)
    - Edge deployment possible
    
  gpt-oss:20b:
    - Secondary: Deep analysis
    - Complex reasoning tasks
    - Periodic batch processing
    - Detailed insights generation
```

### 3.4 Implementation

```python
# backend/processor/engines/bitnet_engine.py
class BitNetEngine:
    """
    Microsoft BitNet 1.58b for ultra-fast categorization
    - 1-bit quantized inference
    - Sub-second response times
    - Minimal resource usage
    """
    
    def categorize_activity(self, text: str) -> Dict:
        # Quick categorization using BitNet
        # Returns: category, confidence, processing_time
        pass
        
# backend/processor/engines/hybrid_processor.py
class HybridProcessor:
    """
    Combines BitNet for speed + gpt-oss for depth
    """
    def process(self, ocr_output):
        # Step 1: Quick categorization with BitNet
        category = self.bitnet.categorize(ocr_output)
        
        # Step 2: Detailed analysis with gpt-oss (if needed)
        if category.requires_deep_analysis:
            insights = self.gpt_oss.analyze(ocr_output)
```

## Phase 4: Performance Benchmarking (Day 7)

### 4.1 OCR Comparison Framework

```python
# backend/tests/ocr_benchmark.py
benchmarks = {
    "dots_ocr": {
        "text_accuracy": None,
        "table_extraction": None,
        "formula_recognition": None,
        "processing_time": None,
        "memory_usage": None
    },
    "easyocr": {
        "text_accuracy": None,
        "processing_time": None,
        "memory_usage": None
    }
}
```

### 4.2 LLM Comparison Framework

```python
# backend/tests/llm_benchmark.py
benchmarks = {
    "bitnet_1.58b": {
        "categorization_accuracy": None,
        "inference_time": None,
        "memory_usage": None,
        "energy_consumption": None
    },
    "gpt_oss_20b": {
        "categorization_accuracy": None,
        "insight_quality": None,
        "inference_time": None,
        "memory_usage": None
    }
}
```

## Phase 5: Migration & Testing (Days 8-9)

### 5.1 Migration Strategy

1. **Parallel deployment**: Keep EasyOCR as fallback
2. **A/B testing**: Route 20% traffic to dots.ocr initially
3. **Gradual rollout**: Increase to 100% over 2 weeks
4. **Monitoring**: Track accuracy, performance, user feedback

### 5.2 Integration Points

**Update files:**

- `backend/main/ipc_server.py` - integrate new OCR engine
- `backend/ocr/main/engine.py` - add dots.ocr support
- `backend/processor/main/engine.py` - add BitNet processor
- `backend/config.yaml` - new model configurations

## Implementation Timeline

| Phase | Duration | Deliverables |

|-------|----------|--------------|

| **Phase 1** | 1 day | PaddleOCR removed, codebase cleaned |

| **Phase 2** | 3 days | dots.ocr integrated, comparison complete |

| **Phase 3** | 2 days | BitNet integrated, hybrid processing |

| **Phase 4** | 1 day | Comprehensive benchmarks |

| **Phase 5** | 2 days | Production deployment, monitoring |

## Expected Outcomes

### Performance Improvements

- **OCR Quality**: 20-30% accuracy improvement with dots.ocr
- **Rich Content**: Tables, formulas, layout preservation
- **Categorization Speed**: 4x faster with BitNet
- **Resource Usage**: 80% reduction with BitNet for simple tasks
- **User Experience**: Sub-second feedback for common operations

### Architecture Benefits

- **Simplified pipeline**: Single model for OCR + layout
- **Flexibility**: Dual-model approach for speed vs depth
- **Scalability**: Edge deployment possible with BitNet
- **Future-proof**: State-of-the-art models

## Risk Mitigation

| Risk | Mitigation |

|------|------------|

| dots.ocr resource requirements | Use cloud deployment or GPU instance |

| BitNet accuracy concerns | Hybrid approach with gpt-oss fallback |

| Migration disruption | Parallel deployment with gradual rollout |

| Integration complexity | Comprehensive testing suite |

## Success Criteria

1. **dots.ocr integration**: Successfully extract text, tables, and formulas
2. **BitNet deployment**: <500ms categorization response time
3. **System stability**: No degradation in user experience
4. **Performance metrics**: Meet or exceed current benchmarks
5. **Clean architecture**: All PaddleOCR dependencies removed

## Next Steps

1. Review and approve this plan
2. Set up dots.ocr development environment
3. Begin Phase 1 PaddleOCR cleanup
4. Prepare benchmark datasets for comparison
5. Schedule gradual rollout timeline

### To-dos

- [ ] Remove all PaddleOCR dependencies, Docker configs, and test files
- [ ] Clone dots.ocr repo, download model weights, set up vLLM server
- [ ] Create DotsOCREngine class in backend/ocr/engines/ with full integration
- [ ] Compare dots.ocr vs EasyOCR on accuracy, speed, and capabilities
- [ ] Download and integrate Microsoft BitNet 1.58b model
- [ ] Create BitNetEngine for fast categorization in backend/processor/
- [ ] Implement HybridProcessor combining BitNet + gpt-oss:20b
- [ ] Compare BitNet vs gpt-oss:20b on speed, accuracy, and resource usage
- [ ] Update backend/config.yaml with new model configurations
- [ ] Run comprehensive tests on new OCR + LLM pipeline
- [ ] Update all documentation to reflect new architecture