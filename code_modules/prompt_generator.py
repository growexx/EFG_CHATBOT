"""
Prompt generation utilities for the Real Estate Sales chatbot.

This module is responsible for constructing all LLM prompts used by the system,
including:
- Initial system prompts
- Assistant response prompts
- SQL generation prompts
- Guardrail and relevance-check prompts

Prompts are loaded from external template files and dynamically populated
using runtime inputs such as user queries, SQL statements, and data samples.
"""

import re
import json
from pathlib import Path
from typing import Any, Dict, Iterable, Optional, Tuple
from datetime import date

class PromptGenerator:
    """
    Generates structured prompts for different stages of LLM interaction.

    This class centralizes all prompt creation logic, ensuring consistency
    across LLM calls such as:
    - Conversation initialization
    - SQL generation
    - Assistant explanation generation
    - Guardrail and relevance validation

    Prompt templates are read from the local `prompts/` directory and
    populated using contextual inputs.
    """
    _CHATBOT_START_PATH = Path("prompts/chatbot_start.txt")
    _CHATBOT_START_RJ_PATH = Path("prompts/chatbot_start_rj.txt")

    @staticmethod
    def generate_main_prompt(user_id: Optional[str] = None):
        """
        Load and return the main system prompt for chatbot initialization.

        When ``user_id == "RJ"``, uses ``chatbot_start_rj.txt`` (Raed Jaraed session);
        otherwise ``chatbot_start.txt``.

        Returns:
            str: The main system prompt text.
        """
        path = (
            PromptGenerator._CHATBOT_START_RJ_PATH
            if user_id == "RJ"
            else PromptGenerator._CHATBOT_START_PATH
        )
        return path.read_text(encoding="utf-8")

    @staticmethod
    def generate_assistant_prompt(sql_query, df,num_of_records):
        """
        Generate the assistant prompt using SQL output and scenario context.

        A subset of the provided DataFrame is included in the prompt to
        prevent excessive token usage. If the DataFrame contains more than
        25 records, only the first 10 rows are included.

        Args:
            sql_query (str): SQL query executed to fetch the data.
            df (pandas.DataFrame): Query result data.
            scenario (str): Description of the analysis or explanation scenario.

        Returns:
            str: A formatted assistant prompt ready for LLM inference.
        """
        num_fields = df.shape[1]
        prompt_template = Path("prompts/chatbot_assistant.txt").read_text()
        assistanct_prompt = prompt_template.format(
            sql_query=sql_query,
            data_records=df.head(25).to_dict(orient="records"),
            num_records = num_of_records,
            num_fields= num_fields,
            date_today = "October 1st, 2026"
        )
        return assistanct_prompt

    _GUARDRAIL_TEMPLATE_PATH = Path("prompts/guard_rail_and_relevance.txt")
    _USER_SPECIFIC_GUARDRAIL_RJ_PATH = Path("prompts/user_specific_guardrail_rj.txt")
    _USER_SPECIFIC_RJ_PROMPT_PATH = Path("prompts/user_specific_prompt.txt")

    @staticmethod
    def guardrail_check_inference_call(
        llm, user_input: str, user_id: Optional[str] = None
    ):
        """
        Call LLM for guardrail / relevance. When ``user_id == "RJ"``, appends
        session scope rules so other users' data requests are marked irrelevant.
        """
        template = PromptGenerator._GUARDRAIL_TEMPLATE_PATH.read_text(encoding="utf-8")
        user_specific_guardrail_rules = ""
        if user_id == "RJ":
            # Do not use str.format() on this file: it contains JSON examples with `{`/`}`
            # which would be parsed as format fields and raise KeyError.
            _rj_allowed = "Raed Jaraed"
            _rj_cross_msg = (
                "Access in this session is limited to your individual sales data. "
                "Please proceed with queries related to your own records."
            )
            user_specific_guardrail_rules = (
                PromptGenerator._USER_SPECIFIC_GUARDRAIL_RJ_PATH.read_text(
                    encoding="utf-8"
                )
                .replace("{allowed_salesperson_name}", _rj_allowed)
                .replace("{cross_user_reply_message}", _rj_cross_msg)
            )
        prompt = template.replace(
            "{user_specific_guardrail_rules}", user_specific_guardrail_rules
        )
        return llm.inference_single_input(user_input, prompt)

    @staticmethod
    def generate_sql_prompt(
        user_query,
        metadata,
        last_sql=None,
        user_id: Optional[str] = None,
    ):
        """
        Generate a prompt for converting a natural language query into SQL.

        The prompt includes table metadata and optionally the previously
        generated SQL query to support iterative refinement.

        Args:
            user_query (str): Natural language question from the user.
            metadata (str): Database schema or table metadata.
            last_sql (str, optional): Previously generated SQL query.
            user_id (str, optional): When ``"RJ"``, appends ``user_specific_prompt.txt``
                into the template placeholder; otherwise the placeholder is empty.

        Returns:
            str: A formatted text-to-SQL prompt.
        """
        if last_sql:
            print(f"Last SQL: {type(last_sql)}")
            last_sql = f"Previous SQL (if any):\n{last_sql}"
        else:
            last_sql = "────────────────────────"

        user_specific_sql_rules = ""
        if user_id == "RJ":
            user_specific_sql_rules = PromptGenerator._USER_SPECIFIC_RJ_PROMPT_PATH.read_text(
                encoding="utf-8"
            )

        template = Path("prompts/text_2_sql_ritu.txt").read_text()
        prompt = template.format(
            user_query=user_query,
            metadata=metadata,
            last_sql_query=last_sql,
            date_today="October 1st , 2026",
            user_specific_sql_rules=user_specific_sql_rules,
        )
        return prompt


