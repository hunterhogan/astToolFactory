"""Selector-based dataframe update system for declarative bulk assignments.

(AI generated docstring)

This module provides the declarative configuration for updating the AST dataframe.
It defines selector-based dictionaries that are consumed by
`astToolFactory.datacenter._dataframeUpdate.updateDataframe` after the dataframe has been
populated from authoritative sources.

The goal is to keep the full update assembly line readable by separating policy from
execution. This file states which rows should be selected and which values should be
assigned. The executor in `_dataframeUpdate.py` performs the selection and assignment.

System Overview
---------------
The system has three components.

1. **Selector specifications** (defined in `astToolFactory._theTypes`).
	These are `NamedTuple` classes whose field names are dataframe column names and whose
	values are cell values. These tuples define which rows are selected. Examples.
   - `Column__attribute('ctx')` selects rows where the `attribute` column equals `'ctx'`.
   - `Column__ClassDefIdentifier_attribute('FunctionDef', 'args')` selects rows where
	`ClassDefIdentifier` equals `'FunctionDef'` AND `attribute` equals `'args'`.

2. **Assignment tuple** (`column__value` in `astToolFactory._theTypes`).
	This is a `NamedTuple` holding exactly one assignment. The `.column` field names the
	target column, and the `.value` field holds the value to assign.

3. **Executor functions** (in `astToolFactory.datacenter._dataframeUpdate`).
	- `getSelectorFromSpecification` converts a selector specification to a boolean row
		selector `polars.Expr`.
	- `dictionaryToUpdateDataframe` applies a mapping of selector specifications to
		`column__value`. Later matching assignments take precedence.

Naming Convention
-----------------
Identifiers in this module use a punctuation-to-underscore cipher to embed semantics.

==========  ==========  ==========================================
Character   Encodes     Meaning
==========  ==========  ==========================================
`_`         `,`         Separates multiple values within a concept
`,`         `_`         Encodes a literal underscore
`__`        `=`         Represents assignment ("column = value")
`=`         `__`        Encodes a literal double underscore
==========  ==========  ==========================================

Examples
--------
- `Column__attribute` decodes to "Column = attribute". It selects by the `attribute` column.
- `attributeRename__` decodes to "attributeRename =". It assigns to the `attributeRename` column.
- `Column__ClassDefIdentifier_attribute` decodes to "Column = ClassDefIdentifier, attribute". It selects by both columns.

Usage Pattern
-------------
1. Define a dictionary with selector specifications as keys and `column__value` as values.

	attributeRename__: dict[Column__attribute, column__value] = {
		Column__attribute('ctx'): column__value('attributeRename', 'context'),
		Column__attribute('func'): column__value('attributeRename', 'callee'),
	}

2. Apply to a dataframe.

	dataframe = dictionaryToUpdateDataframe(attributeRename__, dataframe)

This assigns `'context'` to `attributeRename` where `attribute` is `'ctx'`, and assigns
`'callee'` to `attributeRename` where `attribute` is `'func'`.

Dictionaries in This Module
---------------------------
`attributeRename__`
	Maps attribute names to their renamed identifiers for code generation.
`attributeType__ClassDefIdentifier_attribute`
	Overrides attribute types for specific class-attribute pairs.
`defaultValue__`
	Assigns default values (as `ast` nodes) to attributes.
`kwarg_annotationIdentifier__`
	Assigns the `TypedDict` identifier used for keyword arguments in generated signatures.
`move2keywordArguments__`
	Flags attributes that should become keyword-only arguments.
`orElse__`
	Assigns the expression that replaces `None` when the default value is mutable.

See Also
--------
`astToolFactory._theTypes` : Defines the selector specification and assignment tuple classes.
`astToolFactory.datacenter._dataframeUpdate.dictionaryToUpdateDataframe` : Applies updates.
`astToolFactory.datacenter._dataframeUpdate.getSelectorFromSpecification` : Builds boolean selectors.

"""
from __future__ import annotations

from astToolFactory import (
	Column__attribute, Column__attributeKind, Column__attributeType_attribute, Column__ClassDefIdentifier_attribute, column__value)
