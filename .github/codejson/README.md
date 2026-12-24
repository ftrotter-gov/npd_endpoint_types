# Generating code.json

[Cookiecutter defaults](cookiecutter.json) identify this project and describe
the endpoint data. Review the defaults before generating an inventory record,
including the project status, agency group, and classification.

Use a temporary copy of the repository with its Git history. The
[post-generation hook](hooks/post_gen_project.py) removes the template
directory and moves the generated `code.json` to the repository root.

From the temporary copy's `.github` directory, run the following command with
[Cookiecutter](https://github.com/cookiecutter/cookiecutter) installed.

```sh
cookiecutter . --directory=codejson
```

Check the generated repository links, usage counts, and project metadata
before copying `code.json` back to the working tree.
