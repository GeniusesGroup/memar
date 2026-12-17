---
Title: "Memory Volatile"
Start Date: 2026-10-26
ID: 498060
---
# Memory Volatile

## Abstract

A Volatile binding keeps Record and Graph values in the process. Opening another handle to the same binding shares its memory. Constructing a new binding creates independent memory.

## Protocol

The [Volatile protocol](volatile.kh) opens Record and Graph capabilities. The [memory](volatile-memory.kh) retains committed changes for the binding's lifetime. Changes made together are visible together. The Python realization is [volatile.py](volatile.py).
