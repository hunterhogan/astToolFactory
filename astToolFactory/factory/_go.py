"""Manufacture all tools and write the generated modules."""
from __future__ import annotations

from astToolFactory import settingsManufacturing
from astToolFactory.factory._make import make_astTypes
from astToolFactory.factory._prefabricated import astModule_theSSOT
from astToolFactory.factory._tools import makeToolBe, makeToolDOT, makeToolGrab, makeToolMake
from astToolFactory.factory._transform import makeToolDump
from astToolkit.filesystem import write_astModule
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
	write_astModule(astModule_theSSOT, settingsManufacturing.pathPackage / (identifierModule + settingsManufacturing.fileExtension), settings=settingsManufacturing)

def manufactureTools(settings: ManufacturedPackageSettings) -> None:
	"""Manufacture all tools and write generated modules.

	Parameters
	----------
	settings : ManufacturedPackageSettings
			Settings `object` containing identifiers for tool generation.
	"""
	makeToolBe(settings.identifiers['Be'])
	makeToolDOT(settings.identifiers['DOT'])
	makeToolDump()
	makeToolGrab(settings.identifiers['Grab'])
	makeToolMake(settings.identifiers['Make'])
	write_theSSOT(settings.identifiers['SSOT'])
	make_astTypes(settings.identifiers['types'])
