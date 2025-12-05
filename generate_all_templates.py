"""
Generate code templates for all patterns and frameworks.
"""
import json
from pathlib import Path
from build.src.pattern_templates import PatternTemplate, TemplateGenerator

def generate_all_templates():
    """Generate code for all patterns across all frameworks."""

    template_dir = Path("templates/extracted")
    output_dir = Path("templates/generated")
    output_dir.mkdir(parents=True, exist_ok=True)

    frameworks = ["langchain", "langgraph", "pydantic_ai", "crewai"]
    generator = TemplateGenerator()

    # Load all pattern templates
    templates = []
    for template_file in sorted(template_dir.glob("*-template.json")):
        with open(template_file, encoding='utf-8') as f:
            data = json.load(f)
            pattern = PatternTemplate(**data)
            templates.append(pattern)

    print(f"Found {len(templates)} pattern templates")
    print(f"Generating code for {len(frameworks)} frameworks")
    print(f"Total files to generate: {len(templates) * len(frameworks)}\n")

    generated_count = 0

    for pattern in templates:
        print(f"Generating code for: {pattern.id} - {pattern.name}")

        for framework in frameworks:
            context = {"project_name": "MyProject"}

            # Generate code
            if framework == "langchain":
                code = generator.generate_langchain_code(pattern, context)
            elif framework == "langgraph":
                code = generator.generate_langgraph_code(pattern, context)
            elif framework == "pydantic_ai":
                code = generator.generate_pydantic_ai_code(pattern, context)
            elif framework == "crewai":
                code = generator.generate_crewai_code(pattern, context)

            # Save code
            output_file = output_dir / f"{pattern.id}-{framework}.py"
            output_file.write_text(code, encoding='utf-8')
            generated_count += 1

            print(f"  + {framework}: {output_file.name} ({len(code.split(chr(10)))} lines)")

    print(f"\n[SUCCESS] Generated {generated_count} code templates")
    print(f"Output directory: {output_dir.absolute()}")

if __name__ == "__main__":
    generate_all_templates()
