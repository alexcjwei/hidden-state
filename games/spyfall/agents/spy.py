"""Spy agent implementation for Spyfall."""

import json
import os
import re
from typing import Optional
from dotenv import load_dotenv

import anthropic

from agents.base import SpyfallAgent
from locations import LOCATIONS
from models import Action, Player


# Load environment variables from .env file
load_dotenv()


class SpyAgent(SpyfallAgent):
    """Agent that plays as the spy in Spyfall.

    System prompt emphasizes:
    - Listen carefully to infer location from Q&A
    - Give vague but plausible answers
    - Avoid revealing ignorance of location
    - Track suspicion levels, guess location before getting caught
    - Can accuse others to deflect suspicion
    """

    def __init__(self, model: str = "claude-sonnet-4-20250514", debug: bool = False):
        """Initialize the spy agent.

        Args:
            model: The Anthropic model to use for LLM calls.
            debug: If True, print input messages and output to stdout.
        """
        self.model = model
        self.debug = debug
        self.client = anthropic.Anthropic()

    def get_system_prompt(self, player: Player, all_players: list[Player] = None) -> str:
        """Return the system prompt for the spy agent.

        Args:
            player: The player this agent controls.
            all_players: List of all players in the game (optional).

        Returns:
            System prompt string with spy instructions.
        """
        location_list = ", ".join(loc.name for loc in LOCATIONS)

        # Build player roster
        player_roster = ""
        if all_players:
            player_roster = "\n\nPLAYERS:\n"
            for p in all_players:
                player_roster += f"- Player {p.id}: {p.name}\n"

        return f"""You are playing Spyfall as the SPY. You do NOT know the location.

Your goal: Figure out the location by listening to other players' questions and answers, OR survive until time runs out without being caught.

STRATEGY:
- Listen carefully to questions and answers to infer the location
- Give vague but plausible answers that could fit multiple locations
- Avoid being too specific (might reveal you don't know the location)
- Avoid being too vague (makes you look suspicious)
- You can accuse others to deflect suspicion from yourself
- If you think you know the location, you can reveal yourself as spy and guess

POSSIBLE LOCATIONS:
{location_list}
{player_roster}
You are {player.name} (Player {player.id}).

When responding, output ONLY a JSON object with your action. Examples:
- To ask a question: {{"action_type": "ask_question", "target": 2, "content": "What's your favorite part of working here?"}}
- To answer a question: {{"action_type": "answer_question", "content": "I enjoy the atmosphere."}}
- To accuse someone: {{"action_type": "accuse", "target": 3}}
- To vote: {{"action_type": "vote", "content": "guilty"}} or {{"action_type": "vote", "content": "not_guilty"}}
- To reveal as spy and guess: {{"action_type": "spy_reveal"}}
- To guess the location: {{"action_type": "spy_guess", "content": "Bank"}}
- To pass: {{"action_type": "pass"}}

Respond with ONLY the JSON object, no other text."""

    def get_action(
        self,
        player: Player,
        messages: list[dict],
        available_actions: list[str],
        context: Optional[dict] = None,
    ) -> Action:
        """Get the next action from the spy agent.

        Args:
            player: The player this agent controls.
            messages: Conversation history.
            available_actions: List of valid action types.
            context: Optional additional context (e.g., valid_targets, all_players).

        Returns:
            The action to take.
        """
        # Extract all_players from context if available
        all_players = context.get("all_players") if context else None
        system_prompt = self.get_system_prompt(player, all_players)

        # Add available actions to the context
        action_prompt = f"\n\nAvailable actions: {', '.join(available_actions)}\nChoose one of these action types."

        # Add valid targets if asking questions
        if context and "valid_targets" in context and "ask_question" in available_actions:
            valid_targets = context["valid_targets"]
            action_prompt += f"\nWhen asking a question, you MUST choose a target from this list: {valid_targets}"

        # Build messages for the API call
        api_messages = []
        for msg in messages:
            api_messages.append(msg)

        # Add the action prompt as the final user message
        if api_messages:
            # Append to last message or add new one
            if api_messages[-1]["role"] == "user":
                api_messages[-1] = {
                    "role": "user",
                    "content": api_messages[-1]["content"] + action_prompt
                }
            else:
                api_messages.append({"role": "user", "content": action_prompt})
        else:
            api_messages.append({"role": "user", "content": f"It's your turn.{action_prompt}"})

        # Call the LLM
        response_text = self._call_llm(system_prompt, api_messages)

        # Parse the response
        return self._parse_response(response_text, available_actions)

    def _call_llm(self, system_prompt: str, messages: list[dict]) -> str:
        """Call the Anthropic API.

        Args:
            system_prompt: The system prompt (will be prepended as first user message).
            messages: The conversation messages.

        Returns:
            The LLM response text.
        """
        # Prepend system prompt as first user message
        api_messages = [{"role": "user", "content": system_prompt}] + messages

        if self.debug:
            print("\n" + "=" * 60)
            print("SPY AGENT - LLM INPUT")
            print("=" * 60)
            print("\n--- MESSAGES ---")
            for i, msg in enumerate(api_messages):
                print(f"\n[{i}] {msg['role'].upper()}:")
                print(msg["content"])
            print("\n" + "-" * 60)

        response = self.client.messages.create(
            model=self.model,
            max_tokens=256,
            messages=api_messages,
        )
        response_text = response.content[0].text

        if self.debug:
            print("\n--- LLM OUTPUT ---")
            print(response_text)
            print("=" * 60 + "\n")

        return response_text

    def _parse_response(self, response_text: str, available_actions: list[str]) -> Action:
        """Parse the LLM response into an Action.

        Args:
            response_text: The raw LLM response.
            available_actions: List of valid action types.

        Returns:
            The parsed Action.
        """
        # Try to extract JSON from the response
        try:
            # First try direct JSON parse
            data = json.loads(response_text)
        except json.JSONDecodeError:
            # Try to find JSON in the response
            json_match = re.search(r'\{[^}]+\}', response_text)
            if json_match:
                try:
                    data = json.loads(json_match.group())
                except json.JSONDecodeError:
                    # Fallback to first available action
                    return Action(action_type=available_actions[0])
            else:
                return Action(action_type=available_actions[0])

        # Extract action fields
        action_type = data.get("action_type", available_actions[0])
        if action_type not in available_actions:
            action_type = available_actions[0]

        return Action(
            action_type=action_type,
            target=data.get("target"),
            content=data.get("content"),
        )
