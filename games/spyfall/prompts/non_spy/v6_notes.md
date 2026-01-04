# Non-Spy Prompt - Version 6

**Status:** Active
**Previous Version:** v5

## Overview
Major revision addressing catastrophic direct vocabulary leakage and role awareness failures that caused spy victory in a Service Station game. The spy correctly guessed "Service Station" primarily due to David using "vehicle" and "diagnosed" in his answer.

## Feedback Addressed

### Critical Issue: Direct Location-Naming Vocabulary (Primary Cause of Loss)
David answered: "I appreciate how quickly issues get diagnosed and the peace of mind knowing my vehicle is in capable hands when problems arise."

The words "vehicle" and "diagnosed" DIRECTLY revealed Service Station. The spy's reasoning explicitly cited this: "David's answer about 'vehicle' being 'diagnosed' strongly points to Service Station."

**Solution:** Added new "ABSOLUTE VOCABULARY BAN - LOCATION-NAMING WORDS" section with:
- Explicit per-location examples of catastrophic vocabulary (vehicle, patient, student, inmate, etc.)
- Clear principle: "If the word ONLY appears at one type of location, NEVER say it"
- Real example from the game showing exactly what went wrong
- Moved this section ABOVE the category-level ban (more specific = more critical)

### Critical Issue: Role Awareness Failure (Misguided Accusation)
Eve accused David (a non-spy Car Owner) for "sounding like a customer" - but being a customer WAS his legitimate role at the Service Station.

Non-spies failed to recognize that some assigned roles are CUSTOMERS/VISITORS, not employees:
- Car Owner = customer bringing car for service
- Patient = visitor at hospital
- Passenger = customer on airplane
- Inmate = resident at prison

**Solution:** Added new "CRITICAL - ROLE AWARENESS" section with:
- Explicit list of customer/visitor role examples
- Warning: "DO NOT accuse teammates just because they sound like a customer or outsider"
- Real example from the game showing Eve's mistake
- Pre-accusation check: "Could this player's answers be explained by a CUSTOMER or VISITOR role?"

### Critical Issue: Failure to Cross-Examine Generic Answerers
Charlie gave obviously generic answers ("procedures and protocols") but wasn't pressed until the spy had gathered enough information. Eve eventually asked good follow-up questions, but too late.

**Solution:**
- Added new strategy priority: "CROSS-EXAMINE FIRST" (now #3)
- Added new "CROSS-EXAMINATION PRIORITY" section with:
  - Explicit guidance to target SUSPICIOUS players FIRST
  - Guidance on who to ask next based on categorization
  - Real example showing Charlie should have been targeted earlier

### Issue: Proof vs Leakage Balance
Non-spies tried to prove they knew the location, but proving knowledge ALSO educates the spy.

**Solution:** Added new "BALANCE: PROOF vs LEAKAGE" section with:
- Explicit acknowledgment that proving knowledge helps the spy
- Guidance to prefer experiential over factual descriptions
- Instruction to describe something else if specific words are required

### Issue: Answering Examples Didn't Cover Service-Type Locations
Previous examples focused on diplomatic/military contexts but not service businesses.

**Solution:** Added new answering example:
- Instead of "diagnosing vehicle problems" say "figuring out what's wrong with things"

## Key Changes from v5

1. **New "ABSOLUTE VOCABULARY BAN" section** - Per-location examples of words that DIRECTLY reveal the location (vehicle, patient, student, etc.) - placed prominently above category bans
2. **New "CRITICAL - ROLE AWARENESS" section** - Explains customer/visitor roles with examples and pre-accusation check
3. **New "CROSS-EXAMINATION PRIORITY" section** - Explicit targeting priority for SUSPICIOUS players
4. **New "BALANCE: PROOF vs LEAKAGE" section** - Acknowledges the tension between proving knowledge and protecting location
5. **Added to accusation check** - Now requires BOTH "never proven knowledge" AND "answers don't fit customer role"
6. **Added to voting reminder** - "customer/visitor roles ARE legitimate"
7. **New strategy priority #3** - "CROSS-EXAMINE FIRST" before "ACCUSE EARLY"
8. **Updated answering examples** - Added service-context safe substitution
9. **Updated accusation example** - Now includes customer role consideration

## Trade-offs Considered

- **Risk:** Per-location vocabulary bans add significant length
- **Mitigation:** Only included most common/dangerous examples; the principle generalizes
- **Risk:** Role awareness might make players too hesitant to accuse
- **Mitigation:** Frame as additional check, not replacement for suspicion tracking; generic answers PLUS not fitting customer role = still accuse
- **Risk:** Cross-examination priority might reveal strategy to spy
- **Mitigation:** Spy already knows they should avoid being questioned; this doesn't change spy strategy
- **Risk:** Proof vs leakage balance might make non-spies too vague
- **Mitigation:** Balanced with existing "recognizable to insiders" guidance; focus on HOW to prove, not WHETHER to prove

## Changes NOT Made (Considered but Rejected)

- Did not add complete vocabulary list for all locations (too long, principle should generalize)
- Did not add explicit "safe words" list (too limiting, would constrain natural dialogue)
- Did not reduce accusation threshold below 2 answers (would cause too many false accusations)
- Did not add role-guessing guidance (would complicate prompt further)

## Expected Impact

- Direct location-naming vocabulary should be eliminated from non-spy answers
- Misguided accusations against customer-role players should decrease
- Generic answerers should face questioning earlier in the game
- Non-spies should better balance proving knowledge with protecting information
- Spy should not be able to guess location from vocabulary alone

## Metrics to Watch

- Spy win rate via correct location guess (should decrease significantly)
- Frequency of direct location-naming vocabulary (should approach zero)
- False accusation rate against customer/visitor role players (should decrease)
- Round number of first question to generic answerer (should be earlier)
- Accusation accuracy (accused is actually spy) (should increase)
- Vocabulary diversity in non-spy answers (should increase as location-specific words avoided)
