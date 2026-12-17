"""Full graph verification with explicitly synthetic LLM fixtures."""
from pathlib import Path
from unittest.mock import Mock, patch
import pytest
import bridge_condition_wf_main as bridge


def test_mock_graph_execution_and_retry():
    llm = Mock()
    llm.invoke.return_value.content = 'MOCK ONLY: synthetic workflow output'
    llm.with_structured_output.return_value.invoke.side_effect = lambda messages: bridge.Condition(
        summary_condition='MOCK ONLY', perspective='fixture', rating_condition='1')
    evaluator = Mock()
    evaluator.invoke.side_effect = [bridge.InsightFeedback(result='Weak', rationale='MOCK revision'), bridge.InsightFeedback(result='Strong', rationale='MOCK accepted')]
    splitter = Mock()
    splitter.invoke.return_value = bridge.ClassifiedConditionList(classified_condition_list=[
        bridge.ClassifiedCondition(condition_details='MOCK ONLY', perspective=p, section='fixture') for p in ['Surface', 'Drainage']])
    with patch.object(bridge, 'llm', llm), patch.object(bridge, 'insight_evaluator', evaluator), patch.object(bridge, 'splitter', splitter):
        state = bridge.create_bridge_assessment_workflow().invoke({'docs': 'MOCK ONLY', 'task': 'Synthetic routing test'})
    assert state['attempts'] == 2
    assert len(state['condition']) == 2
    assert state['final_report'].startswith('MOCK ONLY')
    out = Path(__file__).resolve().parents[1] / 'results/mock_execution.json'
    out.write_text(__import__('json').dumps(state, default=lambda value: value.model_dump(), indent=2), encoding='utf-8')


def test_rejection_bound():
    with pytest.raises(RuntimeError, match='three attempts'):
        bridge.route_screening_task({'result': 'Weak', 'attempts': 3})
