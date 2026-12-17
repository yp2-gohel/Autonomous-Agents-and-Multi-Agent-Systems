# Required imports
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Annotated, List, Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
import os
import operator

# Import utility functions
from wf_utils import load_config, get_format, print_panel, save_png, print_rule, console, read_docs


# Load configuration
config = load_config("bridge_config.yaml")

# Initialize API
# Credentials are supplied by GOOGLE_API_KEY, never overwritten from YAML.
llm = ChatGoogleGenerativeAI(model=config['api']['model']) if os.getenv('GOOGLE_API_KEY') else None


# Pydantic models. Pydantic is a data validation library that uses Python type annotations. It works by defining classes that inherit from BaseModel. Then you can create instances of these classes and Pydantic will validate the data types and structure based on the type annotations.



class ClassifiedCondition(BaseModel):
    """Condition details classified by engineering perspective"""
    condition_details: str = Field(
        description="Condition Details of the bridge classified by engineering perspective"
    )
    perspective: str = Field(
        description="The specialist linked to the perspective of bridge condition (e.g., drainage, structural)"
    )
    section: str = Field(
        description="The section or component the condition refers to (e.g., main deck, span 1)"
    )


class ClassifiedConditionList(BaseModel):
    """List of classified conditions"""
    classified_condition_list: List[ClassifiedCondition] = Field(
        description="Condition Details of the bridge classified by engineering perspective"
    )


class ConditionState(BaseModel):
    """Local state for condition assessment agents"""
    condition: str = Field(
        description="Summary condition of the bridge by engineering perspective"
    )
    perspective: str = Field(
        description="Engineering perspective"
    )


class Condition(BaseModel):
    """Final condition assessment with rating"""
    summary_condition: str = Field(
        description="Summary condition of the bridge by engineering perspective"
    )
    perspective: str = Field(
        description="Engineering perspective"
    )
    rating_condition: str = Field(
        description="Rating of condition in scale 0 to 2"
    )



class InsightFeedback(BaseModel):
    """Feedback for insight evaluation"""
    result: Literal["Strong", "Weak"] = Field(
        description="Assessment that insights extracted for the task are meeting requirements"
    )
    rationale: str = Field(
        description="The rationale for the assessment"
    )


class BridgeAssessmentState(TypedDict):
    """Main state for bridge assessment workflow"""
    attempts: int
    docs: str
    task: str
    insights: str
    result: str
    rationale: str
    classified_condition_list: ClassifiedConditionList
    condition: Annotated[list, operator.add]
    final_report: str
 






# Initialize structured output models
insight_evaluator = llm.with_structured_output(InsightFeedback) if llm else None
splitter = llm.with_structured_output(ClassifiedConditionList) if llm else None


def doc_screening_officer(state: BridgeAssessmentState):
    """Extract key insights from documents for the task"""
    if state.get("rationale"):
        prompt = f"Concise but complete answer, no introduction. Extract key insights from: {state['docs']} to {state['task']} taking into account the feedback: {state['rationale']}"
        print_panel(f"Retrying with feedback:\n{state['rationale']}", config, 'screening_feedback')
    else:
        prompt = f"Concise but complete answer, no introduction. Extract key insights from: {state['docs']} to {state['task']}"
        fmt = get_format(config, 'user_task')
        print_panel(f"{fmt['icon']} {state['task']}", config, 'user_task')
    
    msg = llm.invoke(prompt)
    print_panel(msg.content, config, 'screening_officer', use_markdown=True)
    
    return {"insights": msg.content, "attempts": state.get("attempts", 0) + 1}


def screening_checker(state: BridgeAssessmentState):
    """Evaluate the insights extracted from documents"""
    requirements = config['workflow']['screening']['requirements']
    assessment = insight_evaluator.invoke(
        f"Check the insights: {state['insights']} are {requirements} "
        f"for {state['task']} and concisely explain why"
    )
    
    format_key = 'evaluation_accepted' if assessment.result == "Strong" else 'evaluation_rejected'
    fmt = get_format(config, format_key)
    print_panel(f"{fmt['icon']} Result: {assessment.result}\n\n{assessment.rationale}", config, format_key)
    
    return {"result": assessment.result, "rationale": assessment.rationale}


def route_screening_task(state: BridgeAssessmentState):
    """Route task based on screening evaluation"""
    if state.get("result") != "Strong" and state.get("attempts", 0) >= 3:
        raise RuntimeError("Screening failed after three attempts")
    routes = config['workflow']['routes']
    return routes['accepted'] if state.get("result") == "Strong" else routes['rejected']


def orchestrator(state: BridgeAssessmentState):
    """Organise insights by perspective and section"""
    orchestrator_prompt = (
        f"Extract condition details per section of the bridge from the insights {state['insights']} "
        f"and organise into unique engineering perspectives. Multiple condition details can be "
        f"assigned to the same perspective. There is a specialist type of engineer related to each perspective."
    )
    result = splitter.invoke(orchestrator_prompt)
    
    # Format output for display
    perspectives = set(c.perspective for c in result.classified_condition_list)
    output = f"Assigned {len(result.classified_condition_list)} conditions to {len(perspectives)} perspectives:\n"
    output += ", ".join(perspectives)
    
    print_panel(output, config, 'orchestrator')
    
    return {"classified_condition_list": result.classified_condition_list}



