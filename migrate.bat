:: .bat файл для автоматического запуска migrate
@echo off
python fluor\manage.py makemigrations
python fluor\manage.py migrate