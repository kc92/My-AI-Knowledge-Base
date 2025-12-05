"""
Unit tests for TemplateGenerator.
"""
import pytest
from build.src.pattern_templates import PatternTemplate, TemplateGenerator


class TestTemplateGenerator:
    """Test TemplateGenerator."""

    def setup_method(self):
        self.generator = TemplateGenerator()

        # Create a test pattern
        self.test_pattern = PatternTemplate(
            id="test-pattern",
            name="Test Pattern",
            pattern_type="workflow",
            category="patterns",
            description="A test pattern for unit testing",
            when_to_use=["Testing", "Validation"],
            complexity="low",
            portability="universal",
            implementation_guide="1. Install dependencies\n2. Create chain\n3. Test",
            code_template="",
            dependencies=["langchain"],
            related_patterns=[]
        )

        self.context = {"project_name": "TestProject"}

    def test_generate_langchain_code(self):
        """Test LangChain code generation."""
        code = self.generator.generate_langchain_code(self.test_pattern, self.context)

        assert isinstance(code, str)
        assert len(code) > 0
        assert "langchain" in code.lower()
        assert "Test Pattern" in code

    def test_generate_langgraph_code(self):
        """Test LangGraph code generation."""
        code = self.generator.generate_langgraph_code(self.test_pattern, self.context)

        assert isinstance(code, str)
        assert len(code) > 0
        assert "langgraph" in code.lower() or "StateGraph" in code
        assert "Test Pattern" in code

    def test_generate_pydantic_ai_code(self):
        """Test Pydantic AI code generation."""
        code = self.generator.generate_pydantic_ai_code(self.test_pattern, self.context)

        assert isinstance(code, str)
        assert len(code) > 0
        assert "pydantic" in code.lower() or "Agent" in code
        assert "Test Pattern" in code

    def test_generate_crewai_code(self):
        """Test CrewAI code generation."""
        code = self.generator.generate_crewai_code(self.test_pattern, self.context)

        assert isinstance(code, str)
        assert len(code) > 0
        assert "crewai" in code.lower() or "Crew" in code or "Agent" in code
        assert "Test Pattern" in code

    def test_code_has_imports(self):
        """Test that generated code has proper imports."""
        code = self.generator.generate_langchain_code(self.test_pattern, self.context)

        # Should have import statements
        assert "import" in code or "from" in code

    def test_code_has_class_or_function(self):
        """Test that generated code has classes or functions."""
        code = self.generator.generate_langchain_code(self.test_pattern, self.context)

        # Should have either a class or function definition
        assert "class " in code or "def " in code

    def test_code_is_syntactically_valid_python(self):
        """Test that generated code is valid Python syntax."""
        code = self.generator.generate_langchain_code(self.test_pattern, self.context)

        # Try to compile it (will raise SyntaxError if invalid)
        try:
            compile(code, "<string>", "exec")
            is_valid = True
        except SyntaxError:
            is_valid = False

        assert is_valid, "Generated code has syntax errors"

    def test_all_frameworks_generate_valid_python(self):
        """Test that all frameworks generate syntactically valid Python."""
        generators = [
            ("langchain", self.generator.generate_langchain_code),
            ("langgraph", self.generator.generate_langgraph_code),
            ("pydantic_ai", self.generator.generate_pydantic_ai_code),
            ("crewai", self.generator.generate_crewai_code),
        ]

        for framework_name, generator_func in generators:
            code = generator_func(self.test_pattern, self.context)

            try:
                compile(code, "<string>", "exec")
                is_valid = True
            except SyntaxError as e:
                is_valid = False
                print(f"{framework_name} code has syntax error: {e}")

            assert is_valid, f"{framework_name} generated invalid Python"

    def test_context_variables_used(self):
        """Test that context variables are used in generated code."""
        context_with_vars = {
            "project_name": "MyAwesomeProject",
            "author": "Test Author"
        }

        code = self.generator.generate_langchain_code(self.test_pattern, context_with_vars)

        # Project name should appear in code (at least in comments/docstrings)
        assert "MyAwesomeProject" in code or "project" in code.lower()

    def test_dependencies_mentioned(self):
        """Test that dependencies are mentioned in generated code."""
        pattern_with_deps = PatternTemplate(
            id="test-with-deps",
            name="Pattern With Dependencies",
            pattern_type="integration",
            category="patterns",
            description="Pattern with specific dependencies",
            when_to_use=["When deps needed"],
            complexity="medium",
            portability="conditional",
            implementation_guide="Install deps and use them",
            code_template="",
            dependencies=["openai", "faiss-cpu"],
            related_patterns=[]
        )

        code = self.generator.generate_langchain_code(pattern_with_deps, self.context)

        # Dependencies should be mentioned (imports, comments, or docstrings)
        code_lower = code.lower()
        assert "openai" in code_lower or "faiss" in code_lower

    def test_complex_pattern_code(self):
        """Test code generation for complex patterns."""
        complex_pattern = PatternTemplate(
            id="complex-pattern",
            name="Complex Multi-Step Pattern",
            pattern_type="workflow",
            category="patterns",
            description="A complex pattern with multiple components",
            when_to_use=["Complex workflows", "Multi-agent systems"],
            complexity="high",
            portability="conditional",
            implementation_guide="1. Setup multiple agents\n2. Configure routing\n3. Implement error handling",
            code_template="",
            dependencies=["langchain", "langraph", "openai"],
            related_patterns=["routing", "multi-agent"]
        )

        code = self.generator.generate_langchain_code(complex_pattern, self.context)

        # Should be longer and more detailed
        assert len(code) > 500  # Complex patterns should generate more code
        assert "class" in code or "def" in code  # Should have structure

    def test_generated_code_has_docstrings(self):
        """Test that generated code includes documentation."""
        code = self.generator.generate_langchain_code(self.test_pattern, self.context)

        # Should have docstrings (triple quotes)
        assert '"""' in code or "'''" in code

    def test_implementation_guide_in_output(self):
        """Test that implementation guide is included in generated code."""
        code = self.generator.generate_langchain_code(self.test_pattern, self.context)

        # Implementation guide or pattern description should appear
        assert "Test Pattern" in code
        assert "test pattern" in code.lower() or "implementation" in code.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
