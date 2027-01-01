from __future__ import annotations
import ast
from typing import Protocol, reveal_type, overload
from collections.abc import Callable
from astToolkit import Be, Make, Grab, Then, NodeChanger
from astToolkit.theTypes import hasDOTtest
from dataclasses import dataclass
class WithTest[工](Protocol):
    test: 工
@dataclass
class testAttribute[工: ast.expr]:
    action: Callable[[工],工]
    @overload
    def __call__(self, node: hasDOTtest) -> hasDOTtest: ...
    @overload
    def __call__(self, node: WithTest[工]) -> WithTest[工]: ...
    def __call__(self, node: WithTest[工]) -> WithTest[工]:
        node.test = self.action(node.test)
        return node
NodeChanger(Be.While, testAttribute(Grab.leftAttribute(Then.replaceWith(Make.Name('foo')))))
NodeChanger(Be.While, testAttribute(Then.replaceWith(Make.Name('foo'))))

