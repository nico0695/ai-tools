# Dossier

Dossier keeps the work with AI agents that does not go into the repository: analyses, code reviews, releases
and pending ideas. It stores them as Markdown files in a folder of your computer, outside the project, so every
clone and worktree of the same repository reaches the same data.

You decide what is saved and the agent proposes. Dossier does not commit, publish, review or implement.

Under construction: for now it prepares a project (`init`, `status`, `doctor` and `configure`), and saves, resumes and
closes analyses, with their rounds, stages, handoffs and requests to other projects. It also notes ideas for later, and
searches what was saved.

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
checkout in the same way, or copy the skill into the worktree.

**Codex.** Not tested yet.

If you prefer not to authorize a folder outside the project, ask for local mode in `init`. The data stays in
the clone, and other clones do not find it by themselves.
