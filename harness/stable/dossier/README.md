# Dossier

Dossier keeps the work with AI agents that does not go into the repository: analyses, code reviews, releases
and pending ideas. It stores them as Markdown files in a folder of your computer, outside the project, so every
clone and worktree of the same repository reaches the same data.

You decide what is saved and the agent proposes. Dossier does not commit, publish, review or implement.

Under construction: for now it prepares a project (`init`, `status`, `doctor` and `configure`), and saves, resumes and
closes analyses, with their rounds, stages, handoffs and requests to other projects. It keeps the rounds of code reviews made
with other skills, what was decided about them and the comment for the PR. It keeps the texts of a delivery, and prepares
releases with their changelog. It also notes ideas for later, searches what was
saved, and lists what is waiting.

Everything works without a network, except checking the PRs of the saved reviews. That is done with the GitHub CLI, `gh`, only when
you ask what is waiting, to close what was merged, or whether your clone is up to date with a PR. Without it, Dossier says that they
could not be checked, and goes on. A review uses the commit that your clone has: update it first if the PR changed.

An earlier round of a review is not modified, as long as the review goes through Dossier. If you run a review skill by yourself and give
it the ledger of a saved round for a second review, that skill can rewrite the file, and Dossier cannot prevent it.

## From a copy made by hand to an installed one

The installer of `ai-tools` does not replace a `dossier` or `dossier-search` folder that it did not install: it skips both
skills for that agent and says which folder it found. Delete the copy, or run it again with `--force`. An identical copy is
only registered. The data and the configuration are not in those folders.

## Authorize the base folder

The data lives in `~/Workspaces` unless you choose another folder. It is outside the project, so the agent asks
for permission to read and write there, and a session without an interface cannot do it at all.

**Claude Code.** Create the folder first: authorizing one that does not exist yet had no effect in our tests.

- For one session: `/add-dir ~/Workspaces`, or start with `claude --add-dir ~/Workspaces`.
- For every project: add its absolute path to `~/.claude/settings.json`.

  ```json
  { "permissions": { "additionalDirectories": ["/Users/you/Workspaces"] } }
  ```

The folder is then treated like the project itself: whether each edit asks for confirmation depends on your
permission mode. If you chose another base folder, authorize that one, and `~/.config/dossier` too, where the
choice is saved.

**Worktrees.** With the skill copied only in the main checkout and not versioned, Claude Code finds it from a worktree,
but asks for permission to read its reference files, and a session without an interface cannot. Authorize the main
checkout in the same way, or copy the skill into the worktree. The installer can also install the skills for your user; whether
that avoids this permission was not tested.

**Codex.** Not tested yet.

If you prefer not to authorize a folder outside the project, ask for local mode in `init`. The data stays in
the clone, and other clones do not find it by themselves.
