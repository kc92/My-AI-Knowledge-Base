# Advanced Prompting Techniques

## Level Up Your Prompting

Once you're comfortable with the basics, these advanced techniques will take your results from good to exceptional.

---

## Technique 1: Chain of Thought (CoT)

### What It Is
Asking the AI to think through a problem step-by-step before giving an answer.

### Why It Works
Just like humans, AI gives better answers when it "shows its work." Breaking down reasoning prevents jumps to wrong conclusions.

### How to Use It

**Basic trigger phrases**:
- "Think through this step by step"
- "Walk me through your reasoning"
- "Explain your thought process as you work through this"
- "Let's solve this one step at a time"

### Example

**Without Chain of Thought**:
```
A bat and ball cost $1.10 together. The bat costs $1.00 more than the ball.
How much does the ball cost?
```
*Often gets wrong answer: $0.10*

**With Chain of Thought**:
```
A bat and ball cost $1.10 together. The bat costs $1.00 more than the ball.
How much does the ball cost?

Think through this step by step, showing your work.
```
*Gets correct answer: $0.05, with explanation*

### When to Use
- Math problems
- Logic puzzles
- Complex analysis
- Decisions with multiple factors
- Debugging issues

---

## Technique 2: Few-Shot Learning

### What It Is
Giving the AI examples of what you want before asking it to generate.

### Why It Works
Examples are clearer than descriptions. Showing beats telling.

### How to Use It

Provide 2-4 examples that demonstrate the pattern you want:

```
Convert these formal sentences to casual text messages:

Formal: "I would be delighted to attend the meeting at your earliest convenience."
Casual: "yeah I can make it! when works for u?"

Formal: "Please accept my sincere apologies for the delayed response."
Casual: "sorry for the late reply! 😅"

Formal: "I am writing to inquire about the status of my application."
Casual: [AI completes this]
```

### Example: Custom Formatting

```
Format company info in this exact style:

Input: Apple makes phones and computers. Tim Cook is CEO. Based in Cupertino.
Output: **Apple** | CEO: Tim Cook | HQ: Cupertino | Products: phones, computers

Input: Tesla makes electric cars. Elon Musk is CEO. Based in Austin.
Output: **Tesla** | CEO: Elon Musk | HQ: Austin | Products: electric cars

Input: Netflix makes streaming content. Ted Sarandos is CEO. Based in Los Gatos.
Output: [AI follows the pattern]
```

### When to Use
- Specific formatting requirements
- Consistent tone or style
- Custom transformations
- When description alone isn't working

---

## Technique 3: Role Stacking

### What It Is
Assigning multiple complementary roles or perspectives to get richer responses.

### How to Use It

**Sequential roles**:
```
First, as a devil's advocate, give me the strongest arguments against
starting a food truck business.

Then, as an experienced food truck owner, tell me how you'd address
each of those concerns.

Finally, as a business advisor, help me decide whether to proceed.
```

**Simultaneous perspectives**:
```
Analyze this business proposal from three perspectives:
1. As a cautious accountant focused on financial viability
2. As an optimistic entrepreneur seeing opportunity
3. As a customer wondering if they'd actually use this

For each perspective, give 3 key observations.
```

### When to Use
- You want multiple viewpoints
- Exploring pros and cons
- Complex decisions
- When one perspective feels limiting

---

## Technique 4: Structured Output Control

### What It Is
Specifying exact output structures to get precisely formatted responses.

### Techniques

**JSON format**:
```
Analyze this product review and return your analysis as JSON:
{
  "sentiment": "positive/negative/mixed",
  "confidence": 0-100,
  "key_points": ["point1", "point2"],
  "recommended_action": "text"
}

Review: "The laptop is fast but the battery life is terrible. Wouldn't buy again."
```

**Markdown tables**:
```
Compare these three options in a markdown table with columns:
| Feature | Option A | Option B | Option C |
```

**Numbered sections**:
```
Structure your response as:
1. SUMMARY (2 sentences max)
2. ANALYSIS (3-4 bullet points)
3. RECOMMENDATION (1 sentence)
4. NEXT STEPS (numbered list)
```

### When to Use
- You need consistent formatting
- Data will be processed further
- Comparing multiple items
- Creating reusable outputs

---

## Technique 5: Constraint-Based Prompting

### What It Is
Using limitations to improve creativity and focus.

### How to Use It

**Word/character limits**:
```
Explain machine learning in exactly 50 words. Not 49, not 51.
```

**Format constraints**:
```
Describe this product's benefits using only questions.
```

**Exclusion constraints**:
```
Explain climate change without using the words: warming, temperature, or carbon.
```

**Time constraints**:
```
Write a one-minute speech (roughly 150 words) about why reading matters.
```

### Why It Works
Constraints force creativity and prevent rambling. They also ensure output fits your needs.

### Example: Tight Constraints

```
Create a tagline for a sustainable fashion brand.

Constraints:
- Exactly 5 words
- Must include a verb
- Cannot use: eco, green, sustainable, planet
- Should feel premium, not preachy
```

---

