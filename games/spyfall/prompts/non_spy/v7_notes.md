# Non-Spy Prompt - Version 7

**Status:** Active
**Previous Version:** v6

## Overview

Major revision addressing catastrophic leakage through idioms, activity descriptions, and environmental references that caused spy victory in a Beach game. The spy correctly guessed "Beach" after just 2 rounds due to multiple non-spies revealing water/wind/outdoor context.

## Game Analysis (2025_01_03-1)

**Location:** Beach
**Spy:** David (Player 3)
**Result:** Spy win via correct location guess

### Critical Leaks That Revealed Beach

| Player | Role | Catastrophic Leak | Spy's Reading |
|--------|------|-------------------|---------------|
| Eve (P4) | Lifeguard | "people who might **get in over their heads**" | "strongly suggests water/drowning risk" |
| Charlie (P2) | Kite Surfer | "power and direction constantly shifting" | "sounds like wind or waves" |
| Charlie (P2) | Kite Surfer | "adjust my positioning and stance" | "sounds like wind or waves" |
| Charlie (P2) | Kite Surfer | "harnessing the elements" | Combined with above = outdoor/wind |
| Alice (P0) | Photographer | "natural backdrop" | Outdoor photography location |
| Eve (P4) | Lifeguard | "environmental conditions become dangerous" | Confirms outdoor safety role |

### Spy's Deduction Path (from private_reasoning)

1. Round 1: "Alice talks about photography with 'natural backdrop'"
2. Round 1: "Charlie describes shifting 'power and direction' requiring stance adjustments - sounds like wind or waves"
3. Round 2: "Eve mentions people getting 'in over their heads' and dangerous environmental conditions - this strongly suggests water/drowning risk"
4. Conclusion: "Combined outdoor photography + wind/wave conditions + drowning risk = Beach"

## Feedback Addressed

### Critical Issue 1: Idiom Leakage (Primary Cause)

Eve said "people who might get in over their heads" - a drowning idiom that directly revealed a water location. The v6 prompt banned literal vocabulary but NOT idiomatic expressions.

**Solution:** Added new "CRITICAL - IDIOM AND METAPHOR AWARENESS" section with:
- Water idioms list (in over their heads, sink or swim, making waves, etc.)
- Flight idioms list (take off, crash and burn, etc.)
- Fire idioms list
- Real example from the game showing Eve's mistake
- Explicit instruction: idioms can reveal locations even without banned vocabulary

### Critical Issue 2: Activity/Element Descriptions

Charlie described wind conditions ("power and direction constantly shifting") and kite surfing technique ("adjust my positioning and stance") without using banned words. The v6 prompt didn't address activity-based leakage.

**Solution:** Added new "CRITICAL - ACTIVITY AND ELEMENT DESCRIPTIONS" section with:
- Examples of activity descriptions that leak (power/direction, stance adjustments, harnessing elements)
- Examples of environmental descriptions that leak (natural backdrop, environmental conditions)
- Real example from the game showing Charlie's mistake
- Safe alternatives for each problematic pattern

### Critical Issue 3: Missing Beach Vocabulary Ban

The v6 prompt had vocabulary bans for Service Station, Hospital, School, etc. but NOT Beach.

**Solution:** Added Beach to vocabulary ban list:
- sand, waves, ocean, water, swim, surf, tide, sunscreen, shore, coastal, lifeguard, drown, towel, umbrella, seagull

### Critical Issue 4: Nature/Outdoor Category Missing

v6 banned transportation, military, and diplomatic words but not nature/outdoor terminology that reveals outdoor locations.

**Solution:** Added to BANNED CATEGORY WORDS:
- NO nature/outdoor words: elements, wind, waves, sun, natural, outdoor, weather, breeze, current, tide

### Issue 5: Safe Alternatives Needed

Non-spies needed guidance on HOW to talk about outdoor/activity-based roles safely.

**Solution:** Added "SAFE ALTERNATIVES for outdoor/element-based roles" with:
- "harnessing the elements" → "working with unpredictable conditions"
- "natural backdrop" → "the setting here"
- "power and direction shifting" → "things changing throughout the day"
- "environmental conditions" → "circumstances here"
- Key principle: Focus on FEELINGS and SOCIAL interactions, not physical environment or activities

## Key Changes from v6

1. **New "IDIOM AND METAPHOR AWARENESS" section** - Lists water/flight/fire idioms that reveal locations
2. **New "ACTIVITY AND ELEMENT DESCRIPTIONS" section** - Warns against describing physical activities or natural forces
3. **Added Beach to vocabulary ban list** - 15 Beach-specific banned words
4. **Added nature/outdoor to category ban** - elements, wind, waves, sun, natural, outdoor, weather, breeze, current, tide
5. **Added safe alternatives section** - Concrete substitutions for outdoor/nature descriptions
6. **Updated answering examples** - Added idiom-to-safe-phrase substitutions
7. **Updated bad question examples** - Added "How do conditions affect your technique?"
8. **Updated strategy guidance** - Now emphasizes social/feelings over activities/environment
9. **Added Beachgoer to customer/visitor role examples**

## Trade-offs Considered

- **Risk:** Idiom section adds length and complexity
- **Mitigation:** Only included most common/dangerous idioms; principle should generalize
- **Risk:** Activity ban might make outdoor-role players unable to answer
- **Mitigation:** Provided concrete safe alternatives; focus on feelings not actions
- **Risk:** Over-constraining might make non-spies too vague (indistinguishable from spy)
- **Mitigation:** Emphasized social/interpersonal answers which can still show insider knowledge
- **Risk:** Long prompt might overwhelm LLM
- **Mitigation:** Kept structure consistent with v6; grouped related guidance together

## Changes NOT Made (Considered but Rejected)

- Did not add complete vocabulary list for all remaining locations (too long, principle should generalize)
- Did not add "safe word" whitelist (too limiting, would constrain natural dialogue)
- Did not add pre-game "danger word" reflection step (would add turns, slow game)
- Did not reduce answer length further below 1-2 sentences (already minimal)

## Expected Impact

- Idiom-based leakage should be eliminated
- Activity/element description leakage should be eliminated
- Beach-specific vocabulary leakage should be eliminated
- Non-spies should default to feelings/social descriptions instead of environment/activity
- Spy should NOT be able to guess location from non-spy answers alone

## Metrics to Watch

- Spy win rate via correct location guess at Beach (should decrease significantly)
- Frequency of idioms in non-spy answers (should approach zero)
- Frequency of activity/element descriptions (should decrease significantly)
- Answer content type distribution (feelings/social should increase vs environment/activity)
- Accusation timing (should still be early despite more constrained answers)
- False positive rate (non-spies accusing non-spies) - monitor for increase due to vaguer answers
