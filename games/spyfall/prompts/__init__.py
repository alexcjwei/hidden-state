"""Prompt loading and versioning system for Spyfall agents."""

from pathlib import Path
from typing import Optional


def load_prompt(agent_type: str, version: int, **kwargs) -> str:
    """Load a versioned prompt template and substitute variables.

    Args:
        agent_type: Type of agent ("spy" or "non_spy")
        version: Version number of the prompt template
        **kwargs: Variables to substitute in the template (e.g., player_name, location_list)

    Returns:
        The formatted prompt string with all variables substituted

    Raises:
        ValueError: If agent_type is not "spy" or "non_spy"
        FileNotFoundError: If the specified version file doesn't exist
        KeyError: If required template variables are missing
    """
    # Validate agent type
    if agent_type not in ["spy", "non_spy"]:
        raise ValueError(f"Unknown agent type: {agent_type}. Must be 'spy' or 'non_spy'")

    # Build path to prompt template
    prompts_dir = Path(__file__).parent
    prompt_file = prompts_dir / agent_type / f"v{version}.txt"

    # Check if file exists
    if not prompt_file.exists():
        raise FileNotFoundError(
            f"Prompt template not found: {prompt_file}. "
            f"Version {version} does not exist for agent type '{agent_type}'"
        )

    # Load template
    template = prompt_file.read_text()

    # Substitute variables
    try:
        formatted_prompt = template.format(**kwargs)
    except KeyError as e:
        raise KeyError(
            f"Missing required variable {e} for {agent_type} prompt v{version}. "
            f"Available variables: {list(kwargs.keys())}"
        ) from e

    return formatted_prompt


def get_latest_version(agent_type: str) -> int:
    """Get the latest version number for an agent type.

    Args:
        agent_type: Type of agent ("spy" or "non_spy")

    Returns:
        The highest version number available

    Raises:
        ValueError: If agent_type is not "spy" or "non_spy"
    """
    # Validate agent type
    if agent_type not in ["spy", "non_spy"]:
        raise ValueError(f"Unknown agent type: {agent_type}. Must be 'spy' or 'non_spy'")

    # Find all version files
    prompts_dir = Path(__file__).parent
    agent_dir = prompts_dir / agent_type

    if not agent_dir.exists():
        raise FileNotFoundError(f"Agent directory not found: {agent_dir}")

    # Get all v*.txt files
    version_files = list(agent_dir.glob("v*.txt"))

    if not version_files:
        raise FileNotFoundError(f"No prompt versions found for agent type '{agent_type}'")

    # Extract version numbers
    versions = []
    for file in version_files:
        try:
            # Extract number from "v1.txt" -> 1
            version_num = int(file.stem[1:])
            versions.append(version_num)
        except (ValueError, IndexError):
            # Skip files that don't match the pattern
            continue

    if not versions:
        raise FileNotFoundError(f"No valid prompt versions found for agent type '{agent_type}'")

    return max(versions)
