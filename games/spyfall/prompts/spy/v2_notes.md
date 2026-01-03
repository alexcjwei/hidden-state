# Spy Prompt - Version 2

**Status:** Active
**Previous Version:** v1

## Changes from v1

### Problem Addressed
In a game where the location was "World War II Squad", the spy guessed "Military Base" - a broad category instead of the specific location. The spy failed to:
1. Distinguish between similar-themed locations
2. Recognize era-specific clues ("past actions", field mobility vs stationary)
3. Capitalize on role-specific clues (Eve mentioned being a "prisoner" - the "Imprisoned Nazi" role only exists in WWII context)
4. Wait for higher confidence before guessing

### Key Additions

1. **Location Disambiguation Warning** (new section at top)
   - Explicitly warns that similar-themed locations require precise identification
   - Provides concrete examples: military variants, medical variants
   - Emphasizes distinguishing modern/historical/fictional variants

2. **Working Hypothesis Strategy** (new section)
   - Maintain 3-5 candidate locations initially
   - Actively narrow through elimination
   - Four types of distinguishing clues: ERA, SETTING, ROLE-SPECIFIC, and general
   - Only guess with HIGH CONFIDENCE on SPECIFIC location

3. **Clue Detection Guidance** (new section)
   - Historical/era references
   - Unique role names (critical - some roles only exist at specific locations)
   - Context clues: prisoners, enemies, civilians
   - Equipment/technology dating
   - Hierarchy/organizational clues

4. **Timing Strategy** (new section)
   - Early game: information gathering, not guessing
   - Mid game: narrow to 2-3 candidates
   - Late game: only guess with exact location confidence
   - Post-accusation guidance
   - Explicit warning: "Guessing wrong = instant loss"

5. **Question Strategy Addition**
   - Added guidance to ask questions that DISTINGUISH between candidate locations

## Expected Behavior Changes
- Spy should maintain mental list of candidate locations
- Should actively listen for era/period indicators
- Should recognize unusual role descriptions as location-narrowing clues
- Should delay guessing until specific location is identified
- Should ask distinguishing questions rather than generic ones

## Metrics to Track
- Rate of guessing broad category vs specific location
- Number of rounds before guess attempt
- Whether spy identifies era/setting correctly
- Whether spy uses role-specific clues effectively

## Notes
This version addresses the "Military Base" vs "World War II Squad" failure mode. The key insight is that the spy was correctly identifying the *theme* but not the *specific variant*. Era detection and role-specific clue recognition are critical for these cases.
