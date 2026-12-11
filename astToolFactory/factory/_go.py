"""Manufacture all tools and write the generated modules."""
from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.factory._make import make_astTypes
from astToolFactory.factory._prefabricated import astModule_theSSOT
from astToolFactory.factory._tools import makeToolBe, makeToolDOT, makeToolGrab, makeToolMake
from astToolFactory.factory._transform import makeToolDump
from astToolFactory.filesystem import writeModule
from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from astToolFactory import ManufacturedPackageSettings

def write_theSSOT(identifierModule: str) -> None:
	"""Write the SSOT module to disk.

	Parameters
	----------
	identifierModule : str
		The logical identifier of the SSOT module.
	"""
	writeModule(astModule_theSSOT, identifierModule)

def manufactureTools(settingsManufacturing: ManufacturedPackageSettings) -> None:
	"""Manufacture all tools and write generated modules.

	Parameters
	----------
	settingsManufacturing : ManufacturedPackageSettings
			Settings `object` containing identifiers for tool generation.
	"""
	makeToolBe(settingsManufacturing.identifiers['Be'])
	makeToolDOT(settingsManufacturing.identifiers['DOT'])
	makeToolDump()
	makeToolGrab(settingsManufacturing.identifiers['Grab'])
	makeToolMake(settingsManufacturing.identifiers['Make'])
	write_theSSOT(settingsManufacturing.identifiers['SSOT'])
	make_astTypes(settingsManufacturing.identifiers['types'])

if __name__ == "__main__":
	manufactureTools(settingsManufacturing)
