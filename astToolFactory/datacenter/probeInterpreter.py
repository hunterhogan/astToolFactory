"""Record the running Python interpreter's AST class hierarchy for the datacenter.

(AI generated docstring)

Run this script to write a headerless UTF-8 CSV named
`<major>.<minor>.<micro>.deleteMe_csv` in the current working directory. The report includes
`ast.AST` and its subclasses up to two levels deep. Each row gives the class name, the three
Python version components, and the name of the immediate base class. Rows are sorted by class
name and use the same format as the datacenter's `probeInterpreter.csv`.
"""

from __future__ import annotations

from itertools import chain
from pathlib import Path
import ast
import csv
import sys

if __name__ == "__main__":

	filename: str = '.'.join(map(str, sys.version_info[0:3])) + '.deleteMe_csv'
	pathFilename: Path = Path.cwd() / filename

	listClassDefIdentifier_base: list[tuple[str, int, int, int, str]] = [
		#ty: ignore[missing-union-attribute] # pyrefly: ignore[missing-attribute]  #=SIN= It's complicated.
		(str(astClass.__name__), *sys.version_info[0:3], str(astClass.__base__.__name__)) for astClass in [
			aClass
			for aClass in [ast.AST, *chain(*(aSubclass.__subclasses__() for aSubclass in [ast.AST, *ast.AST.__subclasses__()]))]
			if issubclass(aClass, ast.AST)
	]]

	with pathFilename.open('w', encoding='utf-8', newline='') as streamWrite:
		csv.writer(streamWrite).writerows(sorted(listClassDefIdentifier_base))
