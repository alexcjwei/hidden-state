# Non-Spy Prompt - Version 3

**Status:** Active
**Previous Version:** v2

## Overview
Major revision addressing continued information leakage and failure to accuse the spy, resulting in spy victory via location guess (Passenger Train game).

## Feedback Addressed

### Critical Issue: Category-Revealing Vocabulary (Lost the Game)
Despite v2's warnings, non-spies still leaked location through category-specific language:
- "movement or swaying" - revealed transportation vehicle
- "winding sections where you really have to focus on control" - revealed land-based vehicle on tracks
- "checking tickets when passengers are sleeping" - confirmed passenger train with overnight service
- "a lot of movement that could cause spills" - confirmed food service in moving environment

The combination uniquely identified "Passenger Train" to the spy.

**Solution:** Added explicit "BANNED WORDS" section with:
- Specific categories: transportation, environmental descriptors, motion-related terms
- Concrete examples of what NOT to say
- Stronger framing than v2's generic substitution guidance

### Critical Issue: No Spy Detection/Accusation Attempts
The spy (Eve) gave obviously vague answers like "follow proper protocols when moving around" but no non-spy attempted to accuse her.

**Solution:**
- Elevated "ACCUSE" to third strategy priority with explicit instruction: "Do not wait - a spy who listens longer learns more"
- Added "SPY DETECTION - WARNING SIGNS" section with concrete patterns to watch for
- Included example of spy behavior: answers that could apply to ANY workplace

### Issue: Answers Were Too Long
Non-spies gave elaborate multi-sentence answers providing excessive contextual information.

**Solution:** Added explicit instruction: "KEEP ANSWERS SHORT: 1-2 sentences maximum. Longer answers give the spy more clues."

### Issue: Failed to Detect Spy's Probing Question
Eve asked about "weather conditions making it difficult to maintain your usual pace" - a classic fishing question.

**Solution:** Added to SPY DETECTION section: "Questions that fish for information about the environment (e.g., 'how do conditions here affect your work?')"

## Key Changes from v2

1. **New "BANNED WORDS" section** - Explicit forbidden vocabulary categories with examples
2. **Answer brevity requirement** - Explicit 1-2 sentence limit with reasoning
3. **Enhanced spy detection section** - Concrete warning signs to watch for, including fishing questions
4. **Stronger accusation encouragement** - "Do not wait" framing, elevated to strategy priority 3
5. **Streamlined voting section** - Kept essential points, removed redundancy
6. **Bad question examples expanded** - Added category about physical characteristics

## Trade-offs Considered

- **Risk:** Explicit banned words might make agents overly paranoid and stilted
- **Mitigation:** Kept generic substitution options available; focus is on what NOT to do
- **Risk:** Encouraging faster accusations might lead to premature accusations of innocent players
- **Mitigation:** Emphasized "after 2-3 exchanges" and requiring pattern of vague answers
- **Risk:** Short answers might make non-spies seem suspicious to each other
- **Mitigation:** 1-2 sentences is still enough to demonstrate knowledge; quality over quantity

## Changes NOT Made (Considered but Rejected)

- Did not add location list to prompt - would increase prompt size significantly and spy prompt doesn't have it either (maintains fairness)
- Did not add "confusion strategy" (suggesting answers apply to multiple locations) - this conflicts with proving knowledge to other non-spies

## Expected Impact

- Location-category vocabulary should be eliminated from non-spy dialogue
- Spy should receive accusation before game ends if they give vague answers
- Answer length should decrease, reducing information surface
- Spy fishing questions should trigger suspicion

## Metrics to Watch

- Spy win rate via location guess (should decrease significantly)
- Frequency of category-identifying vocabulary (should approach zero)
- Round number of first accusation against spy (should decrease)
- Average answer length (should decrease)
