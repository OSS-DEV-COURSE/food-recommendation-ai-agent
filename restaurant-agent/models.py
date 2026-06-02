"""Data models for the restaurant agent."""

from dataclasses import dataclass


@dataclass
class Restaurant:
    name: str
    category: str
    menu: str
    description: str


@dataclass
class AgentResult:
    query: str
    plan: str
    recommendation: str
    reflection: str
