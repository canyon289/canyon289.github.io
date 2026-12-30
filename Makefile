.PHONY: publish notebooks devserver blog preview

publish: notebooks
	bash publish.sh

preview: notebooks
	uv run pelican -lr -s pelicanconf.py

notebooks:
	uv run python convert_notebooks.py

devserver: blog

blog:
	bash blog.sh
