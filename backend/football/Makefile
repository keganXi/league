VENV := venv
BIN := $(VENV)/bin
PYTHON := $(BIN)/python


# add all project dependencies tio requirements.txt
copy_deps:
	pip freeze > requirements.txt


# run server
runserver:
	$(PYTHON) manage.py runserver


# make migrations & migrate
migrate:
	python3 manage.py makemigrations
	python3 manage.py migrate


# run test globally
test:
	$(PYTHON) manage.py test


# django shell
shell:
	$(PYTHON) manage.py shell


# create club data.
create_clubs:
	$(PYTHON) manage.py club_data
	$(PYTHON) manage.py player_data
	$(PYTHON) manage.py manager_data


# create exhibition match.
match:
	$(PYTHON) manage.py create_exhibition


# create fixtures
fixtures:
	$(PYTHON) manage.py clear_news
	$(PYTHON) manage.py create_fixtures_data
	$(PYTHON) manage.py objective
