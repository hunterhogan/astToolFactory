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
