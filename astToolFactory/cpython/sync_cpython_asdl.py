"""Update the copies of `Python.asdl` and `asdl.py` from CPython, and propose the changes on GitHub.

(AI generated docstring)

CPython defines its abstract syntax tree in `Python.asdl` and parses that file with `asdl.py`. This
repository stores a copy of both files for each supported Python version. You can run this module to
replace outdated copies. When a GitHub Actions workflow runs this module, the module also opens a
pull request with the changes.

Contents
--------
Functions
    check_asdl
        Update the files for every supported Python version.
    checkBranch
        Update the files for one Python version.
    GitHubActionPushFiles
        Propose the changed files in a pull request.
"""

from __future__ import annotations

from astToolFactory.cpython._read_asdl import rangeVersionMinor
from astToolFactory.filesystem import getPath_asdl, getPathFilename_asdlData, getPathFilename_asdlDOTpy, getPathRelativeRepository
from github import Auth, Github
from github.InputGitTreeElement import InputGitTreeElement
from operator import attrgetter, methodcaller
from typing import TYPE_CHECKING
import os

if TYPE_CHECKING:
	from github.Commit import Commit
	from github.ContentFile import ContentFile
	from github.GitCommit import GitCommit
	from github.GitRef import GitRef
	from github.GitTree import GitTree
	from github.Repository import Repository
	from pathlib import Path

def check_asdl() -> None:
	"""Update `Python.asdl` and `asdl.py` for every supported Python version.

	(AI generated docstring)

	You can use `check_asdl` to compare the files in this repository with the `python/cpython`
	repository on GitHub. For each Python version in `rangeVersionMinor`, `checkBranch` replaces the
	outdated files.

	The environment variables decide what happens next. If `GITHUB_REPOSITORY` names a repository, as
	it does in a GitHub Actions workflow, and a GitHub token is available, then
	`GitHubActionPushFiles` proposes the changes to that repository in a pull request. Otherwise, the
	changes stay in the local files. The token comes from `GH_TOKEN` or, if `GH_TOKEN` is missing or
	empty, from `GITHUB_TOKEN`. Without a token, `check_asdl` reads `python/cpython` anonymously.
	"""
	githubToken: str | None = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN') or None
	if githubToken is not None:
		githubClient: Github = Github(auth=Auth.Token(githubToken))
	else:
		githubClient: Github = Github()
	repositoryCpython: Repository = githubClient.get_repo('python/cpython')
	listPathFilenamesWritten: list[Path] = []
	listPathFilenamesDeleted: list[Path] = []

	for versionMinor in rangeVersionMinor:
		filesUpdated, filesDeleted = checkBranch(repositoryCpython, versionMinor)
		listPathFilenamesWritten.extend(filesUpdated)
		listPathFilenamesDeleted.extend(filesDeleted)

	if githubToken is not None and 'GITHUB_REPOSITORY' in os.environ:
		GitHubActionPushFiles(githubClient.get_repo(os.environ['GITHUB_REPOSITORY']), listPathFilenamesWritten, listPathFilenamesDeleted)

def checkBranch(repositoryCpython: Repository, versionMinor: int) -> tuple[list[Path], list[Path]]:
	"""Update `Python.asdl` and `asdl.py` for one Python version.

	(AI generated docstring)

	You can use `checkBranch` to make the local files match the branch of CPython for Python
	3.`versionMinor`. The directory from `getPath_asdl` holds the two files and records which commits
	the files came from. Each record is an empty file, and its filename is the SHA of a commit.

	For each of the two files, `checkBranch` finds the most recent commit on the branch that changed
	the file. If the directory lacks the record of that commit, or lacks the file, then `checkBranch`
	downloads the file. Afterward, `checkBranch` adds the missing records and deletes the records of
	older commits. `checkBranch` does not compare the contents of the files, so it does not detect a
	local edit.

	Parameters
	----------
	repositoryCpython : Repository
		The CPython repository on GitHub.
	versionMinor : int
		Minor version of Python, such as `14` for Python 3.14. The value selects the branch of CPython
		and the local directory. If the directory does not exist, `checkBranch` creates it.

	Returns
	-------
	listPathFilenamesWritten : list[Path]
		The downloaded files and the new records.
	listPathFilenamesDeleted : list[Path]
		The deleted records.

	Raises
	------
	ValueError
		If GitHub returns the contents of a directory instead of one file.
	"""
	path_asdl: Path = getPath_asdl(versionMinor)
	path_asdl.mkdir(parents=True, exist_ok=True)
	listFilenames: frozenset[str] = frozenset(map(attrgetter('name'), filter(methodcaller('is_file'), path_asdl.iterdir())))  # pyright: ignore[reportUnknownArgumentType]

	listPathFilenamesWritten: list[Path] = []
	listPathFilenamesDeleted: list[Path] = []
	setCommitSHA: set[str] = set()

	for pathFilename in (getPathFilename_asdlData(versionMinor), getPathFilename_asdlDOTpy(versionMinor)):
		commit: Commit = repositoryCpython.get_commits(sha=path_asdl.name, path=f"Parser/{pathFilename.name}")[0]
		if commit.sha not in listFilenames or pathFilename.name not in listFilenames:
			contents: list[ContentFile] | ContentFile = repositoryCpython.get_contents(f"Parser/{pathFilename.name}", ref=commit.sha)
			if isinstance(contents, list):
				raise ValueError
			pathFilename.write_bytes(contents.decoded_content)
			listPathFilenamesWritten.append(pathFilename)

		if commit.sha not in listFilenames and commit.sha not in setCommitSHA:
			(path_asdl / commit.sha).touch()
			listPathFilenamesWritten.append(path_asdl / commit.sha)
		setCommitSHA.add(commit.sha)

	for condemnedPathFilename in path_asdl.glob('[0-9a-f]' * 40):
		if condemnedPathFilename.name not in setCommitSHA:
			condemnedPathFilename.unlink()
			listPathFilenamesDeleted.append(condemnedPathFilename)

	return listPathFilenamesWritten, listPathFilenamesDeleted

