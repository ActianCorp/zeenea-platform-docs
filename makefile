CONTAINER_COMMAND ?= 'docker'

run-in-container:
	${CONTAINER_COMMAND} run -it --rm -p 8000:8000 -v $$(pwd):/docs python:3.12-alpine /bin/sh -c "apk add git && git config --global --add safe.directory /docs && cd /docs && pip3 install -r ./requirements.txt && zensical serve -a 0.0.0.0:8000"
