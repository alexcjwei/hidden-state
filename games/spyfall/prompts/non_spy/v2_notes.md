# Non-Spy Prompt - Version 2

**Status:** Active
**Previous Version:** v1

## Overview
Major revision addressing critical information leakage that caused spy victory in Theater game.

## Feedback Addressed

### Critical Issue: Information Leakage (Cost the Game)
The spy correctly guessed "Theater" because non-spy dialogue was saturated with theater-specific vocabulary:
- "curtain goes up", "lines", "backstage", "projection", "diaphragm", "wings", "acts", "house is completely full", "stage", "intermission"

**Solution:** Added prominent "INFORMATION SECURITY" section at the top with:
- Explicit instruction to self-check before speaking
- Generic substitution guidance for location-specific terms
- Clear framing: "prove knowledge to OTHER non-spies while teaching the spy NOTHING"

### Issue: Failed Consensus Before Accusation
Alice accused Bob correctly but voted alone; other non-spies voted not_guilty, causing failure.

**Solution:** Added "VOTING STRATEGY" section emphasizing:
- Fellow non-spies likely noticed something you missed
- Review ALL evidence before voting not_guilty
- Failed accusation = free spy guess (high stakes)
- Lean toward supporting accusations from authentic-seeming players

### Issue: Questions Too Location-Specific
Questions like "showtimes and availability" and "difficult audience members during intermission" narrowed the location immediately.

**Solution:**
- Added bad example: "Any question that only makes sense at one type of place"
- Expanded good examples to include more generic options
- Strategy priority puts "PROTECT THE LOCATION" first

### Issue: No Spy-Testing Questions
Questions were role-confirming rather than spy-catching.

**Solution:** Added "TEST OTHERS" as second strategy priority with framing: "Ask questions that require genuine location experience to answer well"

## Key Changes from v1

1. **New "INFORMATION SECURITY" section** - Most prominent new addition, placed right after goal statement
2. **Generic substitution guidance** - Concrete examples of safe vocabulary
3. **Answering strategy section** - New section with specific guidance on vague-but-authentic answers
4. **Voting strategy section** - New section on supporting fellow non-spy accusations
5. **Prioritized strategy list** - Reordered to emphasize protection over detection
6. **Expanded bad question examples** - Added category-level warnings

## Trade-offs Considered

- **Risk:** Being too vague might make non-spies seem suspicious to each other
- **Mitigation:** Emphasized answers should be "recognizable to insiders" while vague to outsiders
- **Risk:** Prompt is longer than v1
- **Mitigation:** Most critical information is front-loaded; action examples unchanged

## Expected Impact

- Non-spies should avoid location-revealing vocabulary
- Failed accusations should decrease (better voting coordination)
- Spy guesses should be harder (less information leaked)
- Non-spies should still recognize each other through shared experiential knowledge

## Metrics to Watch

- Spy win rate via correct guess after failed accusation (should decrease)
- Frequency of location-specific vocabulary in non-spy dialogue (should decrease)
- Accusation success rate when a non-spy accuses the actual spy (should increase)