def GitHubActionPushFiles(repository: Repository, listPathFilenamesWritten: list[Path], listPathFilenamesDeleted: list[Path], branchPullRequest: str = 'update-cpython-asdl') -> None:
	"""Propose the changed files in a pull request to the default branch of `repository`.

	(AI generated docstring)

	You can use `GitHubActionPushFiles` to publish the changes that `checkBranch` made to the local
	files. `GitHubActionPushFiles` puts all of the changes in one commit, which follows the latest
	commit on the default branch. The branch `branchPullRequest` holds the commit, and the pull
	request asks to merge that branch. If both lists are empty, `GitHubActionPushFiles` changes
	nothing on GitHub.

	You can repeat the call before anyone merges the pull request. If `branchPullRequest` already
	holds the same files, the branch does not change. If the files differ, the new commit replaces
	every commit that was only on `branchPullRequest`, including commits by other people. An open pull
	request from `branchPullRequest` then shows the new commit, and `GitHubActionPushFiles` opens a
	pull request only if none is open.

	Parameters
	----------
	repository : Repository
		The GitHub repository that receives the commit and the pull request.
	listPathFilenamesWritten : list[Path]
		Local files to add or replace. Each file must be in this repository and contain UTF-8 text.
	listPathFilenamesDeleted : list[Path]
		Files to delete. Each path must be in this repository, but the local file can already be gone.
	branchPullRequest : str = 'update-cpython-asdl'
		Name of the branch for the commit. If the branch does not exist, `GitHubActionPushFiles`
		creates it.
	"""
	if not listPathFilenamesWritten and not listPathFilenamesDeleted:
		return

	message: str = 'Update CPython ASDL files'
	gitCommitParent: GitCommit = repository.get_git_commit(repository.get_branch(repository.default_branch).commit.sha)

	gitTreeUpdated: GitTree = repository.create_git_tree([
			*(InputGitTreeElement(getPathRelativeRepository(pathFilenameDeleted).as_posix(), mode='100644', type='blob', sha=None)
				for pathFilenameDeleted in listPathFilenamesDeleted
			),
			*(InputGitTreeElement(getPathRelativeRepository(pathFilenameWritten).as_posix(), mode='100644', type='blob'
					, content=pathFilenameWritten.read_text(encoding='utf-8'))
				for pathFilenameWritten in listPathFilenamesWritten
			),
		], base_tree=gitCommitParent.tree)
	gitReferencePullRequest: GitRef | None = None
	if branchPullRequest in map(attrgetter('name'), repository.get_branches()):
		gitReferencePullRequest = repository.get_git_ref(f'heads/{branchPullRequest}')

	if gitReferencePullRequest is None or gitTreeUpdated.sha != repository.get_git_commit(gitReferencePullRequest.object.sha).tree.sha:
		gitCommitUpdated: GitCommit = repository.create_git_commit(message, gitTreeUpdated, [gitCommitParent])
		if gitReferencePullRequest is None:
			repository.create_git_ref(ref=f"refs/heads/{branchPullRequest}", sha=gitCommitUpdated.sha)
		else:
			gitReferencePullRequest.edit(gitCommitUpdated.sha, force=True)

	if repository.get_pulls(state='open', base=repository.default_branch, head=f'{repository.owner.login}:{branchPullRequest}').totalCount == 0:
		repository.create_pull(base=repository.default_branch, head=branchPullRequest, title=message)

if __name__ == '__main__':
	check_asdl()
