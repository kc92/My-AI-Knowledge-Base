# Core Prompting Principles

## The 7 Fundamental Rules

Master these principles and you'll get better results than 90% of AI users.

---

## Principle 1: Be Specific, Not Vague

The more specific you are, the better the response.

### The Specificity Spectrum

```
Vague                                              Specific
|--------------------------------------------------|
"Help"   "Help with writing"   "Help write email"   "Help write a polite
                                                     email declining a
                                                     meeting request due
                                                     to schedule conflict"
```

### Examples

| Vague | Specific |
|-------|----------|
| "Tell me about marketing" | "Explain the top 3 social media marketing strategies for a small bakery with a $200/month budget" |
| "Write a story" | "Write a 500-word mystery story set in a library, with a twist ending, aimed at middle school readers" |
| "Fix my code" | "This Python function should return the sum of even numbers, but it's returning the wrong value. Here's the code: [code]. What's wrong?" |

### Why It Works
AI can only work with what you give it. Specific details eliminate guesswork and give the AI clear direction.

---

## Principle 2: Provide Context

Context is the background information that shapes the response. Always ask yourself: "What does the AI need to know to help me well?"

### Types of Context

**Who you are**:
- "I'm a high school teacher..."
- "As a first-time homebuyer..."
- "I run a small online business..."

**Your situation**:
- "I have a job interview tomorrow..."
- "My team just launched a new product..."
- "I'm learning Spanish at a beginner level..."

**What you've already tried**:
- "I've tried restarting the computer..."
- "I've already read the basic tutorials..."
- "My doctor suggested diet changes, but..."

**Your constraints**:
- "I have a tight deadline..."
- "Budget is limited to $500..."
- "I can only use free tools..."

### Example: Context Transforms Everything

**Without context**:
```
How do I learn Python?
```
*Gets generic "start with variables, then loops" advice*

**With context**:
```
I want to learn Python. I'm a data analyst who currently uses Excel
extensively. I have about 5 hours per week to dedicate to learning.
My immediate goal is to automate the weekly reports I currently
build manually in Excel. I learn best through hands-on projects
rather than theory.

How should I approach learning Python?
```
*Gets a tailored learning path focused on pandas, automation, and practical Excel-replacement projects*

---

## Principle 3: Define the Output Format

Tell the AI exactly how you want the answer structured.

### Format Options

**Lists**:
- "Give me a bulleted list of..."
- "Number your recommendations 1-10"
- "Provide a step-by-step guide"

**Tables**:
- "Present this as a comparison table"
- "Create a pros/cons table"
- "Format as: | Column1 | Column2 | Column3 |"

**Length**:
- "In one sentence..."
- "In 2-3 paragraphs..."
- "Keep it under 100 words"
- "Give me a detailed explanation (500+ words)"

**Structure**:
- "Use headers and subheaders"
- "Start with a summary, then details"
- "Include an executive summary at the top"

### Example

```
Compare iPhone and Android phones.
Format your response as:
1. A one-sentence summary of the main difference
2. A table with 5 comparison points
3. A final recommendation based on user type
```

---

## Principle 4: Give Examples

When you want a specific style, format, or approach, show don't just tell.

### The "Like This" Technique

```
Write product descriptions for my candles.

Here's an example of the style I want:
"Moonlit Garden: Close your eyes and wander through a midnight garden.
Notes of jasmine and fresh grass mingle with soft vanilla, creating
a scent that's both grounding and dreamlike. Perfect for evening
meditation or a relaxing bath."

Now write similar descriptions for:
1. A coffee-scented candle
2. A ocean breeze candle
3. A cinnamon apple candle
```

### When to Use Examples
- You want a specific tone or voice
- The format is unusual or complex
- You've tried without examples and results weren't right
- The style is easier to show than describe

---

## Principle 5: Assign a Role or Perspective

Telling the AI to "act as" someone changes how it responds.

### Common Roles

```
"Act as a patient teacher explaining to a confused student..."
"You are an experienced hiring manager reviewing resumes..."
"Respond as a supportive friend who gives honest advice..."
"You're a detail-oriented editor looking for errors..."
"Act as a devil's advocate and challenge this idea..."
```

### Why Roles Work

