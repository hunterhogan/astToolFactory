"""IDK.

This is something like a unified interface for 'datacenter' activities.

I know I can use it to define the 'public' API.

AFAIK, however, I cannot use it to simplify the definition of the 'private' API used within the 'datacenter'.
"""

# isort: split
from __future__ import annotations

from astToolFactory.datacenter._dataServer import (
	getElementsBe as getElementsBe, getElementsDOT as getElementsDOT, getElementsGrab as getElementsGrab, getElementsMake as getElementsMake)
from astToolFactory.datacenter._dataServerAnnex import (
	getAttributesBe as getAttributesBe, getElementsTypeAlias as getElementsTypeAlias, getFieldTypesDOT as getFieldTypesDOT,
	getFieldTypesGrab as getFieldTypesGrab, getIdentifiersTypeAlias as getIdentifiersTypeAlias, getSuperclassesDOT as getSuperclassesDOT)
