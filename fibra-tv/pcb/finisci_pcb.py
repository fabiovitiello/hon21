"""Importa le piste (.ses), aggiunge i piani di massa, controlla (DRC) ed esporta i Gerber. Uso: python3 finisci_pcb.py tx|rx"""
import sys; from comune import *
n=sys.argv[1]; amp=[18.8,39] if n=='tx' else [45]
finisci(n,[ZP9],[(x+d,RFY-e) for x in amp for d,e in((0,2.3),(-.5,3.4),(.5,3.4))])
