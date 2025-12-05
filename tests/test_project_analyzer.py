"""
Unit tests for ProjectAnalyzer.
"""
import asyncio
import pytest
from pathlib import Path
from build.src.meta_tools.project_analyzer import (
    ProjectAnalyzer,
    PatternDetector,
    TechStackAnalyzer,
    ProjectStructureInfo,
    TechStackInfo,
)


class TestTechStackAnalyzer:
    """Test TechStackAnalyzer component."""

    def setup_method(self):
        self.analyzer = TechStackAnalyzer()

    def test_detect_python(self):
        """Test Python language detection."""
        code = "import os\ndef main():\n    pass"
        result = self.analyzer.analyze_code_sample("test.py", code)
        assert "python" in result.languages

    def test_detect_langchain(self):
        """Test LangChain framework detection."""
        code = "from langchain.chains import LLMChain"
        result = self.analyzer.analyze_code_sample("test.py", code)
        assert "langchain" in result.frameworks

    def test_detect_langgraph(self):
        """Test LangGraph framework detection."""
        code = "from langgraph.graph import StateGraph"
        result = self.analyzer.analyze_code_sample("test.py", code)
        assert "langgraph" in result.frameworks

    def test_detect_pydantic_ai(self):
        """Test Pydantic AI framework detection."""
        code = "from pydantic_ai import Agent"
        result = self.analyzer.analyze_code_sample("test.py", code)
        assert "pydantic_ai" in result.frameworks

    def test_detect_crewai(self):
        """Test CrewAI framework detection."""
        code = "from crewai import Crew, Agent"
        result = self.analyzer.analyze_code_sample("test.py", code)
        assert "crewai" in result.frameworks

    def test_infer_framework_langchain(self):
        """Test framework inference for LangChain."""
        tech_info = TechStackInfo(
            languages=["python"],
            frameworks=["langchain"],
            libraries=["openai"],
            detected_framework=None
        )
        framework = self.analyzer.infer_framework(tech_info)
        assert framework == "langchain"

    def test_infer_framework_langgraph(self):
        """Test framework inference for LangGraph."""
        tech_info = TechStackInfo(
            languages=["python"],
            frameworks=["langgraph"],
            libraries=["openai"],
            detected_framework=None
        )
        framework = self.analyzer.infer_framework(tech_info)
        assert framework == "langgraph"


class TestPatternDetector:
    """Test PatternDetector component."""

    def setup_method(self):
        self.detector = PatternDetector()

    @pytest.mark.asyncio
    async def test_detect_prompt_chaining(self):
        """Test prompt chaining pattern detection."""
        # Create temporary test files
        code_samples = [
            ("test.py", "from langchain.chains import SequentialChain\nchain = SequentialChain()")
        ]

        result = await self.detector.detect_patterns(code_samples, "chatbot")
        detected_ids = [p.pattern_id for p in result if p.detected]
        assert "22-prompt-chaining" in detected_ids

    @pytest.mark.asyncio
    async def test_detect_routing(self):
        """Test routing pattern detection."""
        code_samples = [
            ("test.py", "from langchain.chains.router import RouterChain\nrouter = RouterChain()")
        ]

        result = await self.detector.detect_patterns(code_samples, "agent")
        detected_ids = [p.pattern_id for p in result if p.detected]
        assert "23-routing" in detected_ids

    @pytest.mark.asyncio
    async def test_detect_rag(self):
        """Test RAG pattern detection."""
        code_samples = [
            ("test.py", "from langchain.vectorstores import FAISS\nfrom langchain.embeddings import OpenAIEmbeddings\nretriever = FAISS.from_documents()")
        ]

        result = await self.detector.detect_patterns(code_samples, "rag_system")
        detected_ids = [p.pattern_id for p in result if p.detected]
        assert "34-retrieval-rag" in detected_ids

    @pytest.mark.asyncio
    async def test_no_patterns_detected(self):
        """Test when no patterns match."""
        code_samples = [
            ("test.py", "print('hello world')")
        ]

        result = await self.detector.detect_patterns(code_samples, "simple_script")
        detected = [p for p in result if p.detected]
        assert len(detected) == 0


class TestProjectAnalyzer:
    """Test ProjectAnalyzer end-to-end."""

    def setup_method(self):
        self.analyzer = ProjectAnalyzer()
        self.test_project_path = Path("sample-external-project")

    @pytest.mark.asyncio
    async def test_analyze_sample_project(self):
        """Test analyzing the sample external project."""
        if not self.test_project_path.exists():
            pytest.skip("Sample project not found")

        report = await self.analyzer.analyze_project(self.test_project_path)

        # Check basic structure
        assert report.project_path == self.test_project_path
        assert report.project_type in ["chatbot", "agent", "rag_system", "pipeline", "assistant"]
        assert 0 <= report.overall_score <= 100

        # Check structure info
        assert report.structure.total_files > 0
        assert report.structure.python_files > 0

        # Check tech stack
        assert "python" in report.tech_stack.languages
        assert len(report.tech_stack.frameworks) > 0

        # Check patterns
        assert len(report.detected_patterns) > 0

    @pytest.mark.asyncio
    async def test_analyze_nonexistent_project(self):
        """Test analyzing a non-existent project."""
        fake_path = Path("nonexistent-project-xyz")

        with pytest.raises(Exception):
            await self.analyzer.analyze_project(fake_path)

    def test_structure_analysis(self):
        """Test project structure analysis."""
        if not self.test_project_path.exists():
            pytest.skip("Sample project not found")

        structure = self.analyzer._analyze_structure(self.test_project_path)

        assert isinstance(structure, ProjectStructureInfo)
        assert structure.total_files >= 0
        assert structure.python_files >= 0
        assert isinstance(structure.has_tests, bool)
        assert isinstance(structure.has_dockerfile, bool)

    @pytest.mark.asyncio
    async def test_calculate_score(self):
        """Test overall score calculation."""
        # Create mock report data
        from build.src.meta_tools.project_analyzer import ProjectAnalysisReport, PatternDetectionResult

        report = ProjectAnalysisReport(
            project_path=Path("test"),
            project_type="chatbot",
            structure=ProjectStructureInfo(
                total_files=10,
                python_files=5,
                has_tests=True,
                has_dockerfile=True,
                has_cicd=True,
                main_entry_points=["main.py"]
            ),
            tech_stack=TechStackInfo(
                languages=["python"],
                frameworks=["langchain"],
                libraries=["openai"],
                detected_framework="langchain"
            ),
            detected_patterns=[
                PatternDetectionResult(
                    pattern_id="22-prompt-chaining",
                    pattern_name="Prompt Chaining",
                    detected=True,
                    confidence=0.8,
                    evidence=["SequentialChain found"]
                )
            ],
            missing_patterns=[],
            recommendations=[],
            overall_score=0.0
        )

        score = self.analyzer._calculate_overall_score(report)
        assert 0 <= score <= 100
        assert score > 0  # Should have some score with tests, docker, patterns


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