from astToolkit import Make

_columns: list[str] = [
	# All persisted dataframe columns in their intended order, with one creator per
	# column. Subsequent assignments refine existing values; no temporary columns.
	# _getDataFromInterpreter: read class identifiers, versions, and bases from probeInterpreter.csv.
	'ClassDefIdentifier',
	'versionMajorPythonInterpreter',
	'versionMinorPythonInterpreter',
	'versionMicroPythonInterpreter',
	'base',

	# _getDataFromPythonFiles: extract deprecation, fields, and attribute types from ASDL and stdlib/ast.pyi.
	'deprecated',
	'match_args',
	'attribute',
	'attributeKind',
	'attributeType',

	# updateDataframe: initialize per-row values, then apply the corresponding selector dictionaries.
	'attributeRename',
	'move2keywordArguments',
	'defaultValue',

	# _makeColumn_kwarg_annotationIdentifier: choose the TypedDict from the _attribute rows and the move2keywordArguments 'Unpack' rows.
	'kwarg_annotationIdentifier',
	'kwarg_annotation',  # _makeColumn_kwarg_annotation: the [what stub?] stub's Unpack annotation with kwarg_annotationIdentifier, such as ast_attributes[int].

	# Per-row computations; each comment names the creator.
	'classAs_astAttribute',  # updateDataframe: construct ast.ClassDefIdentifier expressions.
	'attributeType_ast_expr',  # updateDataframe: parse attributeType.
	'list2Sequence',  # _makeColumn_list2Sequence: identify covariant list types using astSuperClasses.
	'type_ast_expr',  # _makeColumn_type_ast_expr: parse attribute types after applying list2Sequence.
	'list4Union',  # _makeColumns_list4Union: separate the members of the union in type_ast_expr.
	'hashable_list4Union',  # _makeColumns_list4Union: the text of each member of list4Union.
	'ast_arg',  # _makeColumn_ast_arg: construct arguments from attributeRename and type_ast_expr.
	'TypeAlias_hasDOTIdentifier',  # updateDataframe: construct identifiers for _field rows.
	'TypeAlias_hasDOTSubcategory',  # _makeColumnTypeAlias_hasDOTSubcategory: combine the alias identifier and attributeType.

	# _makeColumn_list4TypeAlias: cumulative type unions per subcategory and minimum attribute version.
	'list4TypeAlias_value',
	'hashable_list4TypeAlias_value',
	# _makeColumn_list4TypeAliasSubcategories: collect non-deprecated subcategories per attribute.
	'list4TypeAliasSubcategories',

	# _makeColumnsVersionMinimum: compute grouped minima, replacing the baseline supported version with noMinimum.
	'versionMinorMinimumClass',  # By ClassDefIdentifier; called from updateDataframe.
	'versionMinorMinimum_match_args',  # By ClassDefIdentifier and match_args; called from updateDataframe.
	'versionMinorMinimumAttribute',  # By ClassDefIdentifier and attribute; called inside _makeColumn_list4TypeAlias before use.
	# _makeColumnCall_keyword: construct constructor keywords per row.
	'Call_keyword',
	# _makeColumnsFourLists: aggregate per ClassDefIdentifier and versionMinorMinimum_match_args, in match_args order.
	'listFunctionDef_args',
	'listDefaults',
	'listCall_keyword',
	'listTupleAttributes',
]

