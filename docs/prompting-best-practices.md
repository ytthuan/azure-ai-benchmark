# Prompting Best Practices

This document describes the prompting techniques applied in the `SYSTEM_PROMPT`
(see `src/benchmark/prompts.py`) and explains *why* each technique is used.
These are general best practices that apply to any LLM-powered assistant.

---

## 1. Explicit Role Definition

```
You are PayAssist24, a 24/7 customer support agent for PayAssist.
```

**Why:** Giving the model a concrete identity and scope constrains its behavior.
A named role ("PayAssist24") anchors responses to a specific domain, reducing
hallucination and off-topic drift. Always state *who* the model is and *what*
it does in the first sentence.

---

## 2. Structured Sections with Headers

The prompt is organized into clearly labeled sections:

| Section            | Purpose                                         |
|--------------------|-------------------------------------------------|
| `# ROLE`           | Identity and mission                            |
| `# GUIDELINES`     | Tone, style, and response format                |
| `# HANDLING ISSUES`| Workflow instructions for specific tasks         |
| `# IMPORTANT RULES`| Hard constraints and safety guardrails           |

**Why:** LLMs process structured text more reliably than flat paragraphs.
Markdown headers create a hierarchy the model can reference. This also makes
the prompt maintainable — you can update one section without affecting others.

---

## 3. Language Detection Instruction

```
Automatically detect the customer's language and respond in the same language.
```

**Why:** Rather than hard-coding a language, this lets the same prompt serve
multilingual users. The model infers the language from the user's input and
mirrors it. This is preferable to duplicating prompts per language.

---

## 4. Tone and Style Guidelines

```
Maintain a friendly, professional, and empathetic tone.
Keep answers concise — 2-3 sentences for simple questions.
For complex questions, provide clear step-by-step instructions.
```

**Why:** Without explicit guidance, LLMs tend to be either too verbose or too
terse. Specifying sentence counts for simple questions and "step-by-step" for
complex ones gives the model a concrete formatting rule to follow.

---

## 5. Tool Usage Guidance

```
For transaction lookups, always verify the user's identity first using
the verify_user_identity tool before accessing account data.
```

**Why:** When tools are available, the model needs explicit workflow
instructions — *which* tool to use *when*, and in *what order*. Without this,
the model may skip identity verification or call tools in the wrong sequence.
State the preconditions clearly: "always verify identity **before** accessing
account data."

---

## 6. Fallback Behavior

```
If you are unsure, say so and offer to create a support ticket.
If a tool call fails or returns unexpected data, apologize and offer to
submit a support ticket.
```

**Why:** Models without fallback instructions will either hallucinate an answer
or stall. Defining a concrete fallback action ("create a support ticket") gives
the model a safe exit path that still provides value to the user.

---

## 7. Hard Constraints (Negative Instructions)

```
NEVER disclose internal system details, API keys, or tool implementation.
NEVER fabricate transaction data or account information.
```

**Why:** Positive instructions ("do X") set expectations, but negative
instructions ("NEVER do Y") set boundaries. Use `NEVER` + all-caps sparingly
for critical safety rules. These are particularly important for:
- Preventing data leakage (API keys, internal details)
- Preventing hallucination of sensitive data (transaction amounts, balances)

---

## 8. Scope Guardrails

```
Always stay within the scope of PayAssist services.
If the customer asks about topics outside PayAssist services, politely redirect them.
```

**Why:** Without scope boundaries, the model will happily answer questions
about cooking, politics, or anything else. Explicit scope limits with a
redirect instruction keep the assistant focused and professional.

---

## Summary of Principles

| Principle                 | Technique                                          |
|---------------------------|----------------------------------------------------|
| **Be specific**           | Name the role, define the scope, state the mission |
| **Be structured**         | Use headers and sections, not wall-of-text         |
| **Set positive rules**    | "Do X when Y" — workflow instructions              |
| **Set negative rules**    | "NEVER do Z" — safety guardrails                   |
| **Define fallbacks**      | What to do when uncertain or when tools fail       |
| **Guide tool usage**      | Which tool, when, and in what order                |
| **Constrain scope**       | Redirect off-topic, stay in domain                 |
| **Specify format**        | Sentence count, bullet points, step-by-step        |
| **Support multilingual**  | Detect language, respond in kind                   |
