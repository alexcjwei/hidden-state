# Non-Spy Prompt - Version 5

**Status:** Active
**Previous Version:** v4

## Overview
Major revision addressing severe information leakage through BOTH questions AND answers that enabled spy victory in an Embassy game. The spy correctly guessed "Embassy" after just ONE round due to accumulated leakage.

## Feedback Addressed

### Critical Issue: Questions Revealed Location (Primary Cause of Loss)
Non-spy QUESTIONS were just as revealing as answers:
- Charlie asked: "What's the trickiest part about coordinating when people have such different schedules across time zones?" → directly hints at international coordination
- Eve asked: "What's the most delicate situation you've had to navigate when representing interests that conflict with local customs?" → practically screams diplomatic work

The spy explicitly cited these questions as evidence for deducing Embassy.

**Solution:** Added major new section "WARNING: QUESTIONS LEAK JUST AS MUCH AS ANSWERS" with:
- Explicit warning that questions reveal location
- "QUESTION LEAKAGE EXAMPLES" with bad question patterns and what they reveal
- "SAFE QUESTION PATTERNS" alternatives
- Pre-question self-check: "Does this question only make sense at certain types of locations?"

### Critical Issue: Answers Too Detailed and Location-Specific
Answers contained domain-specific vocabulary:
- Charlie: "language barriers" and "formal communications" → pointed to diplomatic context
- Eve: "early morning calls," "timing sensitive discussions," "counterparts with internal pressures" → strongly indicated diplomatic work

**Solution:**
- Added diplomatic/international vocabulary to BANNED WORDS: ambassador, diplomat, embassy, consulate, visa, treaty, counterpart, delegation, foreign affairs, bilateral, representing interests, local customs, international protocol
- Added ANSWERING examples showing safe substitutions:
  - Instead of "coordinating across time zones" → "dealing with scheduling difficulties"
  - Instead of "representing interests" → "balancing different priorities"

### Critical Issue: No Leakage Check Before Speaking
Non-spies had no systematic way to evaluate how much their statement would narrow down the location.

**Solution:** Added new "LEAKAGE CHECK" section with explicit test:
- "How many locations on the list could this statement apply to?"
- 5+ locations = SAFE
- 2-4 locations = RISKY, rephrase
- 1 location = NEVER say this

### Critical Issue: No Accusation Despite Correct Suspicion
Eve correctly identified Alice as suspicious but never initiated an accusation. Game ended with spy revealing voluntarily.

**Solution:** Enhanced accusation urgency:
- Renamed strategy point 3 from "ACCUSE" to "ACCUSE EARLY"
- Added explicit instruction: "If a player is consistently generic after 2-3 exchanges, ACCUSE THEM. Do not wait for more evidence"
- Added new "ACCUSATION TRIGGER" section with:
  - Clear trigger condition: 2+ generic answers = accuse immediately
  - Explicit "Do not" list: don't wait, don't hope someone else accuses, don't second-guess
  - Framing: "the spy is learning from every exchange" / "waiting gives the spy more time"
- Modified VOTING section: "waiting also has high stakes"

## Key Changes from v4

1. **New "WARNING: QUESTIONS LEAK" section** - Explicit warning that questions reveal location just as much as answers
2. **New "QUESTION LEAKAGE EXAMPLES" section** - Concrete examples of bad questions and what they reveal (time zones, local customs, language barriers, etc.)
3. **New "SAFE QUESTION PATTERNS" section** - Alternative question structures that don't reveal location
4. **New "LEAKAGE CHECK" section** - Systematic test (5+/2-4/1 location rule) before any statement
5. **Expanded BANNED WORDS** - Added diplomatic/international vocabulary category (counterpart, representing interests, local customs, bilateral, etc.)
6. **Enhanced ACCUSATION TRIGGER section** - Explicit trigger conditions and "do not wait" instructions
7. **Improved safe substitution examples** - Domain-neutral alternatives for common location-specific phrases
8. **Reframed BAD QUESTIONS** - Now includes questions that reveal location, not just questions spy can easily answer

## Trade-offs Considered

- **Risk:** Additional sections make prompt even longer
- **Mitigation:** Leakage sections are front-loaded and critical; accusation sections consolidate existing guidance
- **Risk:** Leakage check might slow down responses or create stilted dialogue
- **Mitigation:** The alternative (spy wins in one round) is worse; check can become automatic with practice
- **Risk:** "ACCUSE EARLY" might cause premature accusations of innocent players
- **Mitigation:** Trigger requires 2+ generic answers; verification check still required
- **Risk:** Diplomatic vocabulary ban is location-specific and adds length
- **Mitigation:** Pattern applies to other government/international locations; examples help generalize the principle

## Changes NOT Made (Considered but Rejected)

- Did not add per-location vocabulary ban lists (too long, would need separate list for each location)
- Did not require explicit leakage score in private_reasoning (adds complexity without guaranteed benefit)
- Did not add "confusion vocabulary" suggesting multiple locations (conflicts with proving knowledge to other non-spies)
- Did not shorten overall prompt despite length (every section addresses a documented failure mode)

## Expected Impact

- Questions should no longer reveal location category
- Answers should use neutral vocabulary without domain-specific terms
- Players should perform mental leakage check before each statement
- Accusations should happen within 2-3 rounds if spy gives generic answers
- Spy should not be able to guess location from dialogue alone

## Metrics to Watch

- Spy win rate via correct location guess (should decrease significantly)
- Round number when spy guesses (should increase if spy guesses at all)
- Question specificity without location revelation (balance metric)
- Accusation timing against generic-answering spy (should be earlier)
- Frequency of diplomatic/domain vocabulary in answers (should approach zero)
- Frequency of location-revealing question patterns (should approach zero)
