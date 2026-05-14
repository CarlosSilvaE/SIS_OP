@echo off 
title Menu interactivo -Batch
color 0a

:menu
cls
echo ==========================
echo MENU INTERACTIVO
echo 1. Ver la hora y fecha actual
echo 2. Abrir bloc de notas
echo 3. Abrir Sticky Notes
echo 4. Mostrar IP y configuracion de RED
echo 5. Hacer ping a google
echo 6. Salir
echo ==========================
set /p opc=Elige una opcion:

if "%opc%"=="1" goto hora
if "%opc%"=="2" goto notepad
if "%opc%"=="3" goto stickynotes
if "%opc%"=="4" goto red
if "%opc%"=="5" goto ping
if "%opc%"=="6" goto exit