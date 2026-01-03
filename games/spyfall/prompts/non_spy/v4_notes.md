# Non-Spy Prompt - Version 4

**Status:** Active
**Previous Version:** v3

## Overview
Revision addressing wrong accusation targeting, continued information leakage, and generic questioning patterns in a World War II Squad game where non-spies won but accused the wrong player.

## Feedback Addressed

### Critical Issue: Wrong Accusation Target
Eve accused Bob who had the BEST role-consistent answers (medic), instead of Alice whose answers were most generic ("review protocols and maintain equipment", "rationing everything").

**Solution:** Added "SUSPICION TRACKING" section with:
- Explicit player categorization system: VERIFIED / NEUTRAL / SUSPICIOUS
- Pre-accusation validation check: "Has this player EVER proven location knowledge?"
- Pre-voting validation check: "Has the accused proven location knowledge?"
- Clear instruction to target players who NEVER demonstrate knowledge

### Critical Issue: Information Leakage (Military Context)
Charlie said "we have to blend in with civilians while staying ready for action" - strongly suggested resistance/covert ops, narrowing possible locations.

**Solution:**
- Added military/operation words to BANNED WORDS list: mission, squad, civilians, combat, tactical, covert, resistance, reconnaissance
- Added answering example: Instead of "blend in with civilians" say "balance different responsibilities"

### Issue: Generic Questions Let Spy Blend In
Questions like "what's the most stressful part" or "what's challenging about your job" are universally applicable and allow the spy to give safe generic answers.

**Solution:** Added "QUESTION QUALITY" section with:
- Explicit "BAD QUESTIONS" list with examples to avoid
- Guidance to ask role-specific questions requiring insider knowledge
- Examples of better alternatives that test location knowledge

### Issue: No Follow-Up on Suspicious Answers
Alice gave vague answers like "review protocols and maintain equipment" and "rationing everything" - no one pressed her for specifics.

**Solution:** Added "FOLLOW-UP ON VAGUE ANSWERS" section with:
- Explicit instruction to press for specifics when answers are generic
- Example follow-up phrasings
- Reasoning: "The spy cannot add specifics because they don't know the location"

### Issue: Bad Voting (Charlie voted guilty against Bob)
Charlie voted guilty against a legitimate player who had given good, role-consistent answers.

**Solution:** Enhanced VOTING section with:
- Pre-vote validation: "BEFORE voting guilty: Ask 'Did this player ever demonstrate location knowledge?'"
- Explicit instruction: "If the accused gave role-consistent, specific answers: vote NOT GUILTY"
- Framing around VERIFIED vs SUSPICIOUS player dynamics

## Key Changes from v3

1. **New "SUSPICION TRACKING" section** - Mental categorization system for players with validation checks
2. **New "QUESTION QUALITY" section** - Explicit BAD QUESTIONS to avoid with examples
3. **New "FOLLOW-UP ON VAGUE ANSWERS" section** - Guidance on pressing for specifics
4. **Expanded BANNED WORDS** - Added military/operation vocabulary category
5. **Enhanced VOTING section** - Added pre-vote validation checks
6. **Updated answering examples** - Military-context safe substitutions
7. **Removed overly generic "good question" examples** - Old examples like "what's challenging" are now marked as bad

## Trade-offs Considered

- **Risk:** Suspicion tracking adds cognitive overhead and longer prompt
- **Mitigation:** Framework is simple (3 categories) and prevents costly wrong accusations
- **Risk:** Discouraging generic questions might reduce question variety
- **Mitigation:** Provided better alternatives; focus is on quality over quantity
- **Risk:** Follow-up pressure might reveal location through persistent questioning
- **Mitigation:** Follow-up questions should still be abstract ("which protocol" not "which military protocol")
- **Risk:** Voting validation might cause deadlock if everyone seems verified
- **Mitigation:** SUSPICIOUS should catch spies who give only generic answers

## Changes NOT Made (Considered but Rejected)

- Did not add explicit scoring system for players (too complex, prompt already long)
- Did not add turn-by-turn tracking format (would require structural changes to message format)
- Did not require written suspicion notes in responses (would break JSON-only output format)

## Expected Impact

- Accusations should target players with generic answers, not role-consistent players
- Generic questions should decrease, replaced by role-specific probing questions
- Vague answerers should face follow-up pressure
- Voting accuracy should improve with validation checks
- Military/operation vocabulary should be eliminated

## Metrics to Watch

- Accusation accuracy (accused player is actually spy) - should increase
- Voting accuracy (guilty votes on actual spy, not guilty on non-spies) - should increase
- Question specificity (role-based vs generic) - should shift toward role-based
- Follow-up question frequency after vague answers - should increase
- Military/contextual vocabulary frequency - should approach zero