Different roles bring different:
- Knowledge emphasis
- Communication styles
- Priorities and concerns
- Levels of detail

### Example: Same Question, Different Roles

**Question**: "Should I start a business?"

**Role: Supportive Friend**
```
Act as a supportive friend. Should I start a business?
```
*Emphasizes encouragement, emotional support, believing in you*

**Role: Skeptical Investor**
```
Act as a skeptical investor evaluating a pitch. Should I start a business?
```
*Emphasizes risks, market analysis, financial projections, hard questions*

**Role: Experienced Entrepreneur**
```
Act as an entrepreneur who has built and sold two businesses. Should I start a business?
```
*Emphasizes practical lessons, common mistakes, realistic expectations*

---

## Principle 6: Break Complex Tasks into Steps

Don't ask the AI to do everything at once. Complex tasks get better results when broken down.

### The Wrong Way

```
Write me a complete business plan for a food truck.
```
*Gets a superficial overview of everything*

### The Right Way

```
I'm creating a business plan for a gourmet taco food truck.
Let's work through this section by section.

First, help me with the Executive Summary. I need:
- Business concept (gourmet tacos with locally-sourced ingredients)
- Target market (downtown lunch crowd, ages 25-45)
- Startup costs (around $80,000)
- Projected first-year revenue

Write a compelling 200-word executive summary.
```

Then follow up with:
```
Great. Now let's work on the Market Analysis section...
```

### Why This Works
- Each step gets full attention
- You can course-correct along the way
- Quality is higher for each section
- You stay in control of the direction

---

## Principle 7: Iterate and Refine

Your first prompt rarely gives perfect results. That's normal. The magic is in the follow-up.

### Refinement Phrases

**To adjust tone**:
- "Make it more formal/casual"
- "This sounds too salesy, make it more authentic"
- "Add more warmth and personality"

**To adjust length**:
- "Condense this to half the length"
- "Expand on point #3"
- "Give me the TL;DR version"

**To adjust content**:
- "Add more specific examples"
- "Remove the technical jargon"
- "Focus more on the benefits, less on features"

**To adjust format**:
- "Convert this to bullet points"
- "Reorganize with the conclusion first"
- "Add headers to break this up"

**To get alternatives**:
- "Give me 3 different versions"
- "What's another way to approach this?"
- "Now try a completely different angle"

### Example Iteration

**Prompt 1**: "Write a LinkedIn post about our new product launch"

**Response**: [Too long and corporate-sounding]

**Prompt 2**: "This is too formal. Make it sound like a real person excited about something, not a press release. Keep it under 150 words."

**Response**: [Better but missing key details]

**Prompt 3**: "Good tone! Now add that the product saves users 5 hours per week and include a soft call-to-action."

**Response**: [Perfect]

---

## Putting It All Together

Here's a prompt that uses all 7 principles:

```
[ROLE] Act as an experienced career coach who specializes in tech industry transitions.

[CONTEXT] I'm a 35-year-old marketing manager with 10 years of experience
in traditional advertising. I want to transition into product marketing
at a tech company. I have strong communication skills but limited technical
knowledge. I can dedicate 10 hours/week to upskilling over the next 6 months.

[SPECIFIC TASK] Create a 6-month learning and transition plan for me.

[OUTPUT FORMAT] Structure it as:
1. Month-by-month breakdown
2. For each month: skills to learn, resources to use, actions to take
3. Include both free and paid resources (note which is which)
4. End with a section on how to position my experience in applications

[CONSTRAINT] Focus on practical, actionable steps rather than general advice.
```

This prompt is clear, contextual, specific about format, assigns a role, and sets up for iteration.

---

## Quick Reference: The 7 Principles

| Principle | Key Question |
|-----------|--------------|
| Be Specific | What exactly do I want? |
| Provide Context | What background does AI need? |
| Define Format | How should the answer look? |
| Give Examples | Can I show what I want? |
| Assign Roles | What perspective is most helpful? |
| Break Down Tasks | Can I split this into steps? |
| Iterate | How can I refine this response? |

---

**Key Takeaway**: These principles aren't rules to memorize - they're tools to use. Start with one or two, then add more as you get comfortable. Even applying just "be specific" and "provide context" will dramatically improve your results.
