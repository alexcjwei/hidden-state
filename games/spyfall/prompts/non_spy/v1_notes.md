# Non-Spy Prompt - Version 1

**Status:** Baseline version

## Overview
Initial non-spy agent prompt extracted from hardcoded implementation.

## Key Elements
- Role identification: "You are playing Spyfall as a NON-SPY"
- Location revealed: Knows location and specific role
- Goal: Find spy without revealing location
- Strategy guidance with good/bad question examples
- JSON-only output format with action examples

## Strategy Emphasis
1. Ask oblique questions that verify location knowledge
2. Give answers proving knowledge without being obvious
3. Watch for vague/evasive/inconsistent answers
4. Can accuse suspects to start vote
5. Be careful not to reveal location (spy can guess and win)

## Question Examples Provided
**Good (oblique but verifiable):**
- "How do you feel about the dress code here?"
- "What's the most challenging part of your job?"
- "How long is your typical shift?"

**Bad (too obvious):**
- "What's the name of this place?"
- "Are we at a [location]?"

## Expected Behavior
- Non-spies should ask questions specific to the location but not naming it
- Should use their role to give authentic-sounding answers
- Should identify suspicious patterns in spy's responses
- Should coordinate subtly with other non-spies

## Notes
This is the baseline prompt. Future versions should document what specific weaknesses they address based on gameplay feedback.