attributeRename__: dict[Column__attribute | Column__ClassDefIdentifier_attribute, column__value] = {
	Column__attribute('arg'): column__value('attributeRename', 'Buffalo_buffalo_Buffalo_buffalo_buffalo_buffalo_Buffalo_buffalo'),
	Column__attribute('asname'): column__value('attributeRename', 'asName'),
	Column__attribute('attr'): column__value('attributeRename', 'attribute'),
	Column__attribute('ctx'): column__value('attributeRename', 'context'),
	Column__attribute('elt'): column__value('attributeRename', 'element'),
	Column__attribute('elts'): column__value('attributeRename', 'listElements'),
	Column__attribute('func'): column__value('attributeRename', 'callee'),
	Column__attribute('keywords'): column__value('attributeRename', 'list_keyword'),
	Column__attribute('module'): column__value('attributeRename', 'dotModule'),
	Column__attribute('orelse'): column__value('attributeRename', 'orElse'),
	Column__attribute('str'): column__value('attributeRename', 'string'),
	Column__ClassDefIdentifier_attribute('alias', 'name'): column__value('attributeRename', 'dotModule'),
	Column__ClassDefIdentifier_attribute('arguments', 'args'): column__value('attributeRename', 'list_arg'),
	Column__ClassDefIdentifier_attribute('AsyncFunctionDef', 'args'): column__value('attributeRename', 'argumentSpecification'),
	Column__ClassDefIdentifier_attribute('Call', 'args'): column__value('attributeRename', 'listParameters'),
	Column__ClassDefIdentifier_attribute('FunctionDef', 'args'): column__value('attributeRename', 'argumentSpecification'),
	Column__ClassDefIdentifier_attribute('ImportFrom', 'names'): column__value('attributeRename', 'list_alias'),
	Column__ClassDefIdentifier_attribute('Lambda', 'args'): column__value('attributeRename', 'argumentSpecification'),
}
"""Selector-to-assignment dictionary for the `attributeRename` column.

Each key is a selector specification selecting rows by `attribute` or by
(`ClassDefIdentifier`, `attribute`). Each value assigns a renamed
identifier to the `attributeRename` column for those rows.

Applied via `dictionaryToUpdateDataframe`. See module docstring for the
full system description.
"""

attributeType__ClassDefIdentifier_attribute: dict[Column__ClassDefIdentifier_attribute, column__value] = {
	# HUNTER-from-the-past! Why is this commented out? An error or a style choice?
	# Column__ClassDefIdentifier_attribute('alias', 'name'): column__value('attributeType', 'identifierDotAttribute'),
}
"""Selector-to-assignment dictionary for overriding the `attributeType` column.

Keys select rows by (`ClassDefIdentifier`, `attribute`) pairs. Values
assign a custom type string to override the default type inference.

Applied via `dictionaryToUpdateDataframe`. See module docstring for the
full system description.
"""

