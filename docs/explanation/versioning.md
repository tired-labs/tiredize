# About version numbers

This page helps you understand where the number printed by
`tiredize --version` comes from, and why it sometimes is not the
number you expect.

## Versions from git tags in five minutes

No file in the repository holds a version number. The version is
derived from the repository's git tags when tiredize is built or
installed, by a build plugin called
[hatch-vcs](https://github.com/ofek/hatch-vcs). A build at a tagged
commit, such as `v0.1.0`, gets that tag's number. A build at an
untagged commit gets a dev version, such as `0.1.1.dev3`, which says
only that the code is three commits past the last tag.

## Why it is this way

A version number written in a file goes stale the moment someone
forgets to bump it, and release day is exactly when people forget.
Deriving the number from tags means a release is one action, pushing a
tag, and the number can never disagree with git history. The cost is
that the number depends on git metadata being present, which leads to
the surprises below.

## Surprises worth knowing

**Shallow clones build useless numbers.** `git clone` fetches tags,
but a shallow clone (`--depth`) may lack them. The build then invents
a dev version that says nothing about where the code stands. Use a
full clone when you build or install from source.

**A source download fails to build.** A source tree with no git
metadata at all, such as a GitHub "Download ZIP" download, fails to
build rather than make a number up.

**Editable installs freeze their version.** An editable install
(`pip install -e .`) records the version current when it ran.
`tiredize --version` keeps reporting that version after later commits
or tags, until you run `pip install -e .` again.

**An uninstalled tree says `unknown`.** When tiredize runs from a
source tree that was never installed, there is no distribution
metadata to read, and `tiredize --version` prints `tiredize unknown`
rather than inventing a number.

## Related

- [About tiredize](about-tiredize.md)