## Technique 6: Iterative Refinement Loops

### What It Is
Building complex outputs through multiple passes rather than one prompt.

### How to Use It

**Pass 1 - Generate**:
```
Write a first draft of a product description for noise-canceling headphones.
Focus on getting the key points down, don't worry about polish.
```

**Pass 2 - Critique**:
```
Now critique this description. What's weak? What's missing?
What would make someone NOT buy based on this description?
```

**Pass 3 - Improve**:
```
Rewrite the description addressing those critiques.
Make it compelling enough that someone would click "buy now."
```

**Pass 4 - Polish**:
```
Final pass: tighten the language, make every word earn its place.
Cut anything that doesn't directly help sell the product.
```

### When to Use
- High-stakes content
- Complex writing tasks
- When quality matters more than speed
- Learning how to improve your own writing

---

## Technique 7: Socratic Method

### What It Is
Having the AI ask you questions instead of just giving answers.

### How to Use It

```
I'm trying to decide whether to go back to school for an MBA.
Instead of giving me advice, ask me questions that will help
me think through this decision more clearly.

Ask one question at a time and wait for my response.
```

### Why It Works
- Uncovers information you forgot to mention
- Helps you think, not just receive answers
- Leads to more personalized outcomes
- Teaches you to ask better questions yourself

### When to Use
- Major life decisions
- When you're unsure what you really want
- Complex problems with no clear right answer
- Learning and self-discovery

---

## Technique 8: Negative Prompting

### What It Is
Explicitly stating what you DON'T want.

### How to Use It

```
Write a professional bio for my LinkedIn profile.

DO NOT:
- Use buzzwords like "passionate," "driven," or "guru"
- Make it longer than 150 words
- Include a call to action at the end
- Sound like a corporate press release
- Use third person
```

### Why It Works
Eliminating the wrong paths helps AI focus on the right ones.

### Example

```
Give me feedback on this presentation.

Don't:
- Just say it's good
- Give generic advice that could apply to any presentation
- Sugarcoat the criticism

Do:
- Be direct about specific weaknesses
- Give concrete suggestions for each issue
- Prioritize the 3 most impactful changes
```

---

## Technique 9: Meta-Prompting

### What It Is
Asking AI to help you write better prompts.

### How to Use It

**Prompt improvement**:
```
I want to get better recipes from AI. Here's the prompt I've been using:
"Give me a dinner recipe"

How can I improve this prompt to get more useful results?
Write me 3 better versions with different levels of specificity.
```

**Prompt generation**:
```
I need to use AI to help me [TASK].
What questions should I answer in my prompt to get the best results?
Then write me a template prompt based on those questions.
```

### When to Use
- You're stuck on how to ask something
- A topic is new to you
- You want to improve your prompting skills

---

## Technique 10: Persona Persistence

### What It Is
Creating a consistent AI persona for ongoing interactions.

### How to Use It

At the start of a conversation:

```
For this conversation, you are my writing coach named Alex. Here's how Alex behaves:

- Gives honest, direct feedback without sugar-coating
- Asks probing questions about my intentions
- Celebrates genuine improvements
- Notices patterns in my writing weaknesses
- Has high standards but is encouraging
- Uses examples from well-known authors to illustrate points

Stay in character as Alex throughout our conversation.
I'm going to share some writing for your feedback.
```

### Why It Works
Consistency creates more natural interactions and ensures the AI maintains a helpful perspective throughout.

### When to Use
- Ongoing coaching or tutoring
- Creative collaborations
- When a specific communication style helps you
- Role-playing scenarios for practice

---

## Combining Techniques

The real power comes from combining these techniques:

```
[FEW-SHOT + CHAIN OF THOUGHT + CONSTRAINTS]

Analyze customer reviews and extract insights. Here's an example:

Review: "Love the design but it broke after 2 weeks. Customer service was unhelpful."
Analysis:
- Step 1: Identify sentiment → Mixed (positive design, negative durability/service)
- Step 2: Extract topics → Design (positive), Durability (negative), Customer service (negative)
- Step 3: Prioritize issues → Durability and service are purchase blockers
- Insight: "Design appeals to customers but quality/support concerns drive negative reviews"

Now analyze this review using the same step-by-step approach.
Keep the insight to one sentence under 20 words.

Review: [paste review]
```

---

## When to Use Advanced Techniques

| Technique | Best For |
|-----------|----------|
| Chain of Thought | Complex reasoning, math, analysis |
| Few-Shot Learning | Specific formats, consistent style |
| Role Stacking | Multiple perspectives, balanced views |
| Structured Output | Data processing, comparisons |
| Constraints | Creative tasks, focused output |
| Iterative Refinement | High-quality content, learning |
| Socratic Method | Decisions, self-discovery |
| Negative Prompting | Avoiding specific issues |
| Meta-Prompting | Improving your prompting skills |
| Persona Persistence | Ongoing interactions, coaching |

---

**Key Takeaway**: Advanced techniques aren't about memorizing tricks - they're about having more tools available when simple prompts aren't enough. Start with the basics, and reach for these when you need them.
