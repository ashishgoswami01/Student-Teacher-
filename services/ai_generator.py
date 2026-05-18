import os
from google import genai
from google.genai import types

def generate_student_copy(text: str) -> str:
    """Uses Gemini API to generate the student copy from extracted PDF text."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    
    if not api_key or api_key == "your_api_key_here":
        return """
        <div class="document-preview">
            <h1>Mocked Student Copy (Demo Mode)</h1>
            <p style="color: #e74c3c; text-align: center;"><strong>Note: GEMINI_API_KEY is missing or invalid. Showing demo content.</strong></p>
            
            <pre class="mermaid">
            mindmap
              root((Demo Chapter))
                Theory
                  Concept 1
                  Concept 2
                Formulas
                  Formula A
                Solutions
                  Q1
            </pre>

            <div class="concept-box">
                <h3>Basics to Remember</h3>
                <p><strong>Base and Exponent:</strong> In $a^n$, $a$ is the base and $n$ is the exponent.</p>
            </div>
            
            <div class="formula-box">
                <strong>Formula:</strong> $a^m \\times a^n = a^{m+n}$
            </div>

            <h2>Figure It Out - Solutions</h2>
            <h3>Page 10</h3>
            <p><strong>Q1:</strong> Find the value of $2^3$.</p>
            <p><strong>Solution:</strong> $2^3 = 2 \\times 2 \\times 2 = 8$.</p>
        </div>
        """

    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""
        Act as a Master Senior Mathematics Teacher and Curriculum Designer. I will provide you with text extracted from a mathematics textbook chapter.
        
        Your task is to create a HIGHLY DETAILED, exhaustive, and 100% accurate "Smart Student Copy" that captures all nuances from the provided text. It must be structured perfectly for a PDF export and designed to make teaching effortless and student comprehension intuitive.
        
        Structure Requirements:
        1. **Mind Map Overview**: At the very beginning, create a comprehensive visual mind map summarizing the chapter's flow.
           - You MUST use Mermaid.js syntax for the mind map (use `mindmap` type).
           - Wrap the Mermaid code exactly in this HTML tag: `<pre class="mermaid">` and close it with `</pre>`. Do NOT use markdown code blocks inside it.
        2. **Teacher & Student Guide**: A brief introductory section offering specific pedagogical tips for the teacher on how to best explain the chapter, and advice for the student on what core concepts to focus on.
        3. **Comprehensive Theory & Concepts**: Extract and summarize EVERY key concept with high accuracy.
           - Use the exact HTML structure for each concept: `<div class="concept-box"><h3>Concept Title</h3><p>...</p></div>`.
           - Break down complex ideas into simple, digestible bullet points and explain the "why" behind the math.
        4. **Formulas & Rules**: Highlight all formulas, theorems, and mathematical rules. 
           - Use the exact HTML structure: `<div class="formula-box"><strong>Formula:</strong> ...</div>`.
        5. **Detailed Step-by-Step Solutions (Figure It Out)**: Provide comprehensive, step-by-step solutions to any exercise questions, examples, or "Figure it out" sections found in the text.
           - Group them clearly by page or section.
           - Explicitly write out the "way to answer" (the logical methodology and steps).
           - **Alternative Methods**: Whenever possible, provide an "Alternative way to solve" to build the student's deeper mathematical intuition and problem-solving flexibility.
        
        Output Requirements:
        - Return ONLY clean, valid, unstyled semantic HTML (<h1>, <h2>, <h3>, <p>, <ul>, <li>, <strong>, <em>, <div>, <pre>).
        - Do not include standard ```html markdown tags in your response. Just return the raw HTML string.
        - DO NOT add inline CSS styles, I will style it on the frontend.
        - Ensure mathematical formulas are written clearly (you can use standard text representation or standard MathJax $ notation).
        - Ensure the output is exhaustive. Do not skip content. Include all relevant details from the provided text to make this a true, complete guide.
        
        Textbook Content:
        {text[:50000]}  # Limit to 50000 chars to allow for massive, detailed context
        """

        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        html_content = response.text
        # Clean up if the model includes markdown blocks
        if html_content.startswith("```html"):
            html_content = html_content[7:]
        if html_content.endswith("```"):
            html_content = html_content[:-3]
            
        return html_content.strip()

    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        error_html = f"""
        <div class="document-preview">
            <div class="concept-box" style="border-color: #ef4444; background: #fef2f2;">
                <h3 style="color: #b91c1c; border-bottom-color: #ef4444;">API Error Detected</h3>
                <p><strong>Error Details:</strong> {str(e)}</p>
                <p>This usually happens if your API Key is invalid or rate-limited.</p>
            </div>
            
            <h1>Mocked Student Copy (Demo Mode)</h1>
            <p style="color: #e74c3c; text-align: center;"><strong>Showing demo content below so you can test the UI.</strong></p>
            
            <pre class="mermaid">
            mindmap
              root((Demo Chapter))
                Theory
                  Concept 1
                  Concept 2
                Formulas
                  Formula A
                Solutions
                  Q1
            </pre>

            <div class="concept-box">
                <h3>Basics to Remember</h3>
                <p><strong>Base and Exponent:</strong> In $a^n$, $a$ is the base and $n$ is the exponent.</p>
            </div>
            
            <div class="formula-box">
                <strong>Formula:</strong> $a^m \\times a^n = a^{m+n}$
            </div>

            <h2>Figure It Out - Solutions</h2>
            <h3>Page 10</h3>
            <p><strong>Q1:</strong> Find the value of $2^3$.</p>
            <p><strong>Solution:</strong> $2^3 = 2 \\times 2 \\times 2 = 8$.</p>
        </div>
        """
        return error_html
