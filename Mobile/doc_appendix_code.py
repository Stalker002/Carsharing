# -*- coding: utf-8 -*-
"""
Appendix A code extraction from CarsharingMobile
"""
import os

BASE_DIR = r"d:\Carsharing\Mobile\CarsharingMobile"

def get_code_snippet(rel_path, max_lines=120):
    full_path = os.path.join(BASE_DIR, rel_path)
    if not os.path.exists(full_path):
        return f"// File {rel_path} not found"
    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
        return "".join(lines[:max_lines])

APPENDIX_CLASSES = [
    ("TripService.cs (Сервис управления поездками и телеметрией)", "Services/TripService.cs"),
    ("CurrentTripViewModel.cs (Модель представления активной поездки с трекингом)", "ViewModels/CurrentTripViewModel.cs"),
    ("MainViewModel.cs (Модель представления главного картографического экрана)", "ViewModels/MainViewModel.cs"),
    ("RegistrationViewModel.cs (Модель представления пошаговой регистрации)", "ViewModels/RegistrationViewModel.cs"),
    ("BillPaymentViewModel.cs (Модель представления оплаты счетов и промокодов)", "ViewModels/BillPaymentViewModel.cs"),
    ("AuthHttpMessageHandler.cs (Делегирующий обработчик токенов JWT)", "Extensions/AuthHttpMessageHandler.cs"),
    ("MauiProgram.cs (Конфигурация приложения, внедрение зависимостей и мапперы)", "MauiProgram.cs")
]

print("doc_appendix_code.py ready")

