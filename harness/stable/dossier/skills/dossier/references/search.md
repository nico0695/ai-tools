# Search

How to search the saved files without missing any. `<data>` is `data.path`, from `status.mjs`.

```sh
rg -uu --heading -n -i -g '!{work,annex,old}/' 'sesi(o|ó|Ó)n|session' "<data>"
```

- **Run it in the terminal, always with `-uu` and the whole path,** written in each command and not in a variable. Without
  `-uu`, `rg` obeys the ignore rules of any Git repository around the data and skips files without warning, and so can another
  search tool. Binary files are not searched.
- **The pattern goes last, right before the path.** Literal text, such as an error or `- [ ]`, goes there with `-F --`:
  `-F -- 'hang up (IMG-504)' "<data>"`. Without `-F`, its parentheses and brackets are not searched as such. An option after
  `--` is taken as a path, and the exclusions are lost.
- **To search only the READMEs,** add `-g README.md`, before the other `-g`.
- **Without `rg`,** use `grep -rnE`, or `grep -rn` with `-F --` for literal text, on the same path ended in `/.`. Keep the options
  that both have, such as `-i`, `-o` or `-A 2`. Instead of `-g README.md`, `--include=README.md`. Instead of the other `-g`,
  `--exclude-dir=work --exclude-dir=annex --exclude-dir=old`.
- **Never rely on an output that was cut** or replaced by a preview. List only the files with `-l`, or repeat the command by
  category or by state, until you see all of it. By state:
  `rg -uu -l -g README.md -g '!{work,annex,old}/' '^status: waiting' "<data>"`.
- If a file or a folder could not be read, say which one was left out.
- Names are in English and the content usually is not: try both languages, synonyms, and words with and without accents. Write
  the accented capital letters too, as in the example. From an error message, take the part that does not change, without
  numbers, dates or paths.
