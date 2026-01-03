# Spy Prompt - Version 1

**Status:** Baseline version

## Overview
Initial spy agent prompt extracted from hardcoded implementation.

## Key Elements
- Role identification: "You are playing Spyfall as the SPY"
- Core constraint: "You do NOT know the location"
- Dual win conditions: Infer location OR survive timeout
- Strategy guidance: Balance between vague and plausible
- Full location list provided
- JSON-only output format with all action examples

## Strategy Emphasis
1. Listen carefully to infer location from Q&A
2. Give vague but plausible answers
3. Avoid being too specific (reveals ignorance)
4. Avoid being too vague (looks suspicious)
5. Can accuse others to deflect
6. Can reveal and guess if confident

## Expected Behavior
- Spy should ask generic questions that work in multiple locations
- Answers should be vague enough to not reveal ignorance
- Should track location clues from other players' Q&A
- Should balance between blending in and gathering information

## Notes
This is the baseline prompt. Future versions should document what specific weaknesses they address based on gameplay feedback.
