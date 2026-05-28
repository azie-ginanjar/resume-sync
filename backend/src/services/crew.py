"""
CrewAI Pipeline for Automated CV Tailoring.

Defines the multi-agent workflow:
1. Parser: Extracts factual data from raw CV text.
2. Matchmaker: Analyzes gaps against the JD.
3. Copywriter: Drafts Cover Letter and rewrites bullets.
"""

from crewai import Agent, Task, Crew, Process
from pydantic import ValidationError

from src.domain.models import ATSDocumentPayload
from src.core.config import get_settings


class CVTailorCrew:
    """Encapsulates the CrewAI pipeline configuration and execution."""

    def __init__(self) -> None:
        self.settings = get_settings()
        # CrewAI uses litellm under the hood. "gemini/gemini-X" format works.
        self.llm_model = self.settings.active_llm_model

    def _create_agents(self) -> dict[str, Agent]:
        parser = Agent(
            role="Data Extraction Specialist",
            goal="Extract factual professional data from a raw CV text without altering facts or hallucinating.",
            backstory="You are a meticulous data entry expert. You read unstructured CV text and perfectly identify contact info, skills, and work history.",
            allow_delegation=False,
            verbose=True,
            llm=self.llm_model,
        )

        matchmaker = Agent(
            role="ATS Alignment Analyst",
            goal="Compare a candidate's factual CV data against a Job Description to identify skill overlaps and missing keywords.",
            backstory="You are a seasoned technical recruiter. You know exactly what hiring managers look for and can quickly spot gaps in a candidate's profile compared to a target job.",
            allow_delegation=False,
            verbose=True,
            llm=self.llm_model,
        )

        copywriter = Agent(
            role="Career Narrative Expert",
            goal="Rewrite CV bullet points and draft a compelling cover letter based on a gap analysis, outputting strictly formatted JSON.",
            backstory="You are an elite executive resume writer. You know how to frame experiences powerfully without lying. You excel at drafting concise, impactful cover letters.",
            allow_delegation=False,
            verbose=True,
            llm=self.llm_model,
        )

        return {"parser": parser, "matchmaker": matchmaker, "copywriter": copywriter}

    def _create_tasks(self, agents: dict[str, Agent], cv_text: str, jd_text: str) -> list[Task]:
        parse_task = Task(
            description=(
                f"Extract all factual information from the following raw CV text:\n\n"
                f"--- CV TEXT ---\n{cv_text}\n--- END CV TEXT ---\n\n"
                "Identify the candidate's name, email, phone, location, skills, and full work history (company, role, duration, and bullet points)."
            ),
            expected_output="A structured summary of the CV data. No rewritten content, just facts.",
            agent=agents["parser"],
        )

        matchmake_task = Task(
            description=(
                f"Compare the extracted CV data against the following Job Description:\n\n"
                f"--- JOB DESCRIPTION ---\n{jd_text}\n--- END JOB DESCRIPTION ---\n\n"
                "Provide a detailed gap analysis. What skills are overlapping? What keywords are missing? What tone is expected?"
            ),
            expected_output="A detailed gap analysis report highlighting matches, missing keywords, and strategic recommendations for rewriting.",
            agent=agents["matchmaker"],
        )

        rewrite_task = Task(
            description=(
                "Using the extracted factual CV data and the gap analysis report, rewrite the candidate's work experience bullet points to better align with the job description. "
                "Also, draft a compelling 3-paragraph cover letter consisting of a greeting, opening hook, body paragraphs, and a closing.\n"
                "Ensure all fields exactly match the requested schema. Do not invent any new jobs or degrees."
            ),
            expected_output="A strict JSON object matching the ATSDocumentPayload schema.",
            agent=agents["copywriter"],
            output_pydantic=ATSDocumentPayload,
        )

        return [parse_task, matchmake_task, rewrite_task]

    def run_pipeline(self, cv_text: str, jd_text: str) -> ATSDocumentPayload:
        """
        Executes the CrewAI pipeline and returns the validated Pydantic model.
        """
        agents = self._create_agents()
        tasks = self._create_tasks(agents, cv_text, jd_text)

        crew = Crew(
            agents=list(agents.values()),
            tasks=tasks,
            process=Process.sequential,
            verbose=True,
        )

        result = crew.kickoff()
        
        # CrewOutput object has a `pydantic` attribute if output_pydantic was specified
        if not result.pydantic:
            # Fallback in case of unexpected output
            try:
                import json
                # attempt to parse the raw string
                raw_json = result.raw.strip().strip("```json").strip("```")
                return ATSDocumentPayload.model_validate_json(raw_json)
            except Exception as e:
                raise ValueError(f"Failed to parse LLM output into ATSDocumentPayload: {e}\nRaw Output: {result.raw}")

        return result.pydantic
