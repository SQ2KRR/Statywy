# SPDX-License-Identifier: MIT
"""Zgodność ze starymi dokumentami: uchwyt telefonu zapisany przed wersją 1.5 szuka swojego modelu pod tą nazwą.

Właściwy kod jest w stw_uchwyty.py. Moduły dodatku mają od 1.5 przedrostek stw_, żeby nie myliły się
z plikami o tych samych nazwach w innych dodatkach.
"""
from stw_uchwyty import *          # noqa: F401,F403
from stw_uchwyty import ModelUchwytu  # noqa: F401
