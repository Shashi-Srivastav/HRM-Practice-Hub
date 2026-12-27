# Contributing

1. Search existing issues, then open one using a template.
2. Fork the repository and create a branch: `git checkout -b fix/short-name`.
3. Run the app and the tests: `python -m pytest -c automation/pytest.ini --rootdir automation automation/tests -m "not bug"`.
4. Open a pull request and describe what changed and how you tested it.

The defects in `/automation/bugs` and `/api/lab/buggy` are deliberate. Do not fix or report them.
Never commit `.env`, keys or database files.