orElse__: dict[Column__attribute | Column__ClassDefIdentifier_attribute, column__value] = {
	Column__attribute('bases'): column__value('orElse', Make.List()),
	Column__attribute('cases'): column__value('orElse', Make.List()),
	Column__attribute('ctx'): column__value('orElse', Make.Call(Make.Attribute(Make.Name('ast'), 'Load'))),
	Column__attribute('decorator_list'): column__value('orElse', Make.List()),
	Column__attribute('defaults'): column__value('orElse', Make.List()),
	Column__attribute('elts'): column__value('orElse', Make.List()),
	Column__attribute('finalbody'): column__value('orElse', Make.List()),
	Column__attribute('keywords'): column__value('orElse', Make.List()),
	Column__attribute('kw_defaults'): column__value('orElse', Make.List()),
	Column__attribute('kwd_attrs'): column__value('orElse', Make.List()),
	Column__attribute('kwd_patterns'): column__value('orElse', Make.List()),
	Column__attribute('kwonlyargs'): column__value('orElse', Make.List()),
	Column__attribute('patterns'): column__value('orElse', Make.List()),
	Column__attribute('posonlyargs'): column__value('orElse', Make.List()),
	Column__attribute('type_ignores'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('arguments', 'args'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('AsyncFor', 'orelse'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('AsyncFunctionDef', 'args'): column__value('orElse', Make.Call(Make.Attribute(Make.Name('ast'), 'arguments'))),
	Column__ClassDefIdentifier_attribute('AsyncFunctionDef', 'body'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('AsyncFunctionDef', 'type_params'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('Call', 'args'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('ClassDef', 'body'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('ClassDef', 'type_params'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('Dict', 'keys'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('Dict', 'values'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('ExceptHandler', 'body'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('For', 'orelse'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('FunctionDef', 'args'): column__value('orElse', Make.Call(Make.Attribute(Make.Name('ast'), 'arguments'))),
	Column__ClassDefIdentifier_attribute('FunctionDef', 'body'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('FunctionDef', 'type_params'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('If', 'orelse'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('Import', 'names'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('match_case', 'body'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('MatchMapping', 'keys'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('Try', 'orelse'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('TryStar', 'orelse'): column__value('orElse', Make.List()),
	Column__ClassDefIdentifier_attribute('While', 'orelse'): column__value('orElse', Make.List()),
}
"""Selector-to-assignment dictionary for the `orElse` column.

Python shares one mutable default value among all calls, so the generated
signature uses the default value `None`, and the generated body replaces `None`
with the `orElse` expression. An attribute without an `orElse` value has an
immutable default value or no default value.

`orElse` affects three columns.
- `defaultValue` is `None`: `defaultValue__` reuses these selectors.
- `ast_arg` accepts `None`: `_makeColumn_ast_arg` adds `| None` to the annotation.
- `Call_keyword` replaces `None`: `_makeColumnCall_keyword` adds the `orElse` expression.

Applied via `dictionaryToUpdateDataframe`. See module docstring for the
full system description.
"""

defaultValue__: dict[Column__attribute | Column__attributeType_attribute | Column__ClassDefIdentifier_attribute, column__value] = {
	Column__attribute('asname'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('bound'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('cause'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('default_value'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('exc'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('format_spec'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('guard'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('is_async'): column__value('defaultValue', Make.Constant(0)),
	Column__attribute('is_lazy'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('kind'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('kwarg'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('level'): column__value('defaultValue', Make.Constant(0)),
	Column__attribute('lower'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('msg'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('optional_vars'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('rest'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('simple'): column__value('defaultValue', Make.Call(Make.Name('int'), [Make.Call(Make.Name('isinstance'), [Make.Name('target'), Make.Attribute(Make.Name('ast'), 'Name')])])),
	Column__attribute('step'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('type_comment'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('type'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('upper'): column__value('defaultValue', Make.Constant(None)),
	Column__attribute('vararg'): column__value('defaultValue', Make.Constant(None)),
	Column__attributeType_attribute('int | None', 'end_col_offset'): column__value('defaultValue', Make.Constant(None)),
	Column__attributeType_attribute('int | None', 'end_lineno'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('AnnAssign', 'value'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('arg', 'annotation'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('AsyncFunctionDef', 'returns'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('Dict', 'keys'): column__value('defaultValue', Make.List([Make.Constant(None)])),
	Column__ClassDefIdentifier_attribute('ExceptHandler', 'name'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('FunctionDef', 'returns'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('MatchAs', 'name'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('MatchAs', 'pattern'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('MatchStar', 'name'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('Return', 'value'): column__value('defaultValue', Make.Constant(None)),
	Column__ClassDefIdentifier_attribute('Yield', 'value'): column__value('defaultValue', Make.Constant(None)),
	**dict.fromkeys(orElse__, column__value('defaultValue', Make.Constant(None))),
}
"""Selector-to-assignment dictionary for the `defaultValue` column.

Keys are selector specifications of varying specificity, by `attribute` alone, by
(`attributeType`, `attribute`), or by (`ClassDefIdentifier`, `attribute`).
Values are `ast` node expressions representing the default value for code
generation. Every selector in `orElse__` assigns `None`.

Applied via `dictionaryToUpdateDataframe`. See module docstring for the
full system description.
"""

move2keywordArguments__: dict[Column__attribute | Column__attributeKind, column__value] = {
	Column__attribute('simple'): column__value('move2keywordArguments', 'True'),
	Column__attribute('type_comment'): column__value('move2keywordArguments', 'Unpack'),
	Column__attributeKind('_attribute'): column__value('move2keywordArguments', 'No'),
	Column__attributeKind('No'): column__value('move2keywordArguments', 'No'),
}
"""Selector-to-assignment dictionary for the `move2keywordArguments` column.

Keys select rows by `attribute` or `attributeKind`. Values indicate whether
the attribute should become a keyword-only argument in generated function
signatures: `True` for keyword-only, `'No'` for positional, `'Unpack'` for
special handling.

Applied via `dictionaryToUpdateDataframe`. See module docstring for the
full system description.
"""
