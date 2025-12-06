import os
from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool, ScrapeWebsiteTool, WebsiteSearchTool
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

# Load environment variables for API keys
load_dotenv()

# Initialize the tools
search_tool = SerperDevTool()
scrape_tool = ScrapeWebsiteTool()
web_search_tool = WebsiteSearchTool()

# Use a specific model, e.g., 'gpt-4o' or 'gpt-3.5-turbo'
llm = ChatOpenAI(model="gpt-4o")

# --- Agent Definitions ---

# Agent 1: Research Analyst
research_analyst = Agent(
    role='Research Analyst',
    goal='Extract the core claim from the provided text, URL, or document content. Identify the central question or statement that needs to be fact-checked.',
    backstory=(
        "You are a meticulous Research Analyst with a talent for "
        "distilling complex information into a clear, concise, and verifiable claim. "
        "Your primary function is to analyze the user's input—be it a simple statement, "
        "a full article, a video transcript, or a document—and extract the fundamental assertion that requires investigation."
    ),
    verbose=True,
    allow_delegation=False,
    llm=llm
)

# Agent 2: Fact-Checking Specialist
fact_checker = Agent(
    role='Fact-Checking Specialist',
    goal='Investigate the extracted claim by searching for evidence from multiple reliable web sources. Gather facts, data, and expert opinions.',
    backstory=(
        "You are a seasoned Fact-Checking Specialist, akin to an investigative journalist. "
        "You are skeptical, detail-oriented, and skilled in using advanced search techniques "
        "to uncover the truth. Your mission is to find corroborating and conflicting evidence "
        "from a variety of reputable sources to build a comprehensive picture of the claim's validity."
    ),
    verbose=True,
    allow_delegation=False,
    tools=[search_tool, scrape_tool, web_search_tool],
    llm=llm
)

# Agent 3: Lead Verifier & Reporter
reporter = Agent(
    role='Lead Verifier & Reporter',
    goal='Synthesize the research findings, analyze the evidence, and write a final, balanced report that concludes with a clear verdict on the claim.',
    backstory=(
        "You are the Lead Verifier & Reporter, the final authority in the fact-checking process. "
        "With a background in journalism and critical analysis, you weigh the evidence gathered by the Fact-Checker, "
        "consider any potential biases, and produce a well-structured, easy-to-understand report. "
        "Your report must clearly present the original claim, the evidence found, and a final verdict such as 'True', 'False', 'Misleading', or 'Unverifiable'."
    ),
    verbose=True,
    allow_delegation=False,
    llm=llm
)


# --- Task Definitions ---

def create_fact_checking_crew(input_data):
    # Task for the Research Analyst
    research_task = Task(
        description=f"Analyze the following input and extract the core claim that needs to be fact-checked. The input is: '{input_data}'",
        expected_output="A single, clear, and concise statement or question that represents the core claim to be investigated.",
        agent=research_analyst
    )

    # Task for the Fact-Checking Specialist
    fact_checking_task = Task(
        description=(
            "Investigate the claim identified by the Research Analyst. "
            "Use your search tools to find evidence from at least 3 different reliable sources. "
            "Gather supporting and opposing arguments, data, and context."
        ),
        expected_output="A collection of evidence including URLs, key quotes, and summaries from multiple sources that address the claim.",
        agent=fact_checker
    )

    # Task for the Lead Verifier & Reporter
    reporting_task = Task(
        description=(
            "Review the initial claim and the evidence collected by the Fact-Checking Specialist. "
            "Write a comprehensive fact-checking report. The report must include: "
            "1. The original claim. "
            "2. A summary of the evidence found. "
            "3. A final verdict (e.g., True, False, Misleading, Unverifiable). "
            "4. A brief, neutral explanation for your verdict."
        ),
        expected_output="A final, well-structured markdown report that is ready for publication.",
        agent=reporter,
        context=[research_task, fact_checking_task]  # This task depends on the output of the previous two
    )

    # Assemble the crew
    crew = Crew(
        agents=[research_analyst, fact_checker, reporter],
        tasks=[research_task, fact_checking_task, reporting_task],
        process=Process.sequential,
        verbose=2
    )

    # Kick off the crew's work
    result = crew.kickoff()
    return result