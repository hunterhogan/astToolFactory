"""Test the docstring tools of `astToolFactory.documentation` with the settings of two packages."""
from __future__ import annotations

from astToolFactory import ManufacturedPackageSettings, settingsManufacturing
from astToolFactory.documentation import aDocument, Docstring, make1docstring, wrapDocstring
from hunterMakesPy.tests import assertEqualTo
from pathlib import Path
import ast
import pytest

settingsSpaces: ManufacturedPackageSettings = ManufacturedPackageSettings('cobraPy', Path('cobraPy'), docstringAIgenerated='', docstringIndentation='    ', docstringWidth=31)

@pytest.mark.parametrize('settings, marker', (
	pytest.param(settingsManufacturing, '\n\n(AI generated docstring)', id='settingsManufacturing'),
	pytest.param(settingsSpaces, '', id='settingsSpaces'),
))
def test_make1docstring(settings: ManufacturedPackageSettings, marker: str) -> None:
	"""The sections are in the order of numpydoc, and an entry without a subtitle has no colon."""
	data = Docstring('north', aDocument('Go north.'), aDocument('Avoid the south.'), {'east': aDocument('Degrees.', 'int')}, {'west': aDocument('Miles.', 'float')}
		, {'See Also': aDocument('south')}, {'ValueError': aDocument('If lost.')})
	assertEqualTo(make1docstring(data, settings), f'Go north.{marker}\n\nAvoid the south.\n\nParameters\n----------\neast : int\n    Degrees.\n\n'
		'Returns\n-------\nwest : float\n    Miles.\n\nRaises\n------\nValueError\n    If lost.\n\nSee Also\n--------\nsouth', make1docstring.__name__, data)

@pytest.mark.parametrize('settings, expected', (
	pytest.param(settingsManufacturing, 'Go north.\n\neast : int\n\tFibonacci numbers, primes.\n', id='settingsManufacturing'),
	pytest.param(settingsSpaces, 'Go north.\n\neast : int\n    Fibonacci numbers,\n    primes.\n', id='settingsSpaces'),
))
def test_wrapDocstring(settings: ManufacturedPackageSettings, expected: str) -> None:
	"""The column of the docstring, 4, counts against the width."""
	astConstant: ast.Constant = ast.Constant('Go north.\n\neast : int\n    Fibonacci numbers, primes.', col_offset=4)
	assertEqualTo(wrapDocstring(astConstant, settings).value, expected, wrapDocstring.__name__, settings)
