import sys
from functools import lru_cache
from pathlib import Path

# Ensure project root is in path for absolute imports like 'api.xxx' or 'modules.xxx'
project_root = str(Path(__file__).parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

@lru_cache(maxsize=1)
def get_pipeline():
    try:
        from modules.tryon_pipeline_v3 import TryOnPipelineV3
        print('  Loading TryOnPipelineV3 (this runs only once)...')
        return TryOnPipelineV3()
    except Exception as e:
        print(f"Warning: Failed to load True Pipeline: {e}")
        class MockPipeline:
            def run(self, *args, **kwargs):
                return {"success": False, "error": f"Model failed to load: {e}"}
        return MockPipeline()

@lru_cache(maxsize=1)
def get_analyzer():
    try:
        from modules.suitability_analyzer import SuitabilityAnalyzer
        return SuitabilityAnalyzer()
    except Exception as e:
        print(f"Warning: Failed to load SuitabilityAnalyzer: {e}")
        class MockAnalyzer:
            def analyze(self, *args, **kwargs):
                return {"verdict": "ERROR", "error": f"{e}"}
        return MockAnalyzer()

def pipeline_dependency():
    return get_pipeline()

def analyzer_dependency():
    return get_analyzer()