def assign_specialists(state: BridgeAssessmentState):
    """Assign specialists to each perspective"""
    # Group classified conditions by perspective
    grouped_conditions = {}
    

    # TODO 1: Group classified conditions by perspective

    for classified_condition in state["classified_condition_list"]:
        perspective = classified_condition.perspective
        if perspective not in grouped_conditions:
            grouped_conditions[perspective] = []
        grouped_conditions[perspective].append(classified_condition.condition_details)
    
    # Assign specialist to each perspective using Send for parallel processing
    return [
        Send("assess_condition", {"condition": grouped_conditions[perspective], "perspective": perspective})
        for perspective in grouped_conditions.keys()
    ]


def assess_condition(state: ConditionState):
    """Assess condition from specific perspective"""
    condition_details = state["condition"]
    condition_details_str = "\n".join([f"- {cd}" for cd in condition_details])
    
    response = llm.with_structured_output(Condition).invoke([
        SystemMessage(
            content=f"Assess the condition of the entire bridge from condition_details: {condition_details_str}."
        ),
        HumanMessage(
            content=f"From the perspective of {state['perspective']}"
        ),
    ])
    
    print_panel(
        f"Perspective: {response.perspective}\nRating: {response.rating_condition}\n\n{response.summary_condition}",
        config,
        'specialist',
        use_markdown=True
    )
    
    return {"condition": [response]}

def synthesiser(state: BridgeAssessmentState):
    """Synthesise overall condition and determine maintenance timeframe"""
    condition = state["condition"]
    
    # Concatenate condition by perspective
    output = ""
    
 
    for c in condition:
        output += f"{c.perspective}: {c.rating_condition} "
    


    prompt = f"Use only the supplied assessments; cite evidence, preserve uncertainty and do not invent findings. Explain the maintenance timeframe using {condition}. Ratings: {output}"
    result = llm.invoke(prompt)
    
    print_panel(result.content, config, 'synthesiser', use_markdown=True)
    
    return {"final_report": result.content}




def create_bridge_assessment_workflow():
    """Create bridge assessment workflow"""
    mas_workflow = StateGraph(BridgeAssessmentState)
    routes = config['workflow']['routes']
    

    

    mas_workflow.add_node("doc_screening_officer", doc_screening_officer)
    mas_workflow.add_node("screening_checker", screening_checker)
    mas_workflow.add_node("assess_condition", assess_condition)
    mas_workflow.add_node("orchestrator", orchestrator)
    mas_workflow.add_node("synthesiser", synthesiser)
     
        
    mas_workflow.add_edge(START, "doc_screening_officer")
    mas_workflow.add_edge("doc_screening_officer", "screening_checker")
    mas_workflow.add_edge("assess_condition", "synthesiser")
    mas_workflow.add_edge("synthesiser", END)
      
        
    mas_workflow.add_conditional_edges(
        "screening_checker", 
        route_screening_task,
        {
            routes['accepted']: "orchestrator",
            routes['rejected']: "doc_screening_officer"
        }
    )
    mas_workflow.add_conditional_edges(
        "orchestrator", 
        assign_specialists, 
        ["assess_condition"]
    )
        
        
    return mas_workflow.compile()


def main():
    """Run bridge assessment workflow"""
    if llm is None:
        raise RuntimeError("Set GOOGLE_API_KEY to run the real bridge workflow")
    bridge_wf = create_bridge_assessment_workflow()
    
    # Save workflow diagram
    save_png(bridge_wf, filename="bridge_assessment_workflow.png")
    
    # Load example configuration
    scenario = config['scenarios']['maintenance_assessment']
    print_rule(scenario['title'], scenario['color'])
    
    
    docs_path = config['paths']['docs_folder']
    from pathlib import Path
    docs_path = str(Path(__file__).resolve().parents[1] / 'data')
    docs = read_docs(docs_path)
   
    
    
    # Display loaded documents
    doc_summary = f"Loaded {len(docs)} documents:\n" + "\n".join([f"- {name}" for name, _ in docs])
    print_panel(doc_summary, config, 'docs_loaded')
    console.print()
    
    # Concatenate all docs for processing
    docs_content = "\n\n".join([f"Document: {name}\n{content}" for name, content in docs])
    
    state = bridge_wf.invoke({"docs": docs_content, "task": scenario['task']})

    
    # Display final result
    console.print("\n")
    print_panel(f"Final Report:\n\n{state['final_report']}", config, 'workflow_complete', use_markdown=True)
    
    from pathlib import Path
    import json
    output = Path(__file__).resolve().parents[1] / "results/real_execution.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(state, default=lambda value: value.model_dump(), indent=2), encoding="utf-8")
    return state


if __name__ == "__main__":
    main()