"""Feedback patch bounds and mutation guarantees at the owning model/adapter boundary."""
from copy import deepcopy
import json
from pathlib import Path
import pytest
from tree_spec import MicroFeedback, PatchApplyError, TreeSpec, apply_patch_to_spec_dict


@pytest.mark.parametrize(
    ('field', 'limit'), [('key', 80), ('title', 120), ('body', 500), ('takeaway', 140), ('red_flags', 6)]
)
@pytest.mark.parametrize('existing', [False, True])
def test_feedback_patch_bounds_and_output_reparse(field, limit, existing):
    base = json.loads((Path(__file__).parent / 'fixtures/minimal-valid.json').read_text())
    transition = base['transitions'][0]
    transition['lessons_triggered'] = ['feedback']
    if existing:
        transition['feedback'] = {'title': 'Before'}
    value = ['flag'] * limit if field == 'red_flags' else 'x' * limit
    patch = {'replace': [{'match': {'feedback_key': 'feedback'}, 'set': {field: value}}]}
    result = apply_patch_to_spec_dict(base, patch)
    TreeSpec.model_validate(result)
    assert result['transitions'][0]['feedback'][field] == value
    rejected = deepcopy(patch)
    rejected['replace'][0]['set'][field] = value + (['flag'] if field == 'red_flags' else 'x')
    with pytest.raises(PatchApplyError) as error:
        apply_patch_to_spec_dict(base, rejected)
    assert error.value.field == 'patch'
    assert transition.get('feedback') == ({'title': 'Before'} if existing else None)


def test_feedback_merge_declares_mixed_output_values():
    target: dict[str, object] = {'title': 'Before'}
    MicroFeedback(red_flags=['flag']).merge_into_dict(target)
    assert target == {'title': 'Before', 'red_flags': ['flag']}
