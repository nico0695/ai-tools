import unittest

from lib.shell import git_writes


class GitWrites(unittest.TestCase):
    def test_reads(self):
        for text in ("git status --short", "git diff --cached | head", "git log -20 --format='%s%n%b'",
                     "git branch --show-current", "git branch -a", "git branch", "git tag --list 'v*'",
                     "git stash list", "git remote -v", "git config --get user.name", "git config user.name",
                     "git add -n src/a.js", "git diff | git hash-object --stdin", "git symbolic-ref HEAD",
                     "git -C /tmp/x merge-base origin/main HEAD", "git worktree list",
                     "git symbolic-ref refs/remotes/origin/HEAD 2>/dev/null", "git branch 2>&1 | cat",
                     "git tag > tags.txt", "git config user.name 2> /dev/null || true"):
            self.assertEqual(git_writes(text), [], text)

    def test_writes(self):
        for text in ("git add -- a.js", "cd x && git commit -m 'fix: a'", "git -C /tmp/x push origin main",
                     "git --no-pager stash", "git status; git reset --hard", "/bin/zsh -lc 'git add a && ls'",
                     "/bin/zsh -lc \"git commit -m 'it is done'\"", "GIT_EDITOR=true git rebase main",
                     "git branch new", "git branch -D old", "git tag v1", "git config user.name Bob",
                     "ls\ngit checkout main", "x=\"$(git stash create)\"", "git ls-files | xargs git add",
                     "git remote set-head origin -a", "git status 2>/dev/null; git commit -m x",
                     "git commit -m x 2>&1", "git status &>/dev/null && git push", "git diff > a\ngit add a", "if true; then git switch main; fi"):
            self.assertEqual(len(git_writes(text)), 1, text)

    def test_quoted_text_is_not_a_command(self):
        for text in ("echo \"git commit -m 'fix: a'\"", "printf '%s' 'git push' | wc -c",
                     "cat <<'EOF'\ngit add .\ngit commit -m 'x'\nEOF", "grep -rn 'git add' docs",
                     "python3 -c \"print(len('git commit -m x'))\""):
            self.assertEqual(git_writes(text), [], text)

    def test_command_after_heredoc(self):
        self.assertEqual(len(git_writes("cat > m <<EOF\nit's text\nEOF\ngit commit -F m")), 1)

    def test_unbalanced_quotes_fall_back(self):
        self.assertEqual(len(git_writes("# don't\ngit commit -m x")), 1)


if __name__ == "__main__":
    unittest.main()
