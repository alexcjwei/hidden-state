# Non-Spy Prompt - Version 8

**Status:** Active
**Previous Version:** v7

## Overview

Major revision addressing collective leakage through confinement descriptions, security role behaviors, and crew dependency language that caused spy victory in an Airplane game. The spy correctly guessed "Airplane" even after being caught because non-spy answers combined to reveal the location.

## Game Analysis (2025_01_03-2)

**Location:** Airplane
**Spy:** Alice (Player 0)
**Result:** Non-spies caught the spy, BUT spy still won via correct location guess

### Critical Leaks That Revealed Airplane

| Player | Role | Catastrophic Leak | Spy's Reading |
|--------|------|-------------------|---------------|
| Eve (P4) | Economy Passenger | "cramped space for extended periods", "lack of privacy around so many strangers" | "cramped space with strangers = confined transportation" |
| Charlie (P2) | Air Marshall | "staying constantly alert while appearing completely relaxed" | "sounds like undercover security" |
| Bob (P1) | Air Hostess | "emergency situation", "safety protocols" | "emergency + safety = transportation safety" |
| David (P3) | Co-Pilot | "working closely with my partner", "so many people depend on us" | "partner + high stakes = crew role" |

### Spy's Deduction Path (from private_reasoning)

1. Eve's "cramped space" + "strangers" → narrowed to transportation
2. Charlie's "alert while appearing relaxed" → narrowed to security role
3. Bob's "emergency procedures" + "safety" → confirmed safety-critical setting
4. David's "partner" + "people depend on us" → confirmed paired crew role
5. Combined: cramped + strangers + security + emergency + crew = AIRPLANE

### The Combination Problem

Each individual answer might have passed the "5+ locations" test:
- "cramped space" alone could be Submarine, Train, or Airplane
- "staying alert" alone could be many security jobs
- "emergency procedures" alone could be Hospital, Fire Station, etc.

But TOGETHER they rapidly triangulated to Airplane. This is the **collective leakage** problem.

## Feedback Addressed

### Critical Issue 1: Confinement/Space Descriptions

Eve described "cramped space for extended periods" and "lack of privacy around so many strangers" - physical space descriptions that reveal confined transportation.

**Solution:** Added new "CRITICAL - CONFINEMENT AND SPACE DESCRIPTIONS" section with:
- Explicit ban on "cramped space", "tight quarters", "extended periods"
- Ban on "lack of privacy around strangers"
- Real example from the game showing Eve's mistake
- Safe alternatives focusing on interpersonal dynamics instead of physical space

### Critical Issue 2: Security/Vigilance Role Descriptions

Charlie described "staying constantly alert while appearing completely relaxed" - behavior that clearly indicates undercover security work.

**Solution:** Added new "CRITICAL - SECURITY AND VIGILANCE ROLE DESCRIPTIONS" section with:
- Explicit ban on "staying alert while appearing relaxed"
- Ban on "scanning for problems", "watching the atmosphere", "blending in while observing"
- Real example from the game showing Charlie's mistake
- Safe alternatives focusing on general professionalism

### Critical Issue 3: Crew/High-Stakes Dependency Language

David described "working closely with my partner" and "so many people depend on us" - language that reveals paired high-stakes crew roles like pilots.

**Solution:** Added new "CRITICAL - CREW AND HIGH-STAKES DEPENDENCY LANGUAGE" section with:
- Explicit ban on "people depend on us"
- Ban on "working with my partner" (referring to colleague)
- Ban on "lives in our hands", "responsible for everyone's safety"
- Real example from the game showing David's mistake
- Safe alternatives focusing on general teamwork

### Critical Issue 4: Collective Leakage (The Combination Problem)

Individual answers that seem safe can combine to reveal the location. v7 didn't address this.

**Solution:** Added new "CRITICAL - COLLECTIVE LEAKAGE (THE COMBINATION PROBLEM)" section with:
- Explicit explanation that spy listens to EVERYONE
- Real example showing how 4 players' answers combined to reveal Airplane
- New pre-answer check: "What have OTHER players already revealed?"
- Guidance to give MORE GENERIC answers when others have already leaked context
- Updated leakage check to include combination consideration

### Issue 5: Missing Airplane Vocabulary Ban

v7 had Airport but not Airplane - these are different locations with different vocabulary.

**Solution:** Added Airplane to vocabulary ban list:
- flight, pilot, co-pilot, cabin, turbulence, altitude, seatbelt, oxygen mask, air marshal, steward

### Issue 6: Missing Transportation Vocabulary

v7 didn't cover Submarine, Cruise Ship, or Passenger Train.

**Solution:** Added to vocabulary ban list:
- Submarine/Cruise Ship: deck, port, captain, crew, voyage, cabin, berth, anchor
- Passenger Train: conductor, compartment, station, platform, tracks, locomotive

### Issue 7: Question About Safety Protocol Was Too Revealing

Charlie asked "What's the most important safety protocol?" - this reveals safety-critical locations.

**Solution:** Added to bad question examples:
- "What's the most important safety protocol?" - reveals safety-critical location

## Key Changes from v7

1. **New "CONFINEMENT AND SPACE DESCRIPTIONS" section** - Bans cramped/tight/extended period language
2. **New "SECURITY AND VIGILANCE ROLE DESCRIPTIONS" section** - Bans alert-while-relaxed, scanning, monitoring language
3. **New "CREW AND HIGH-STAKES DEPENDENCY LANGUAGE" section** - Bans partner/depend language
4. **New "COLLECTIVE LEAKAGE" section** - Warns about combination problem with real example
5. **Added Airplane to vocabulary ban** - Distinct from Airport
6. **Added Submarine/Cruise Ship to vocabulary ban**
7. **Added Passenger Train to vocabulary ban**
8. **Added security/vigilance to category ban** - alert, scanning, monitoring, surveillance, etc.
9. **Updated leakage check** - Now includes "combined with what others have said"
10. **Updated answering guidance** - Added "NEVER describe physical space"
11. **Updated balance section** - Added "consider what others have already revealed"
12. **Added to bad question examples** - Safety protocol question

## Trade-offs Considered

- **Risk:** Collective leakage section adds significant cognitive load
- **Mitigation:** Provided concrete example showing exactly how combination works; simple heuristic "when in doubt, be more generic"
- **Risk:** Banning space descriptions might make passenger roles unable to answer
- **Mitigation:** Provided safe alternatives focusing on interpersonal dynamics
- **Risk:** Banning security language might make security roles unable to prove they know location
- **Mitigation:** Provided safe alternatives; these roles can still prove knowledge through other means
- **Risk:** Prompt is getting very long
- **Mitigation:** Information is well-organized with clear headers; critical sections are clearly marked

## Changes NOT Made (Considered but Rejected)

- Did not add "spy has heard X so far" tracking (would require game state awareness beyond prompt)
- Did not reduce answer length below 1-2 sentences (already minimal)
- Did not add pre-game coordination phase (would change game structure)
- Did not require players to read others' answers before responding (already implicitly required)

## Expected Impact

- Confinement/space leakage should be eliminated
- Security/vigilance behavior leakage should be eliminated
- Crew/dependency leakage should be eliminated
- Players should consider collective information when answering
- Spy should NOT be able to combine answers to deduce location

## Metrics to Watch

- Spy win rate via correct guess after being caught (should decrease significantly)
- Frequency of space/confinement descriptions (should approach zero)
- Frequency of security behavior descriptions (should approach zero)
- Frequency of crew/dependency language (should approach zero)
- Answer diversity across players (should increase as players avoid overlapping reveals)
- False positive rate (non-spies accusing non-spies) - monitor for increase due to vaguer answers
