# Install tiredize

This guide covers installing a release from PyPI, pinning a version,
and installing from source for development. tiredize requires Python
3.10 or later.

## Install the latest release

Releases are published to [PyPI](https://pypi.org/project/tiredize/).
Run the following:

```
pip install tiredize
tiredize --version
```

To install a particular release, pin its version:

```
pip install tiredize==X.Y.Z
```

## Run it

tiredize runs from the command line. It accepts markdown files as
positional arguments and configuration files via flags:

```
tiredize --rules rules.yaml document.md
```

There is a second, equivalent way to invoke it:

```
python3 -m tiredize --rules rules.yaml document.md
```

Both forms take the same arguments and produce the same output, on the
same streams, with the same exit status. Module execution is the safer
choice in a pre-commit hook or a CI job, where the console script may
not be on `PATH`. Write `python -m tiredize` only where `python` is
known to be the Python 3 interpreter tiredize was installed into. Many
systems ship `python3` and no `python` at all.

## Install from source for development

Install from a full clone of the repository:

```
git clone https://github.com/tired-labs/tiredize.git
cd tiredize
pip install -e .
pip install pytest pytest-cov flake8
```

Use a full clone, not a shallow one. The version number is derived
from git tags at install time, and a shallow clone (`--depth`) may
lack them. An editable install also freezes the version it reports
until you run `pip install -e .` again. The reasons are on
[About version numbers](../explanation/versioning.md).

## Related

- [About tiredize](../explanation/about-tiredize.md)
- [Write a markdown schema](write-a-markdown-schema.md)
- [Configure the lint rules](configure-lint-rules.md)
- [Write a custom lint rule](write-a-custom-rule.md)
