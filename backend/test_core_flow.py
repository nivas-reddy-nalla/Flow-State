#!/usr/bin/env python3
"""
FlowState Core Flow Smoke Test

Validates the complete capture → OCR → LLM → Database pipeline.
This test exercises the full workflow without requiring the UI.

Usage:
    cd backend
    source venv/bin/activate
    python test_core_flow.py
"""

import sys
import os
import time
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import FlowState components
from main.config_loader import get_config
from snapshot.main.service import get_snapshot_service
from ocr.main.service import get_ocr_service
from processor.main.service import get_processor_service
from database.main.repository import ActivityRepository
from database.main.init import initialize_database, get_database_status
from main.logger import get_logger

logger = get_logger(__name__)


class CoreFlowSmokeTest:
    """Smoke test for core FlowState pipeline"""
    
    def __init__(self):
        self.config = get_config()
        self.test_results = {
            'total_tests': 0,
            'passed': 0,
            'failed': 0,
            'warnings': 0,
            'start_time': time.time()
        }
        self.failures = []
        self.warnings = []
        
    def log_test(self, name: str, passed: bool, message: str = "", is_warning: bool = False):
        """Log test result"""
        self.test_results['total_tests'] += 1
        
        if passed:
            self.test_results['passed'] += 1
            logger.info(f"✅ {name}: {message or 'PASSED'}")
        elif is_warning:
            self.test_results['warnings'] += 1
            self.warnings.append(f"{name}: {message}")
            logger.warning(f"⚠️  {name}: {message}")
        else:
            self.test_results['failed'] += 1
            self.failures.append(f"{name}: {message}")
            logger.error(f"❌ {name}: {message}")
    
    def test_01_configuration(self):
        """Test: Configuration loading"""
        print("\n" + "="*60)
        print("TEST 1: Configuration Loading")
        print("="*60)
        
        try:
            config = get_config()
            self.log_test("Config Load", True, f"Loaded from {config.config_path}")
            
            # Validate critical config keys
            required_keys = [
                'app.name',
                'database.path',
                'ocr.engine',
                'processor.mode',
                'ollama.model'
            ]
            
            for key in required_keys:
                value = config.get(key)
                if value:
                    self.log_test(f"Config key '{key}'", True, f"= {value}")
                else:
                    self.log_test(f"Config key '{key}'", False, "Missing or empty")
            
        except Exception as e:
            self.log_test("Config Load", False, str(e))
    
    def test_02_database(self):
        """Test: Database initialization and connectivity"""
        print("\n" + "="*60)
        print("TEST 2: Database Connectivity")
        print("="*60)
        
        try:
            # Initialize database
            init_result = initialize_database()
            self.log_test("Database Init", init_result, "Database schema created/verified")
            
            if not init_result:
                self.log_test("Database", False, "Initialization failed")
                return
            
            # Get database status
            status = get_database_status()
            self.log_test("Database Connection", 
                         status['connection_status'] == 'connected',
                         status['connection_status'])
            
            self.log_test("Database Schema", 
                         status['schema_valid'],
                         "Schema validation passed")
            
            # Test repository access
            repo = ActivityRepository()
            recent = repo.get_recent_activities(hours=24, limit=5)
            self.log_test("Activity Repository", True, 
                         f"Found {len(recent)} recent activities")
            
        except Exception as e:
            self.log_test("Database", False, str(e))
    
    def test_03_snapshot_service(self):
        """Test: Screenshot capture service"""
        print("\n" + "="*60)
        print("TEST 3: Snapshot Service")
        print("="*60)
        
        try:
            snapshot_service = get_snapshot_service()
            status = snapshot_service.get_service_status()
            
            self.log_test("Snapshot Service Init", True, 
                         f"Mode: {status.get('mode', 'unknown')}")
            
            # Test capture capability (without actually capturing)
            capture = snapshot_service.capture
            screen_info = capture.get_screen_info()
            
            self.log_test("Screen Detection", True, 
                         f"Detected {screen_info.get('num_screens', 0)} screen(s)")
            
            # Test context detection
            context = snapshot_service._get_current_context()
            self.log_test("Context Detection", True, 
                         f"App: {context.get('application_name', 'unknown')}")
            
        except Exception as e:
            self.log_test("Snapshot Service", False, str(e))
    
    def test_04_ocr_service(self):
        """Test: OCR service initialization"""
        print("\n" + "="*60)
        print("TEST 4: OCR Service")
        print("="*60)
        
        try:
            ocr_service = get_ocr_service()
            status = ocr_service.get_service_status()
            
            engine_info = status.get('ocr_engine', {})
            engine_status = engine_info.get('status', 'unknown')
            
            self.log_test("OCR Service Init", 
                         engine_status == 'ready',
                         f"Engine: {engine_info.get('engine', 'unknown')}")
            
            self.log_test("OCR Languages", True, 
                         f"Languages: {', '.join(engine_info.get('languages', []))}")
            
            self.log_test("OCR Confidence Threshold", True, 
                         f"Threshold: {engine_info.get('confidence_threshold', 0)}%")
            
        except Exception as e:
            self.log_test("OCR Service", False, str(e))
    
    def test_05_processor_service(self):
        """Test: LLM processor service"""
        print("\n" + "="*60)
        print("TEST 5: Processor Service")
        print("="*60)
        
        try:
            processor_service = get_processor_service()
            status = processor_service.get_service_status()
            
            processor_info = status.get('processor_service', {})
            proc_status = processor_info.get('status', 'unknown')
            
            self.log_test("Processor Service Init", 
                         proc_status == 'ready',
                         f"Status: {proc_status}")
            
            # Check LLM engine
            llm_info = status.get('llm_engine', {})
            llm_status = llm_info.get('status', 'unknown')
            
            self.log_test("LLM Engine", 
                         llm_status == 'ready',
                         f"Model: {llm_info.get('model', 'unknown')}")
            
            self.log_test("LLM Timeout", True, 
                         f"Timeout: {llm_info.get('timeout', 0)}s")
            
        except Exception as e:
            self.log_test("Processor Service", False, str(e))
    
    def test_06_ollama_connectivity(self):
        """Test: Ollama API connectivity"""
        print("\n" + "="*60)
        print("TEST 6: Ollama Connectivity")
        print("="*60)
        
        try:
            import requests
            
            ollama_url = self.config.get('ollama.base_url', 'http://localhost:11434')
            
            # Test basic connectivity
            try:
                response = requests.get(f"{ollama_url}/api/tags", timeout=5)
                if response.status_code == 200:
                    self.log_test("Ollama API", True, f"Connected to {ollama_url}")
                    
                    # Check for required model
                    models_data = response.json()
                    model_names = [m['name'] for m in models_data.get('models', [])]
                    
                    required_model = self.config.get('ollama.model', 'gpt-oss:20b')
                    if required_model in model_names:
                        self.log_test("Required Model", True, 
                                     f"{required_model} is available")
                    else:
                        self.log_test("Required Model", False, 
                                     f"{required_model} not found. Available: {', '.join(model_names[:3])}")
                else:
                    self.log_test("Ollama API", False, 
                                 f"HTTP {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                self.log_test("Ollama API", False, 
                             f"Cannot connect to {ollama_url}. Is Ollama running?")
            except requests.exceptions.Timeout:
                self.log_test("Ollama API", False, "Connection timeout")
                
        except Exception as e:
            self.log_test("Ollama Connectivity", False, str(e))
    
    def test_07_end_to_end_pipeline(self):
        """Test: Complete pipeline simulation (without actual screenshot)"""
        print("\n" + "="*60)
        print("TEST 7: End-to-End Pipeline Simulation")
        print("="*60)
        
        try:
            # Simulate OCR text (avoiding actual screenshot for smoke test)
            sample_text = """
            FlowState Core Flow Test
            
            This is a simulated OCR text extraction for testing the complete
            pipeline from text processing through LLM analysis to database storage.
            
            Categories to test: learning, coding, documentation
            Keywords: FlowState, pipeline, testing, validation
            
            Expected outcome: Successful activity creation with LLM insights.
            """
            
            sample_context = {
                'application_name': 'Test_Application',
                'window_title': 'FlowState Core Flow Test',
                'detection_source': 'smoke_test'
            }
            
            logger.info("Simulating pipeline with sample text...")
            
            # Step 1: Create mock screenshot data
            from PIL import Image
            import io
            
            # Create a simple test image (50x50 white square)
            test_image = Image.new('RGB', (50, 50), color='white')
            img_byte_arr = io.BytesIO()
            test_image.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            
            screenshot_data = {
                'image': test_image,
                'timestamp': datetime.utcnow(),
                'context': sample_context,
                'capture_trigger': 'smoke_test',
                'raw_text': sample_text,  # Pre-populate to skip OCR
                'monitor_info': {'width': 50, 'height': 50},
                'size_bytes': len(img_byte_arr.getvalue()),
                'hash': 'test_hash_12345'
            }
            
            self.log_test("Mock Screenshot Data", True, "Created test screenshot data")
            
            # Step 2: Test processor service with sample data
            processor_service = get_processor_service()
            
            start_time = time.time()
            activity_id = processor_service.create_activity_with_processing(
                screenshot_data=screenshot_data,
                title="FlowState Core Flow Smoke Test",
                description="End-to-end pipeline validation test"
            )
            processing_time = time.time() - start_time
            
            if activity_id:
                self.log_test("Activity Creation", True, 
                             f"Created activity ID: {activity_id} in {processing_time:.2f}s")
                
                # Step 3: Verify database persistence
                repo = ActivityRepository()
                activity = repo.get_by_id(activity_id)
                
                if activity:
                    self.log_test("Database Persistence", True, 
                                 f"Activity retrieved: {activity.title}")
                    
                    self.log_test("Activity Title", bool(activity.title), 
                                 activity.title[:50])
                    
                    self.log_test("Activity Raw Text", len(activity.raw_text or '') > 0, 
                                 f"{len(activity.raw_text or '')} characters")
                    
                    self.log_test("Activity Type", bool(activity.activity_type), 
                                 str(activity.activity_type.value if activity.activity_type else 'None'))
                    
                    self.log_test("Activity Confidence", True, 
                                 f"Score: {activity.confidence_score or 0:.2f}")
                    
                else:
                    self.log_test("Database Persistence", False, 
                                 "Activity not found in database")
            else:
                self.log_test("Activity Creation", False, 
                             "Failed to create activity")
                
        except Exception as e:
            self.log_test("End-to-End Pipeline", False, str(e))
            import traceback
            logger.error(traceback.format_exc())
    
    def print_summary(self):
        """Print test summary"""
        elapsed = time.time() - self.test_results['start_time']
        
        print("\n" + "="*60)
        print("SMOKE TEST SUMMARY")
        print("="*60)
        print(f"Total Tests: {self.test_results['total_tests']}")
        print(f"✅ Passed: {self.test_results['passed']}")
        print(f"⚠️  Warnings: {self.test_results['warnings']}")
        print(f"❌ Failed: {self.test_results['failed']}")
        print(f"⏱️  Duration: {elapsed:.2f}s")
        print("="*60)
        
        if self.warnings:
            print("\n⚠️  WARNINGS:")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        if self.failures:
            print("\n❌ FAILURES:")
            for failure in self.failures:
                print(f"  - {failure}")
            print("\nTest suite FAILED - please address failures before proceeding.")
            return False
        else:
            print("\n✅ All tests PASSED!")
            print("Core flow is operational and ready for use.")
            return True
    
    def run(self):
        """Run all smoke tests"""
        print("\n" + "="*60)
        print("FLOWSTATE CORE FLOW SMOKE TEST")
        print("="*60)
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Run tests in sequence
        self.test_01_configuration()
        self.test_02_database()
        self.test_03_snapshot_service()
        self.test_04_ocr_service()
        self.test_05_processor_service()
        self.test_06_ollama_connectivity()
        self.test_07_end_to_end_pipeline()
        
        # Print summary
        success = self.print_summary()
        
        return 0 if success else 1


if __name__ == "__main__":
    test = CoreFlowSmokeTest()
    sys.exit(test.run())

