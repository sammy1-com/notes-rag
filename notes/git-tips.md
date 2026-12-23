# Git tips

## Undoing things
`git restore <file>` throws away unstaged edits to a file. `git reset --soft HEAD~1` undoes the last commit but keeps the changes staged. `git reflog` lists where HEAD has been, which saves a commit that looks lost.

## Branches
Make a branch for each task with `git switch -c fix-login`. Delete merged branches with `git branch -d`. Use `git stash` to park half-done work before switching.

## Better history
Write commit messages in the imperative, like "Add login test". Use `git commit --amend` for a typo in the last message, only before pushing. `git log --oneline --graph` gives a quick picture of branches.
